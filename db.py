
import sqlite3
import click
import os

from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"]
        )

        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(e=None):
    database = g.pop("db", None)

    if database is not None:
        database.close()


def init_db():
    database = get_db()

    # Temporarily disable foreign keys for the users table migration
    database.commit()
    database.execute("PRAGMA foreign_keys = OFF")

    try:
        database.execute("BEGIN")

        # Create the replacement users table
        database.execute("""
            CREATE TABLE users_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK (role IN ('customer', 'staff'))
            )
        """)

        # Preserve existing users, if any
        database.execute("""
            INSERT INTO users_new (id, username, password_hash, role)
            SELECT id, username, password_hash, role
            FROM users
        """)

        # Replace the old users table
        database.execute("DROP TABLE users")
        database.execute("ALTER TABLE users_new RENAME TO users")

        database.commit()

    except Exception:
        database.rollback()
        raise

    finally:
        database.execute("PRAGMA foreign_keys = ON")

    # Create the initial staff account
    staff_username = "admin"
    staff_password = os.environ.get(
        "STAFF_PASSWORD",
        "CafeStaff2026!"
    )

    password_hash = generate_password_hash(staff_password)

    database.execute("""
        INSERT OR IGNORE INTO users
        (username, password_hash, role)
        VALUES (?, ?, 'staff')
    """, (staff_username, password_hash))

    database.commit()


@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Initialized the database and staff account.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
