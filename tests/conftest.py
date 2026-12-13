
import pytest
from pathlib import Path
from werkzeug.security import generate_password_hash

from app import app as flask_app
import db


@pytest.fixture
def app(tmp_path):
    # Use a separate temporary database for every test
    flask_app.config.update(
        TESTING=True,
        DATABASE=str(tmp_path / "test.sqlite"),
        SECRET_KEY="test-secret-key"
    )

    with flask_app.app_context():
        # Load the project's existing database schema
        schema_path = (
            Path(__file__).resolve().parent.parent / "schema.sql"
        )

        database = db.get_db()
        database.executescript(
            schema_path.read_text(encoding="utf-8")
        )
        database.commit()

        # Initialize the database and create the staff account
        db.init_db()

        # Create a customer test account
        database.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            (
                "testcustomer",
                generate_password_hash("test-pass"),
                "customer"
            )
        )

        # Create a separate staff test account
        database.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            (
                "teststaff",
                generate_password_hash("test-pass"),
                "staff"
            )
        )

        database.commit()

    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, username, password="test-pass"):
    return client.post(
        "/login",
        data={
            "username": username,
            "password": password
        },
        follow_redirects=True
    )
