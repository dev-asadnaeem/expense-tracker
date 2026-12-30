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


def get_expenses_by_user(user_id: int):
    """Return all expenses belonging to the given user, newest first."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, user_id, title, amount, category, expense_date, created_at "
            "FROM expenses WHERE user_id = %s ORDER BY expense_date DESC, id DESC",
            (user_id,),
        )
        return cursor.fetchall()
    finally:
        cursor.close()


def get_expense_by_id(expense_id: int, user_id: int):
    """Return a single expense only if it belongs to the given user."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, user_id, title, amount, category, expense_date, created_at "
            "FROM expenses WHERE id = %s AND user_id = %s",
            (expense_id, user_id),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def create_expense(user_id: int, title: str, amount: float, category: str, expense_date: str) -> int:
    """Insert a new expense for the given user and return its ID."""
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO expenses (user_id, title, amount, category, expense_date) "
            "VALUES (%s, %s, %s, %s, %s)",
            (user_id, title, amount, category, expense_date),
        )
        db.commit()
        return cursor.lastrowid
    finally:
        cursor.close()


def update_expense(
    expense_id: int, user_id: int, title: str, amount: float, category: str, expense_date: str
) -> bool:
    """Update an expense only if it belongs to the given user."""
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "UPDATE expenses SET title = %s, amount = %s, category = %s, expense_date = %s "
            "WHERE id = %s AND user_id = %s",
            (title, amount, category, expense_date, expense_id, user_id),
        )
        db.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()


def delete_expense(expense_id: int, user_id: int) -> bool:
    """Delete an expense only if it belongs to the given user."""
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "DELETE FROM expenses WHERE id = %s AND user_id = %s",
            (expense_id, user_id),
        )
        db.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()


def get_expense_summary_by_user(user_id: int):
    """Return total spent, count, and category breakdown for the given user."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total_amount, COUNT(*) AS total_count "
            "FROM expenses WHERE user_id = %s",
            (user_id,),
        )
        totals = cursor.fetchone()

        cursor.execute(
            "SELECT category, SUM(amount) AS category_total, COUNT(*) AS item_count "
            "FROM expenses WHERE user_id = %s GROUP BY category ORDER BY category_total DESC",
            (user_id,),
        )
        categories = cursor.fetchall()
        return {
            "total_amount": float(totals["total_amount"]),
            "total_count": int(totals["total_count"]),
            "categories": [
                {
                    "category": c["category"],
                    "category_total": float(c["category_total"]),
                    "item_count": int(c["item_count"]),
                }
                for c in categories
            ],
        }
    finally:
        cursor.close()


ALLOWED_CATEGORIES = ("Food", "Transport", "Shopping", "Bills", "Education", "Other")


def get_expenses_paginated(
    user_id: int, search: str = "", category: str = "", page: int = 1, per_page: int = 10
):
    """Return paginated expenses and total count for a user with optional search/category filter."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        where_clauses = ["user_id = %s"]
        params: list = [user_id]

        if search:
            where_clauses.append("title LIKE %s")
            params.append(f"%{search}%")

        if category:
            where_clauses.append("category = %s")
            params.append(category)

        where_sql = " AND ".join(where_clauses)

        cursor.execute(f"SELECT COUNT(*) AS total FROM expenses WHERE {where_sql}", tuple(params))
        total = int(cursor.fetchone()["total"])

        offset = (page - 1) * per_page
        cursor.execute(
            f"SELECT id, user_id, title, amount, category, expense_date, created_at "
            f"FROM expenses WHERE {where_sql} ORDER BY expense_date DESC, id DESC LIMIT %s OFFSET %s",
            tuple(params + [per_page, offset]),
        )
        items = cursor.fetchall()
        for item in items:
            item["amount"] = float(item["amount"])
            if hasattr(item["expense_date"], "isoformat"):
                item["expense_date"] = item["expense_date"].isoformat()
            if hasattr(item.get("created_at"), "isoformat"):
                item["created_at"] = item["created_at"].isoformat()
        return items, total
    finally:
        cursor.close()


def get_monthly_summary_by_user(user_id: int):
    """Return monthly expense totals for the given user."""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT DATE_FORMAT(expense_date, '%Y-%m') AS month, SUM(amount) AS total "
            "FROM expenses WHERE user_id = %s GROUP BY month ORDER BY month ASC",
            (user_id,),
        )
        rows = cursor.fetchall()
        return [{"month": r["month"], "total": float(r["total"])} for r in rows]
    finally:
        cursor.close()
