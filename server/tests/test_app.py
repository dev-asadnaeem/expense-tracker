import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_index_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Expense Tracker" in response.data


def test_react_dist_serving(tmp_path, monkeypatch):
    dist = tmp_path / "dist"
    assets = dist / "assets"
    assets.mkdir(parents=True)
    (dist / "index.html").write_text("<html><body>React App</body></html>", encoding="utf-8")
    (assets / "app.js").write_text("console.log('ok');", encoding="utf-8")

    monkeypatch.setattr("app.routes._DIST_CANDIDATES", [str(dist)])
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SERVE_REACT_DIST": True})
    with app.test_client() as client:
        assert b"React App" in client.get("/").data
        assert client.get("/assets/app.js").status_code == 200
        assert b"React App" in client.get("/dashboard").data
        assert client.get("/api/nonexistent").status_code == 404
