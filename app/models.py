from werkzeug.security import generate_password_hash
from app.db import get_db


def get_user_by_email(email: str):
    """Fetch a user record by email using a parameterized query."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email, password, mfa_secret, created_at FROM users WHERE email = %s",
            (email,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def get_user_by_id(user_id: int):
    """Fetch a user record by ID using a parameterized query."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email, password, mfa_secret, created_at FROM users WHERE id = %s",
            (user_id,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def create_user(name: str, email: str, password: str) -> int:
    """Create a new user with a Werkzeug-hashed password and return the new user ID."""
    hashed_password = generate_password_hash(password)
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password),
        )
        db.commit()
        return cursor.lastrowid
    finally:
        cursor.close()


def set_user_mfa_secret(user_id: int, encrypted_secret: str) -> None:
    """Save an encrypted TOTP MFA secret for the given user."""
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "UPDATE users SET mfa_secret = %s WHERE id = %s",
            (encrypted_secret, user_id),
        )
        db.commit()
    finally:
        cursor.close()
