import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
    with app.test_client() as client:
        yield client


def _login_session(client, user_id=1, name="Asad"):
    with client.session_transaction() as sess:
        sess["user_id"] = user_id
        sess["user_name"] = name


def test_expenses_requires_login(client):
    res = client.get("/expenses/")
    assert res.status_code == 302
    assert "/login" in res.headers["Location"]


def test_list_expenses_shows_only_user_data(client, monkeypatch):
    _login_session(client, user_id=1)
    monkeypatch.setattr(
        "app.expenses.get_expenses_by_user",
        lambda uid: [
            {
                "id": 10,
                "user_id": uid,
                "title": "Lunch",
                "amount": 500.0,
                "category": "Food",
                "expense_date": "2026-12-29",
            }
        ],
    )
    res = client.get("/expenses/")
    assert res.status_code == 200
    assert b"Lunch" in res.data


def test_add_expense_success(client, monkeypatch):
    _login_session(client, user_id=1)
    called = {}

    def fake_create(uid, title, amount, category, expense_date):
        called["uid"] = uid
        return 1

    monkeypatch.setattr("app.expenses.create_expense", fake_create)
    res = client.post(
        "/expenses/add",
        data={
            "title": "Bus Ticket",
            "amount": "150",
            "category": "Transport",
            "expense_date": "2026-12-29",
        },
        follow_redirects=False,
    )
    assert res.status_code == 302
    assert called["uid"] == 1


def test_edit_expense_other_user_returns_404(client, monkeypatch):
    _login_session(client, user_id=1)
    monkeypatch.setattr("app.expenses.get_expense_by_id", lambda eid, uid: None)
    res = client.get("/expenses/99/edit")
    assert res.status_code == 404


def test_delete_expense_other_user_returns_404(client, monkeypatch):
    _login_session(client, user_id=1)
    monkeypatch.setattr("app.expenses.delete_expense", lambda eid, uid: False)
    res = client.post("/expenses/99/delete")
    assert res.status_code == 404


def test_dashboard_requires_login(client):
    res = client.get("/expenses/dashboard")
    assert res.status_code == 302
    assert "/login" in res.headers["Location"]


def test_dashboard_shows_summary_and_category_filter(client, monkeypatch):
    _login_session(client, user_id=1)
    monkeypatch.setattr(
        "app.expenses.get_expense_summary_by_user",
        lambda uid: {
            "total_amount": 650.0,
            "total_count": 2,
            "categories": [
                {"category": "Food", "category_total": 500.0, "item_count": 1},
                {"category": "Transport", "category_total": 150.0, "item_count": 1},
            ],
        },
    )
    monkeypatch.setattr(
        "app.expenses.get_expenses_by_user",
        lambda uid: [
            {"id": 1, "user_id": uid, "title": "Lunch", "amount": 500.0, "category": "Food", "expense_date": "2026-12-29"},
            {"id": 2, "user_id": uid, "title": "Bus", "amount": 150.0, "category": "Transport", "expense_date": "2026-12-29"},
        ],
    )

    res = client.get("/expenses/dashboard?category=Food")
    assert res.status_code == 200
    assert b"650.00" in res.data
    assert b"Lunch" in res.data
    assert b"Bus" not in res.data
