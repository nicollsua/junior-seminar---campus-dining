"""Fisk University Campus Dining Dashboard.

This package uses the Flask "app factory" pattern so the tests can make a fresh app
with its own temporary database.
"""
import os

from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        # change SECRET_KEY with an environment variable if this ever goes live
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.path.join(app.instance_path, "dining.sqlite3"),
        SCHOOL_NAME="Fisk University",
        DINING_HALL_NAME=os.environ.get("DINING_HALL_NAME", "Fisk Campus Dining"),
        TIMEZONE="America/Chicago",  # Nashville time
    )

    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    from . import db

    db.init_app(app)

    from .routes import api, pages, staff

    app.register_blueprint(pages.bp)
    app.register_blueprint(api.bp)
    app.register_blueprint(staff.bp)

    from .menu_logic import MEAL_PRICE

    @app.context_processor
    def inject_globals():
        return {
            "school_name": app.config["SCHOOL_NAME"],
            "hall_name": app.config["DINING_HALL_NAME"],
            "meal_price": MEAL_PRICE,
        }

    return app
