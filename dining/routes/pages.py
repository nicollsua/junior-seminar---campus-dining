"""Public pages anyone can see (students, staff, and the public)."""
from flask import Blueprint, render_template

bp = Blueprint("pages", __name__)


@bp.route("/")
def home():
    return render_template("home.html")
