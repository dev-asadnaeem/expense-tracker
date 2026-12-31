"""Bad input must get a clear 4xx answer, never a server error. Uses a real local MySQL."""
import pyotp
import pytest

from tests.test_integration_db import (  # noqa: F401  (app is a fixture)
    EXPENSE,
    _sign_up_and_enrol,
    _wrong_code,
    app,
    pytestmark,
)


@pytest.mark.parametrize(
    "change",
    [
        {"amount": 100000000},
        {"amount": "nan"},
        {"amount": "inf"},
        {"title": "x" * 151},
    ],
)
def test_expense_values_the_database_cannot_store_are_refused(app, change):  # noqa: F811
    app.config["PROPAGATE_EXCEPTIONS"] = False
    client = app.test_client()
    _sign_up_and_enrol(client, "limits@example.com")
    assert client.post("/api/expenses", json={**EXPENSE, **change}).status_code == 400
    form = client.post("/expenses/add", data={**EXPENSE, **change})
    assert form.status_code == 400


def test_largest_allowed_expense_is_saved(app):  # noqa: F811
    client = app.test_client()
    _sign_up_and_enrol(client, "largest@example.com")
    expense = {**EXPENSE, "amount": 99999999.99, "title": "x" * 150}
    assert client.post("/api/expenses", json=expense).status_code == 201


@pytest.mark.parametrize("change", [{"name": "x" * 101}, {"email": "x" * 150 + "@example.com"}])
def test_too_long_account_details_are_refused(app, change):  # noqa: F811
    app.config["PROPAGATE_EXCEPTIONS"] = False
    account = {
        "name": "Test",
        "email": "long@example.com",
        "password": "password123",
        "confirm_password": "password123",
        **change,
    }
    client = app.test_client()
    assert client.post("/api/auth/register", json=account).status_code == 400
    assert client.post("/register", data=account).status_code == 400


def test_wrong_mfa_codes_are_limited_even_after_logging_in_again(app):  # noqa: F811
    client = app.test_client()
    secret = _sign_up_and_enrol(client, "mfa-limit@example.com")
    login = {"email": "mfa-limit@example.com", "password": "password123"}
    client.post("/api/auth/login", json=login)
    for _ in range(5):
        wrong = client.post("/api/auth/mfa/verify", json={"code": _wrong_code(secret)})
        assert wrong.status_code == 401

    client.post("/api/auth/login", json=login)
    right = {"code": pyotp.TOTP(secret).now()}
    assert client.post("/api/auth/mfa/verify", json=right).status_code == 429
    assert client.post("/mfa/verify", data=right).status_code == 429
