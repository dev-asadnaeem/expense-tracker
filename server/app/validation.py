"""Limits that match the column sizes in schema.sql.

Without them MySQL rejects the value and the user sees a server error.
"""

MAX_NAME_LENGTH = 100
MAX_EMAIL_LENGTH = 150
MAX_TITLE_LENGTH = 150
MAX_AMOUNT = 99999999.99


def account_limit_error(name: str, email: str):
    """Return an error message if the name or email is too long, else None."""
    if len(name) > MAX_NAME_LENGTH:
        return f"Name must be at most {MAX_NAME_LENGTH} characters long."
    if len(email) > MAX_EMAIL_LENGTH:
        return f"Email must be at most {MAX_EMAIL_LENGTH} characters long."
    return None


def expense_limit_error(title: str, amount: float):
    """Return an error message if the title or amount cannot be stored, else None."""
    if len(title) > MAX_TITLE_LENGTH:
        return f"Title must be at most {MAX_TITLE_LENGTH} characters long."
    # Written this way so that NaN, which fails every comparison, is refused too.
    if not 0 < amount <= MAX_AMOUNT:
        return f"Amount must be greater than zero and at most {MAX_AMOUNT:.2f}."
    return None
