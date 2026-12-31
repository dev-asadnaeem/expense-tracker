import time
from collections import defaultdict
from functools import wraps
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash
from app.mfa import (
    decrypt_mfa_secret,
    encrypt_mfa_secret,
    generate_qr_data_uri,
    generate_totp_secret,
    get_totp_uri,
    verify_totp_code,
)
from app.models import create_user, get_user_by_email, get_user_by_id, set_user_mfa_secret
from app.validation import account_limit_error

auth_bp = Blueprint("auth", __name__)

_MAX_ATTEMPTS = 5
_WINDOW_SECONDS = 300
_failed_attempts: dict[str, list[float]] = defaultdict(list)


def _is_rate_limited(key: str) -> bool:
    """Return True if key has exceeded _MAX_ATTEMPTS within _WINDOW_SECONDS."""
    now = time.time()
    recent = [t for t in _failed_attempts[key] if now - t < _WINDOW_SECONDS]
    _failed_attempts[key] = recent
    return len(recent) >= _MAX_ATTEMPTS


def _record_failed_attempt(key: str) -> None:
    _failed_attempts[key].append(time.time())


def _clear_failed_attempts(key: str) -> None:
    _failed_attempts.pop(key, None)


def login_required(view):
    """Ensure the user is fully authenticated (including MFA)."""
    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return wrapped_view


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Handle user registration with input validation and password hashing."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password or not confirm_password:
            flash("All fields are required.", "error")
            return render_template("register.html", name=name, email=email), 400

        limit_error = account_limit_error(name, email)
        if limit_error:
            flash(limit_error, "error")
            return render_template("register.html", name=name, email=email), 400

        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "error")
            return render_template("register.html", name=name, email=email), 400

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html", name=name, email=email), 400

        if get_user_by_email(email) is not None:
            flash("An account with this email already exists.", "error")
            return render_template("register.html", name=name, email=email), 409

        create_user(name, email, password)
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate user credentials and require mandatory TOTP MFA."""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        rate_key = f"login:{request.remote_addr}:{email}"

        if _is_rate_limited(rate_key):
            flash("Too many failed attempts. Please try again in 5 minutes.", "error")
            return render_template("login.html", email=email), 429

        user = get_user_by_email(email)
        if user is None or not check_password_hash(user["password"], password):
            _record_failed_attempt(rate_key)
            flash("Invalid email or password.", "error")
            return render_template("login.html", email=email), 401

        _clear_failed_attempts(rate_key)

        session.clear()
        session["pending_mfa_user_id"] = user["id"]

        if not user.get("mfa_secret"):
            return redirect(url_for("auth.mfa_setup"))
        return redirect(url_for("auth.mfa_verify"))

    return render_template("login.html")


@auth_bp.route("/mfa/setup", methods=["GET", "POST"])
def mfa_setup():
    """Set up mandatory TOTP MFA by scanning a QR code and verifying a 6-digit code."""
    user_id = session.get("pending_mfa_user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        code = request.form.get("code", "").strip()
        secret = session.get("pending_mfa_secret")
        if not secret or not verify_totp_code(secret, code):
            flash("Invalid 6-digit authenticator code. Please try again.", "error")
            uri = get_totp_uri(user["email"], secret) if secret else ""
            qr_data_uri = generate_qr_data_uri(uri) if uri else ""
            return render_template("mfa_setup.html", qr_data_uri=qr_data_uri, secret=secret), 401

        encrypted_secret = encrypt_mfa_secret(secret)
        set_user_mfa_secret(user_id, encrypted_secret)
        session.pop("pending_mfa_secret", None)
        session.pop("pending_mfa_user_id", None)
        session["user_id"] = user_id
        session["user_name"] = user["name"]
        flash("MFA setup complete! You are now logged in.", "success")
        return redirect(url_for("main.index"))

    secret = session.get("pending_mfa_secret") or generate_totp_secret()
    session["pending_mfa_secret"] = secret
    uri = get_totp_uri(user["email"], secret)
    qr_data_uri = generate_qr_data_uri(uri)
    return render_template("mfa_setup.html", qr_data_uri=qr_data_uri, secret=secret)


@auth_bp.route("/mfa/verify", methods=["GET", "POST"])
def mfa_verify():
    """Verify the 6-digit TOTP code for users who already have MFA enabled."""
    user_id = session.get("pending_mfa_user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = get_user_by_id(user_id)
    if user is None or not user.get("mfa_secret"):
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        rate_key = f"mfa:{user_id}"
        if _is_rate_limited(rate_key):
            flash("Too many wrong codes. Please try again in 5 minutes.", "error")
            return render_template("mfa_verify.html"), 429

        code = request.form.get("code", "").strip()
        secret = decrypt_mfa_secret(user["mfa_secret"])
        if not verify_totp_code(secret, code):
            _record_failed_attempt(rate_key)
            flash("Invalid 6-digit authenticator code.", "error")
            return render_template("mfa_verify.html"), 401

        _clear_failed_attempts(rate_key)
        session.pop("pending_mfa_user_id", None)
        session["user_id"] = user_id
        session["user_name"] = user["name"]
        flash("Login successful!", "success")
        return redirect(url_for("main.index"))

    return render_template("mfa_verify.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Log out the current user by clearing the session."""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
