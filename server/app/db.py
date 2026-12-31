import os

import mysql.connector
from flask import current_app, g

# Public ISRG Root X1 certificate: the authority that signs TiDB Cloud's certificate.
# It ships inside the app so the same path works on Windows, in CI and on Azure.
DEFAULT_CA_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "certs", "isrgrootx1.pem")
)
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def build_tls_options(host, ca_path=None):
    """Return connector options that force verified TLS for any remote database.

    Local MySQL needs no TLS. For every other host the certificate chain and the
    host name are both checked, so the app refuses to talk to an impostor server.
    """
    if host in _LOCAL_HOSTS and not ca_path:
        return {}
    return {
        "ssl_ca": ca_path or DEFAULT_CA_PATH,
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    }


def get_db():
    """Return a MySQL connection for the current request context."""
    if "db" not in g:
        try:
            g.db = mysql.connector.connect(
                host=current_app.config["MYSQL_HOST"],
                port=current_app.config["MYSQL_PORT"],
                user=current_app.config["MYSQL_USER"],
                password=current_app.config["MYSQL_PASSWORD"],
                database=current_app.config["MYSQL_DATABASE"],
                connection_timeout=10,
                **build_tls_options(
                    current_app.config["MYSQL_HOST"], current_app.config["MYSQL_SSL_CA"]
                ),
            )
        except mysql.connector.Error as err:
            # Log only the error number: the full text can contain the user name and IP.
            current_app.logger.error(
                "MySQL connection failed (host=%s, port=%s, database=%s): %s errno=%s",
                current_app.config["MYSQL_HOST"],
                current_app.config["MYSQL_PORT"],
                current_app.config["MYSQL_DATABASE"],
                type(err).__name__,
                err.errno,
            )
            raise
    return g.db


def close_db(e=None):
    """Close the MySQL connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None and db.is_connected():
        db.close()
