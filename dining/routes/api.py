"""JSON API the frontend JavaScript talks to.

Keeping it as an API means a mobile app could use the same endpoints later
(that's one of my future extensions).
"""
from flask import Blueprint, abort, jsonify, request

from .. import menu_logic as ml

bp = Blueprint("api", __name__, url_prefix="/api")


def filters_from_request():
    """Read the shared filter options out of the query string."""
    return {
        "diets": request.args.getlist("diet"),
        "exclude_allergens": request.args.getlist("exclude"),
        "search": request.args.get("q", "").strip()[:60],
        "station": request.args.get("station", "").strip(),
        "category": request.args.get("category", "").strip(),
    }


@bp.get("/meta")
def meta():
    return jsonify({
        "diets": ml.DIET_LABELS,
        "allergens": ml.ALLERGENS,
        "stations": ml.stations(),
        "goals": {k: v["label"] for k, v in ml.GOALS.items()},
        "periods": list(ml.MEAL_PERIODS),
        "status": ml.current_period(),
        "hours": ml.hours_table(),
        "today": ml.today_str(),
    })


@bp.get("/foods")
def foods():
    sort = request.args.get("sort", "name")
    items = ml.list_foods(sort=sort, **filters_from_request())
    return jsonify({"count": len(items), "items": items})


@bp.get("/foods/<int:food_id>")
def food_detail(food_id):
    food = ml.get_food(food_id)
    if not food or not food["active"]:
        abort(404)
    return jsonify(food)


@bp.get("/menu")
def menu():
    menu_date = ml.parse_date(request.args.get("date"))
    status = ml.current_period()
    period = request.args.get("period") or status["period"]
    if period not in ml.MEAL_PERIODS:
        abort(400, description="period must be breakfast, lunch, or dinner")

    items = ml.get_menu(menu_date, period, **filters_from_request())
    return jsonify({
        "date": menu_date,
        "period": period,
        "is_today": menu_date == ml.today_str(),
        "status": status,
        "count": len(items),
        "available_count": sum(1 for i in items if i["available"]),
        "items": items,
        "last_update": ml.last_update(menu_date),
    })


@bp.post("/meal")
def meal():
    data = request.get_json(silent=True) or {}
    items = data.get("items", [])
    if not isinstance(items, list):
        abort(400, description="items must be a list")
    return jsonify(ml.meal_totals(items[:50], goal=data.get("goal", "standard")))


@bp.errorhandler(400)
@bp.errorhandler(404)
def api_error(err):
    return jsonify({"error": getattr(err, "description", str(err))}), err.code


@bp.get("/stats")
def stats():
    return jsonify(ml.stats())
