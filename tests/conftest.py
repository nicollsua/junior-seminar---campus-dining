import os
import re
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dining import create_app  # noqa: E402


@pytest.fixture
def app():
    """A fresh app + database for every test so tests don't mess with each other."""
    db_dir = tempfile.mkdtemp()
    app = create_app({"TESTING": True, "DATABASE": os.path.join(db_dir, "test.sqlite3")})
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


def get_csrf(client, url="/staff/login"):
    html = client.get(url).get_data(as_text=True)
    match = re.search(r'name="csrf_token" value="(\w+)"', html) or re.search(r'csrf-token" content="(\w+)"', html)
    assert match, f"no csrf token found on {url}"
    return match.group(1)


class StaffActions:
    def __init__(self, client):
        self.client = client

    def login(self, username="worker", password="fisk2026"):
        token = get_csrf(self.client)
        return self.client.post("/staff/login", data={"username": username, "password": password, "csrf_token": token})

    def token(self):
        return get_csrf(self.client, "/staff/")


@pytest.fixture
def staff(client):
    return StaffActions(client)
