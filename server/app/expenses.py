from datetime import date
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from app.auth import login_required
from app.models import (
    create_expense,
    delete_expense,
    get_expense_by_id,
    get_expense_summary_by_user,
    get_expenses_by_user,
    update_expense,
)
from app.validation import expense_limit_error

expenses_bp = Blueprint("expenses", __name__, url_prefix="/expenses")


def _parse_expense_form(form):
    """Validate and parse expense form fields; returns (data_dict, error_message)."""
    title = form.get("title", "").strip()
    amount_raw = form.get("amount", "").strip()
    category = form.get("category", "").strip()
    expense_date = form.get("expense_date", "").strip()

    if not title or not amount_raw or not category or not expense_date:
        return None, "All fields are required."

    try:
        amount = round(float(amount_raw), 2)
    except ValueError:
        return None, "Amount must be a valid number."

    if amount <= 0:
        return None, "Amount must be greater than zero."

    limit_error = expense_limit_error(title, amount)
    if limit_error:
        return None, limit_error

    try:
        date.fromisoformat(expense_date)
    except ValueError:
        return None, "Invalid date format."

    return {
        "title": title,
        "amount": amount,
        "category": category,
        "expense_date": expense_date,
    }, None


@expenses_bp.route("/")
@login_required
def list_expenses():
    """Display all expenses for the logged-in user."""
    expenses = get_expenses_by_user(session["user_id"])
    return render_template("expenses.html", expenses=expenses)


@expenses_bp.route("/dashboard")
@login_required
def dashboard():
    """Display expense summary, category breakdown, and filtered history."""
    user_id = session["user_id"]
    selected_category = request.args.get("category", "").strip()
    summary = get_expense_summary_by_user(user_id)
    expenses = get_expenses_by_user(user_id)

    if selected_category:
        expenses = [e for e in expenses if e["category"].lower() == selected_category.lower()]

    return render_template(
        "dashboard.html",
        summary=summary,
        expenses=expenses,
        selected_category=selected_category,
    )


@expenses_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_expense():
    """Add a new expense for the logged-in user."""
    if request.method == "POST":
        data, error = _parse_expense_form(request.form)
        if error:
            flash(error, "error")
            return render_template("expense_form.html", mode="Add", expense=request.form), 400

        create_expense(
            session["user_id"],
            data["title"],
            data["amount"],
            data["category"],
            data["expense_date"],
        )
        flash("Expense added!", "success")
        return redirect(url_for("expenses.list_expenses"))

    return render_template("expense_form.html", mode="Add", expense={})


@expenses_bp.route("/<int:expense_id>/edit", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id: int):
    """Edit an existing expense owned by the logged-in user."""
    expense = get_expense_by_id(expense_id, session["user_id"])
    if expense is None:
        abort(404)

    if request.method == "POST":
        data, error = _parse_expense_form(request.form)
        if error:
            flash(error, "error")
            return render_template("expense_form.html", mode="Edit", expense=request.form, expense_id=expense_id), 400

        update_expense(
            expense_id,
            session["user_id"],
            data["title"],
            data["amount"],
            data["category"],
            data["expense_date"],
        )
        flash("Expense updated!", "success")
        return redirect(url_for("expenses.list_expenses"))

    return render_template("expense_form.html", mode="Edit", expense=expense, expense_id=expense_id)


@expenses_bp.route("/<int:expense_id>/delete", methods=["POST"])
@login_required
def remove_expense(expense_id: int):
    """Delete an expense owned by the logged-in user."""
    deleted = delete_expense(expense_id, session["user_id"])
    if not deleted:
        abort(404)
    flash("Expense deleted.", "success")
    return redirect(url_for("expenses.list_expenses"))
