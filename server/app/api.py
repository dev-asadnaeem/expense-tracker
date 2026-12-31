from datetime import date
from functools import wraps
from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from app.auth import _clear_failed_attempts, _is_rate_limited, _record_failed_attempt
from app.mfa import (
    decrypt_mfa_secret,
    encrypt_mfa_secret,
    generate_qr_data_uri,
    generate_totp_secret,
    get_totp_uri,
    verify_totp_code,
)
from app.models import (
    ALLOWED_CATEGORIES,
    create_expense,
    create_user,
    delete_expense,
    get_expense_by_id,
    get_expense_summary_by_user,
    get_expenses_paginated,
    get_monthly_summary_by_user,
    get_user_by_email,
    get_user_by_id,
    set_user_mfa_secret,
    update_expense,
)
from app.validation import account_limit_error, expense_limit_error

api_bp = Blueprint("api", __name__, url_prefix="/api")


def api_login_required(view):
    """Require an authenticated (MFA-verified) session for JSON API endpoints."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required."}), 401
        return view(*args, **kwargs)
    return wrapped


@api_bp.route("/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    confirm_password = str(data.get("confirm_password", ""))

    if not name or not email or not password or not confirm_password:
        return jsonify({"error": "All fields are required."}), 400
    limit_error = account_limit_error(name, email)
    if limit_error:
        return jsonify({"error": limit_error}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters long."}), 400
    if password != confirm_password:
        return jsonify({"error": "Passwords do not match."}), 400
    if get_user_by_email(email) is not None:
        return jsonify({"error": "An account with this email already exists."}), 409

    user_id = create_user(name, email, password)
    return jsonify({"message": "Registration successful.", "user_id": user_id}), 201


@api_bp.route("/auth/login", methods=["POST"])
def api_login():
    session.clear()
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    rate_key = f"login:{request.remote_addr}:{email}"

    if _is_rate_limited(rate_key):
        return jsonify({"error": "Too many failed attempts. Please try again in 5 minutes."}), 429

    user = get_user_by_email(email)
    if user is None or not check_password_hash(user["password"], password):
        _record_failed_attempt(rate_key)
        return jsonify({"error": "Invalid email or password."}), 401

    _clear_failed_attempts(rate_key)
    session["pending_mfa_user_id"] = user["id"]

    if not user.get("mfa_secret"):
        return jsonify({"status": "mfa_setup_required"}), 200
    return jsonify({"status": "mfa_verify_required"}), 200


@api_bp.route("/auth/mfa/setup", methods=["GET", "POST"])
def api_mfa_setup():
    user_id = session.get("pending_mfa_user_id")
    if not user_id:
        return jsonify({"error": "Login required before MFA setup."}), 401

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return jsonify({"error": "User not found."}), 401

    if request.method == "GET":
        secret = session.get("pending_mfa_secret") or generate_totp_secret()
        session["pending_mfa_secret"] = secret
        uri = get_totp_uri(user["email"], secret)
        return jsonify({"secret": secret, "qr_data_uri": generate_qr_data_uri(uri)}), 200

    data = request.get_json(silent=True) or {}
    code = str(data.get("code", "")).strip()
    secret = session.get("pending_mfa_secret")
    if not secret or not verify_totp_code(secret, code):
        return jsonify({"error": "Invalid 6-digit authenticator code."}), 401

    set_user_mfa_secret(user_id, encrypt_mfa_secret(secret))
    session.pop("pending_mfa_secret", None)
    session.pop("pending_mfa_user_id", None)
    session["user_id"] = user_id
    session["user_name"] = user["name"]
    return jsonify({"user": {"id": user_id, "name": user["name"], "email": user["email"]}}), 200


@api_bp.route("/auth/mfa/verify", methods=["POST"])
def api_mfa_verify():
    user_id = session.get("pending_mfa_user_id")
    if not user_id:
        return jsonify({"error": "Login required before MFA verification."}), 401

    user = get_user_by_id(user_id)
    if user is None or not user.get("mfa_secret"):
        session.clear()
        return jsonify({"error": "MFA not configured."}), 401

    rate_key = f"mfa:{user_id}"
    if _is_rate_limited(rate_key):
        return jsonify({"error": "Too many wrong codes. Please try again in 5 minutes."}), 429

    data = request.get_json(silent=True) or {}
    code = str(data.get("code", "")).strip()
    secret = decrypt_mfa_secret(user["mfa_secret"])
    if not verify_totp_code(secret, code):
        _record_failed_attempt(rate_key)
        return jsonify({"error": "Invalid 6-digit authenticator code."}), 401

    _clear_failed_attempts(rate_key)
    session.pop("pending_mfa_user_id", None)
    session["user_id"] = user_id
    session["user_name"] = user["name"]
    return jsonify({"user": {"id": user_id, "name": user["name"], "email": user["email"]}}), 200


@api_bp.route("/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out."}), 200


@api_bp.route("/auth/me", methods=["GET"])
def api_me():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "Not authenticated."}), 401
    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return jsonify({"error": "Not authenticated."}), 401
    return jsonify({"user": {"id": user["id"], "name": user["name"], "email": user["email"]}}), 200


def _validate_expense_payload(data: dict):
    title = str(data.get("title", "")).strip()
    amount_raw = data.get("amount", "")
    category = str(data.get("category", "")).strip()
    expense_date = str(data.get("expense_date", "")).strip()

    if not title or amount_raw == "" or not category or not expense_date:
        return None, "All fields are required."
    if category not in ALLOWED_CATEGORIES:
        return None, f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}."
    try:
        amount = round(float(amount_raw), 2)
    except (TypeError, ValueError):
        return None, "Amount must be a valid number."
    if amount <= 0:
        return None, "Amount must be greater than zero."
    limit_error = expense_limit_error(title, amount)
    if limit_error:
        return None, limit_error
    try:
        date.fromisoformat(expense_date)
    except ValueError:
        return None, "Invalid date format (YYYY-MM-DD)."

    return {
        "title": title,
        "amount": amount,
        "category": category,
        "expense_date": expense_date,
    }, None


# Defined BEFORE /expenses/<int:expense_id>
@api_bp.route("/expenses/summary", methods=["GET"])
@api_login_required
def api_expenses_summary():
    user_id = session["user_id"]
    summary = get_expense_summary_by_user(user_id)
    monthly = get_monthly_summary_by_user(user_id)
    recent, _ = get_expenses_paginated(user_id, page=1, per_page=5)
    return jsonify({**summary, "monthly": monthly, "recent": recent}), 200


@api_bp.route("/expenses", methods=["GET", "POST"])
@api_login_required
def api_expenses():
    user_id = session["user_id"]
    if request.method == "GET":
        search = request.args.get("search", "").strip()
        category = request.args.get("category", "").strip()
        try:
            page = max(1, int(request.args.get("page", "1")))
            per_page = min(50, max(1, int(request.args.get("per_page", "10"))))
        except ValueError:
            return jsonify({"error": "Invalid pagination parameters."}), 400

        items, total = get_expenses_paginated(user_id, search=search, category=category, page=page, per_page=per_page)
        total_pages = max(1, (total + per_page - 1) // per_page)
        return jsonify({
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        }), 200

    data = request.get_json(silent=True) or {}
    parsed, error = _validate_expense_payload(data)
    if error:
        return jsonify({"error": error}), 400

    expense_id = create_expense(
        user_id,
        parsed["title"],
        parsed["amount"],
        parsed["category"],
        parsed["expense_date"],
    )
    return jsonify({"id": expense_id, **parsed}), 201


@api_bp.route("/expenses/<int:expense_id>", methods=["PUT", "DELETE"])
@api_login_required
def api_expense_detail(expense_id: int):
    user_id = session["user_id"]
    if request.method == "DELETE":
        if not delete_expense(expense_id, user_id):
            return jsonify({"error": "Expense not found."}), 404
        return jsonify({"message": "Expense deleted."}), 200

    if get_expense_by_id(expense_id, user_id) is None:
        return jsonify({"error": "Expense not found."}), 404

    data = request.get_json(silent=True) or {}
    parsed, error = _validate_expense_payload(data)
    if error:
        return jsonify({"error": error}), 400

    update_expense(
        expense_id,
        user_id,
        parsed["title"],
        parsed["amount"],
        parsed["category"],
        parsed["expense_date"],
    )
    return jsonify({"id": expense_id, **parsed}), 200
