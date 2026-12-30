from flask import Blueprint, flash, redirect, render_template, request, url_for
from app.models import create_user, get_user_by_email

auth_bp = Blueprint("auth", __name__)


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
        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for("main.index"))

    return render_template("register.html")
