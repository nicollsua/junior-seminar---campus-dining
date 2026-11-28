"""Public pages anyone can see (students, staff, and the public).

The pages are mostly shells. The JavaScript in static/js loads the data from /api.
"""
from flask import Blueprint, render_template

from .. import menu_logic as ml

bp = Blueprint("pages", __name__)


@bp.route("/")
def home():
    return render_template(
        "home.html",
        status=ml.current_period(),
        hours=ml.hours_table(),
        today=ml.today_str(),
        diets=ml.DIET_LABELS,
        allergens=ml.ALLERGENS,
    )


@bp.route("/builder")
def builder():
    return render_template("builder.html", goals={k: v["label"] for k, v in ml.GOALS.items()})


@bp.route("/menu")
def full_menu():
    return render_template(
        "menu.html",
        diets=ml.DIET_LABELS,
        allergens=ml.ALLERGENS,
        stations=ml.stations(),
    )


@bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")
