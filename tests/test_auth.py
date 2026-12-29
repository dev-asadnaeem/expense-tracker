import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
    with app.test_client() as client:
        yield client


def test_register_page_loads(client):
    response = client.get("/register")
    assert response.status_code == 200
    assert b"Create an Account" in response.data


def test_register_missing_fields(client):
    response = client.post("/register", data={"name": "", "email": "", "password": "", "confirm_password": ""})
    assert response.status_code == 400
    assert b"All fields are required." in response.data


def test_register_short_password(client):
    response = client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "short",
            "confirm_password": "short",
        },
    )
    assert response.status_code == 400
    assert b"Password must be at least 8 characters long." in response.data


def test_register_password_mismatch(client):
    response = client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
            "confirm_password": "different123",
        },
    )
    assert response.status_code == 400
    assert b"Passwords do not match." in response.data


def test_register_success(client, monkeypatch):
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: None)
    monkeypatch.setattr("app.auth.create_user", lambda name, email, password: 1)

    response = client.post(
        "/register",
        data={
            "name": "Asad",
            "email": "asad@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Registration successful!" in response.data


def test_register_duplicate_email(client, monkeypatch):
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: {"id": 1, "email": email})

    response = client.post(
        "/register",
        data={
            "name": "Asad",
            "email": "asad@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    assert response.status_code == 409
    assert b"An account with this email already exists." in response.data
