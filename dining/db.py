"""Database helpers (plain sqlite3, no ORM).

I went with raw SQL instead of SQLAlchemy because the schema is small and I wanted to
actually practice writing the queries.
"""
import os
import sqlite3
from contextlib import closing
from datetime import datetime

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash

from . import seed_data

SCHEMA_VERSION = 2  # must match "PRAGMA user_version" in schema.sql


def get_db():
    """One connection per request, stored on flask.g."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def now_str():
    return datetime.now().isoformat(timespec="seconds")


def init_db(seed=True):
    """Drop everything, recreate the tables, and (optionally) load the starter data."""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))
    if seed:
        seed_db(db)
    db.commit()


def seed_db(db):
    db.executemany(
        """INSERT INTO food_items (
               name, description, emoji, station, category, serving_size,
               calories, protein_g, carbs_g, fat_g, sugar_g, fiber_g, sodium_mg,
               is_vegan, is_vegetarian, is_gluten_free, is_halal, allergens)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        seed_data.FOODS,
    )
    password = os.environ.get("STAFF_PASSWORD", seed_data.DEFAULT_PASSWORD)
    for username, display_name, role in seed_data.DEFAULT_STAFF:
        db.execute(
            "INSERT INTO staff_users (username, display_name, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, display_name, generate_password_hash(password), role),
        )


def log_action(username, action):
    get_db().execute(
        "INSERT INTO update_log (username, action, created_at) VALUES (?, ?, ?)",
        (username, action, now_str()),
    )


@click.command("init-db")
@click.option("--empty", is_flag=True, help="Create the tables without the starter data.")
def init_db_command(empty):
    """Reset the database (this deletes everything!)."""
    init_db(seed=not empty)
    click.echo("Database ready at " + current_app.config["DATABASE"])


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)

    # first run: build the database automatically so `python run.py` just works.
    # also rebuild it if it was made by an older version of the app (different tables)
    path = app.config["DATABASE"]
    needs_build = not os.path.exists(path)
    if not needs_build:
        with closing(sqlite3.connect(path)) as conn:
            needs_build = conn.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION
        if needs_build:
            print(" * Database is from an older version of the app, rebuilding it with the starter data...")
    if needs_build:
        with app.app_context():
            init_db()
