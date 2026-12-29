import pytest
from app import create_app
from app.auth import _failed_attempts


@pytest.fixture
def client():
    _failed_attempts.clear()
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
    with app.test_client() as client:
        yield client


def test_404_error_page(client):
    res = client.get("/this-page-does-not-exist")
    assert res.status_code == 404
    assert b"404" in res.data


def test_production_requires_secret_key(monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app()


def test_login_rate_limit(client, monkeypatch):
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: None)
    for _ in range(5):
        res = client.post("/login", data={"email": "a@example.com", "password": "wrong"})
        assert res.status_code == 401

    res = client.post("/login", data={"email": "a@example.com", "password": "wrong"})
    assert res.status_code == 429
    assert b"Too many failed attempts" in res.data
