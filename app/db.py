import mysql.connector
from flask import current_app, g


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
            )
        except mysql.connector.Error as err:
            current_app.logger.error(
                "MySQL connection failed (host=%s, port=%s, database=%s): %s",
                current_app.config["MYSQL_HOST"],
                current_app.config["MYSQL_PORT"],
                current_app.config["MYSQL_DATABASE"],
                err,
            )
            raise
    return g.db


def close_db(e=None):
    """Close the MySQL connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None and db.is_connected():
        db.close()
