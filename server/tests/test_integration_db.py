"""Full user journey against a real MySQL server (no mocks).

Runs only when RUN_DB_TESTS=1. It uses its own database, created and dropped here,
and refuses to run against anything except a local server.
"""
import os
import re
from pathlib import Path

import mysql.connector
import pyotp
import pytest
from cryptography.fernet import Fernet

from app import create_app
from app.auth import _failed_attempts

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1", reason="set RUN_DB_TESTS=1 to use a local MySQL server"
)

TEST_DB = "expense_tracker_ci_test"
SCHEMA = Path(__file__).resolve().parent.parent / "schema.sql"
EXPENSE = {"title": "Lunch", "amount": 12.5, "category": "Food", "expense_date": "2026-12-30"}


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("MFA_ENCRYPTION_KEY", Fernet.generate_key().decode())
    _failed_attempts.clear()
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "MYSQL_DATABASE": TEST_DB})
    assert app.config["MYSQL_HOST"] in ("localhost", "127.0.0.1"), "local databases only"

    server = mysql.connector.connect(
        host=app.config["MYSQL_HOST"],
        port=app.config["MYSQL_PORT"],
        user=app.config["MYSQL_USER"],
        password=app.config["MYSQL_PASSWORD"],
    )
    cursor = server.cursor()
    cursor.execute(f"CREATE DATABASE {TEST_DB}")
    try:
        cursor.execute(f"USE {TEST_DB}")
        for statement in re.findall(r"CREATE TABLE.*?;", SCHEMA.read_text(encoding="utf-8"), re.S):
            cursor.execute(statement)
        server.commit()
        yield app
    finally:
        cursor.execute(f"DROP DATABASE {TEST_DB}")
        cursor.close()
        server.close()


def _wrong_code(secret):
    totp = pyotp.TOTP(secret)
    return next(c for c in ("000000", "111111", "222222", "333333", "444444") if not totp.verify(c, valid_window=2))


def _sign_up_and_enrol(client, email):
    account = {"name": "Test", "email": email, "password": "password123", "confirm_password": "password123"}
    assert client.post("/api/auth/register", json=account).status_code == 201
    assert client.post("/api/auth/register", json=account).status_code == 409

    login = client.post("/api/auth/login", json={"email": email, "password": "password123"})
    assert login.get_json()["status"] == "mfa_setup_required"
    assert client.get("/api/expenses").status_code == 401  # password alone is not enough

    secret = client.get("/api/auth/mfa/setup").get_json()["secret"]
    assert client.post("/api/auth/mfa/setup", json={"code": _wrong_code(secret)}).status_code == 401
    assert client.post("/api/auth/mfa/setup", json={"code": pyotp.TOTP(secret).now()}).status_code == 200
    return secret


def test_health_db_is_ok(app):
    assert app.test_client().get("/health/db").status_code == 200


def test_sign_up_login_and_mfa(app):
    client = app.test_client()
    secret = _sign_up_and_enrol(client, "a@example.com")
    assert client.get("/api/auth/me").get_json()["user"]["email"] == "a@example.com"

    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401
    wrong = client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong"})
    assert wrong.status_code == 401

    login = client.post("/api/auth/login", json={"email": "a@example.com", "password": "password123"})
    assert login.get_json()["status"] == "mfa_verify_required"
    assert client.post("/api/auth/mfa/verify", json={"code": _wrong_code(secret)}).status_code == 401
    assert client.post("/api/auth/mfa/verify", json={"code": pyotp.TOTP(secret).now()}).status_code == 200


def test_expense_crud_dashboard_and_isolation(app):
    alice, bob = app.test_client(), app.test_client()
    _sign_up_and_enrol(alice, "alice@example.com")
    _sign_up_and_enrol(bob, "bob@example.com")

    created = alice.post("/api/expenses", json=EXPENSE)
    assert created.status_code == 201
    url = f"/api/expenses/{created.get_json()['id']}"

    changed = {**EXPENSE, "title": "Dinner", "amount": 20}
    assert alice.put(url, json=changed).status_code == 200
    assert alice.get("/api/expenses").get_json()["items"][0]["title"] == "Dinner"

    summary = alice.get("/api/expenses/summary").get_json()
    assert (summary["total_amount"], summary["total_count"]) == (20.0, 1)
    assert summary["monthly"] == [{"month": "2026-12", "total": 20.0}]

    # Bob can neither see, change nor delete Alice's expense.
    assert bob.get("/api/expenses").get_json()["total"] == 0
    assert bob.put(url, json=EXPENSE).status_code == 404
    assert bob.delete(url).status_code == 404
    assert alice.get("/api/expenses").get_json()["total"] == 1

    assert alice.delete(url).status_code == 200
    assert alice.get("/api/expenses").get_json()["total"] == 0
