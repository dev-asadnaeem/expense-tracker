"""Checks for the things that only matter once the app runs on Azure."""
import os
import ssl

import mysql.connector
import pytest
from cryptography.fernet import Fernet

from app import create_app
from app.db import DEFAULT_CA_PATH, build_tls_options


def test_local_database_does_not_need_tls():
    assert build_tls_options("localhost") == {}


def test_remote_database_always_uses_verified_tls():
    options = build_tls_options("db.example.com")
    assert options["ssl_verify_cert"] is True
    assert options["ssl_verify_identity"] is True
    assert options["ssl_ca"] == DEFAULT_CA_PATH
    assert os.path.isfile(DEFAULT_CA_PATH)


def test_ca_file_trusts_azure_mysql_and_tidb():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(DEFAULT_CA_PATH)
    names = {
        dict(part[0] for part in cert["subject"])["commonName"]
        for cert in context.get_ca_certs()
    }
    assert names == {
        "ISRG Root X1",
        "DigiCert Global Root G2",
        "Microsoft RSA Root Certificate Authority 2017",
    }


def test_production_settings_are_secure(monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.setenv("FLASK_DEBUG", "1")
    monkeypatch.setenv("SECRET_KEY", "test-only")
    monkeypatch.setenv("MFA_ENCRYPTION_KEY", Fernet.generate_key().decode())
    app = create_app()
    assert app.debug is False
    assert app.config["SESSION_COOKIE_SECURE"] is True
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"


@pytest.mark.parametrize("bad_key", ["", "not-a-fernet-key"])
def test_production_rejects_unusable_mfa_key(monkeypatch, bad_key):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "test-only")
    monkeypatch.setenv("MFA_ENCRYPTION_KEY", bad_key)
    with pytest.raises(RuntimeError, match="MFA_ENCRYPTION_KEY"):
        create_app()


def test_db_health_reports_failure_without_details(monkeypatch, caplog):
    def fail(**kwargs):
        raise mysql.connector.Error(msg="Access denied for 'someuser'@'somewhere'", errno=1045)

    monkeypatch.setattr("app.db.mysql.connector.connect", fail)
    app = create_app({"TESTING": True})
    response = app.test_client().get("/health/db")
    assert response.status_code == 503
    assert response.get_json() == {"status": "error", "database": "unavailable"}
    assert "1045" in caplog.text
    assert "someuser" not in caplog.text


@pytest.mark.parametrize("path", ["/", "/login", "/register", "/dashboard", "/expenses", "/expenses/"])
def test_every_react_url_opens_the_react_app(tmp_path, monkeypatch, path):
    (tmp_path / "index.html").write_text("<div id='root'>React App</div>", encoding="utf-8")
    monkeypatch.setattr("app.routes._DIST_CANDIDATES", [str(tmp_path)])
    app = create_app({"TESTING": True, "SERVE_REACT_DIST": True})
    response = app.test_client().get(path)
    assert response.status_code == 200
    assert b"React App" in response.data
