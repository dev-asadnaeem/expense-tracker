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


def test_login_invalid_credentials(client, monkeypatch):
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: None)
    response = client.post("/login", data={"email": "nobody@example.com", "password": "wrong"})
    assert response.status_code == 401
    assert b"Invalid email or password." in response.data


def test_login_redirects_to_mfa_setup_when_no_secret(client, monkeypatch):
    from werkzeug.security import generate_password_hash

    user = {
        "id": 1,
        "name": "Asad",
        "email": "asad@example.com",
        "password": generate_password_hash("password123"),
        "mfa_secret": None,
    }
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: user)

    response = client.post("/login", data={"email": "asad@example.com", "password": "password123"})
    assert response.status_code == 302
    assert "/mfa/setup" in response.headers["Location"]


def test_mfa_encryption_roundtrip(monkeypatch):
    from cryptography.fernet import Fernet
    from app.mfa import decrypt_mfa_secret, encrypt_mfa_secret, generate_totp_secret

    monkeypatch.setenv("MFA_ENCRYPTION_KEY", Fernet.generate_key().decode())
    secret = generate_totp_secret()
    encrypted = encrypt_mfa_secret(secret)
    assert encrypted != secret
    assert decrypt_mfa_secret(encrypted) == secret


def test_mfa_verify_and_logout(client, monkeypatch):
    import pyotp
    from cryptography.fernet import Fernet
    from werkzeug.security import generate_password_hash
    from app.mfa import encrypt_mfa_secret, generate_totp_secret

    monkeypatch.setenv("MFA_ENCRYPTION_KEY", Fernet.generate_key().decode())
    secret = generate_totp_secret()
    encrypted = encrypt_mfa_secret(secret)

    user = {
        "id": 1,
        "name": "Asad",
        "email": "asad@example.com",
        "password": generate_password_hash("password123"),
        "mfa_secret": encrypted,
    }
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: user)
    monkeypatch.setattr("app.auth.get_user_by_id", lambda uid: user)

    login_res = client.post("/login", data={"email": "asad@example.com", "password": "password123"})
    assert login_res.status_code == 302
    assert "/mfa/verify" in login_res.headers["Location"]

    code = pyotp.TOTP(secret).now()
    verify_res = client.post("/mfa/verify", data={"code": code}, follow_redirects=True)
    assert verify_res.status_code == 200
    assert b"Login successful!" in verify_res.data

    logout_res = client.post("/logout", follow_redirects=True)
    assert logout_res.status_code == 200
    assert b"You have been logged out." in logout_res.data


def test_password_alone_does_not_log_in(client, monkeypatch):
    from werkzeug.security import generate_password_hash

    user = {
        "id": 1,
        "name": "Asad",
        "email": "asad@example.com",
        "password": generate_password_hash("password123"),
        "mfa_secret": "encrypted-secret",
    }
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: user)

    login_res = client.post("/login", data={"email": "asad@example.com", "password": "password123"})
    assert login_res.status_code == 302
    assert "/mfa/verify" in login_res.headers["Location"]

    # Protected page must still reject until MFA is completed
    exp_res = client.get("/expenses/")
    assert exp_res.status_code == 302
    assert "/login" in exp_res.headers["Location"]


def test_wrong_mfa_code_rejected(client, monkeypatch):
    from cryptography.fernet import Fernet
    from werkzeug.security import generate_password_hash
    from app.mfa import encrypt_mfa_secret, generate_totp_secret

    monkeypatch.setenv("MFA_ENCRYPTION_KEY", Fernet.generate_key().decode())
    secret = generate_totp_secret()
    user = {
        "id": 1,
        "name": "Asad",
        "email": "asad@example.com",
        "password": generate_password_hash("password123"),
        "mfa_secret": encrypt_mfa_secret(secret),
    }
    monkeypatch.setattr("app.auth.get_user_by_email", lambda email: user)
    monkeypatch.setattr("app.auth.get_user_by_id", lambda uid: user)

    client.post("/login", data={"email": "asad@example.com", "password": "password123"})
    bad_mfa = client.post("/mfa/verify", data={"code": "000000"})
    assert bad_mfa.status_code == 401
    assert b"Invalid 6-digit authenticator code." in bad_mfa.data
