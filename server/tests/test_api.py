import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
    with app.test_client() as client:
        yield client


def _login_user(client, user_id=1, name="User A"):
    with client.session_transaction() as sess:
        sess["user_id"] = user_id
        sess["user_name"] = name


def test_api_expenses_requires_auth(client):
    res = client.get("/api/expenses")
    assert res.status_code == 401


def test_api_register_password_mismatch(client):
    res = client.post(
        "/api/auth/register",
        json={
            "name": "Asad",
            "email": "asad@example.com",
            "password": "password123",
            "confirm_password": "different123",
        },
    )
    assert res.status_code == 400
    assert "Passwords do not match" in res.get_json()["error"]


def test_api_expenses_summary_route(client, monkeypatch):
    _login_user(client, user_id=1)
    monkeypatch.setattr(
        "app.api.get_expense_summary_by_user",
        lambda uid: {"total_amount": 300.0, "total_count": 2, "categories": []},
    )
    monkeypatch.setattr("app.api.get_monthly_summary_by_user", lambda uid: [{"month": "2026-12", "total": 300.0}])
    monkeypatch.setattr("app.api.get_expenses_paginated", lambda uid, page=1, per_page=5: ([], 0))

    res = client.get("/api/expenses/summary")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total_amount"] == 300.0
    assert data["monthly"][0]["month"] == "2026-12"


def test_api_user_a_cannot_access_user_b_expense(client, monkeypatch):
    _login_user(client, user_id=1)
    monkeypatch.setattr("app.api.get_expense_by_id", lambda eid, uid: None)
    monkeypatch.setattr("app.api.delete_expense", lambda eid, uid: False)

    put_res = client.put(
        "/api/expenses/999",
        json={"title": "Hack", "amount": 10, "category": "Food", "expense_date": "2026-12-30"},
    )
    assert put_res.status_code == 404

    del_res = client.delete("/api/expenses/999")
    assert del_res.status_code == 404


def test_api_wrong_password_many_times_never_reaches_mfa(client, monkeypatch):
    from werkzeug.security import generate_password_hash
    from app.auth import _failed_attempts

    _failed_attempts.clear()
    user = {
        "id": 1,
        "name": "Asad",
        "email": "asad@example.com",
        "password": generate_password_hash("correct123"),
        "mfa_secret": "encrypted-secret",
    }
    monkeypatch.setattr("app.api.get_user_by_email", lambda email: user)

    for i in range(6):
        res = client.post("/api/auth/login", json={"email": "asad@example.com", "password": "wrong"})
        assert res.status_code in (401, 429)
        mfa_res = client.post("/api/auth/mfa/verify", json={"code": "123456"})
        assert mfa_res.status_code == 401


def test_api_wrong_password_after_correct_clears_pending_mfa(client, monkeypatch):
    from werkzeug.security import generate_password_hash
    from app.auth import _failed_attempts

    _failed_attempts.clear()
    user = {
        "id": 1,
        "name": "Asad",
        "email": "asad@example.com",
        "password": generate_password_hash("correct123"),
        "mfa_secret": "encrypted-secret",
    }
    monkeypatch.setattr("app.api.get_user_by_email", lambda email: user)

    ok_res = client.post("/api/auth/login", json={"email": "asad@example.com", "password": "correct123"})
    assert ok_res.status_code == 200
    assert ok_res.get_json()["status"] == "mfa_verify_required"

    bad_res = client.post("/api/auth/login", json={"email": "asad@example.com", "password": "wrong"})
    assert bad_res.status_code == 401

    mfa_res = client.post("/api/auth/mfa/verify", json={"code": "123456"})
    assert mfa_res.status_code == 401
