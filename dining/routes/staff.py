"""Staff side: student workers update what's out each shift, managers can also edit foods."""
import functools
import secrets

from flask import (Blueprint, abort, flash, g, jsonify, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash

from .. import menu_logic as ml
from ..db import get_db, log_action, now_str

bp = Blueprint("staff", __name__, url_prefix="/staff")


# ------------------------------------------------------------------ auth helpers
@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = get_db().execute("SELECT * FROM staff_users WHERE id = ?", (user_id,)).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            if request.is_json:
                abort(401)
            return redirect(url_for("staff.login", next=request.path))
        return view(**kwargs)
    return wrapped


def manager_required(view):
    @functools.wraps(view)
    @login_required
    def wrapped(**kwargs):
        if g.user["role"] != "manager":
            flash("Only dining managers can edit food items.", "error")
            return redirect(url_for("staff.dashboard"))
        return view(**kwargs)
    return wrapped


def csrf_token():
    """Simple CSRF protection: a random token stored in the session that every POST must send back."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


@bp.app_context_processor
def inject_csrf():
    return {"csrf_token": csrf_token, "current_user": g.get("user")}


@bp.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token")
        if not sent or not secrets.compare_digest(sent, session.get("csrf", "")):
            abort(400, description="Your session expired. Refresh the page and try again.")


# ------------------------------------------------------------------ login / logout
@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM staff_users WHERE username = ?", (username,)).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Wrong username or password.", "error")
        else:
            next_url = request.args.get("next", "")
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['display_name']}!", "success")
            # only redirect to our own pages (no open redirects)
            if not next_url.startswith("/staff") or next_url.startswith("//"):
                next_url = url_for("staff.dashboard")
            return redirect(next_url)

    return render_template("staff/login.html")


@bp.post("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("pages.home"))


# ------------------------------------------------------------------ shift update page
@bp.get("/")
@login_required
def dashboard():
    menu_date = ml.parse_date(request.args.get("date"))
    period = request.args.get("period") or ml.current_period()["period"]
    if period not in ml.MEAL_PERIODS:
        period = "lunch"

    items = ml.get_menu(menu_date, period)
    on_menu = {i["id"] for i in items}
    addable = [f for f in ml.list_foods() if f["id"] not in on_menu]
    log = get_db().execute("SELECT * FROM update_log ORDER BY id DESC LIMIT 12").fetchall()

    return render_template(
        "staff/dashboard.html",
        items=items, addable=addable, log=log,
        menu_date=menu_date, period=period, periods=ml.MEAL_PERIODS,
        today=ml.today_str(),
    )


def _entry_or_404(entry_id):
    row = get_db().execute(
        "SELECT m.*, f.name FROM menu_entries m JOIN food_items f ON f.id = m.food_id WHERE m.id = ?",
        (entry_id,),
    ).fetchone()
    if row is None:
        abort(404)
    return row


@bp.post("/menu/toggle")
@login_required
def toggle():
    data = request.get_json(silent=True) or {}
    entry = _entry_or_404(data.get("entry_id"))
    available = 1 if data.get("available") else 0
    db = get_db()
    db.execute("UPDATE menu_entries SET available = ?, updated_by = ?, updated_at = ? WHERE id = ?",
               (available, g.user["username"], now_str(), entry["id"]))
    status = "back out" if available else "ran out"
    log_action(g.user["display_name"], f"{entry['name']} {status} ({entry['meal_period']}, {entry['menu_date']})")
    db.commit()
    return jsonify({"ok": True, "available": bool(available)})


@bp.post("/menu/add")
@login_required
def add_to_menu():
    food_id = request.form.get("food_id", type=int)
    menu_date = ml.parse_date(request.form.get("date"))
    period = request.form.get("period")
    food = ml.get_food(food_id) if food_id else None
    if food is None or period not in ml.MEAL_PERIODS:
        flash("Pick a food to add.", "error")
    else:
        db = get_db()
        db.execute(
            """INSERT INTO menu_entries (food_id, menu_date, meal_period, available, updated_by, updated_at)
               VALUES (?, ?, ?, 1, ?, ?)
               ON CONFLICT (food_id, menu_date, meal_period) DO UPDATE SET available = 1""",
            (food_id, menu_date, period, g.user["username"], now_str()),
        )
        log_action(g.user["display_name"], f"Added {food['name']} to {period} ({menu_date})")
        db.commit()
        flash(f"Added {food['name']} to {period}.", "success")
    return redirect(url_for("staff.dashboard", date=menu_date, period=period))


@bp.post("/menu/remove")
@login_required
def remove_from_menu():
    entry = _entry_or_404(request.form.get("entry_id", type=int))
    db = get_db()
    db.execute("DELETE FROM menu_entries WHERE id = ?", (entry["id"],))
    log_action(g.user["display_name"], f"Removed {entry['name']} from {entry['meal_period']} ({entry['menu_date']})")
    db.commit()
    flash(f"Removed {entry['name']}.", "info")
    return redirect(url_for("staff.dashboard", date=entry["menu_date"], period=entry["meal_period"]))


@bp.post("/menu/all-available")
@login_required
def all_available():
    menu_date = ml.parse_date(request.form.get("date"))
    period = request.form.get("period")
    if period in ml.MEAL_PERIODS:
        db = get_db()
        db.execute("UPDATE menu_entries SET available = 1, updated_by = ?, updated_at = ?"
                   " WHERE menu_date = ? AND meal_period = ?",
                   (g.user["username"], now_str(), menu_date, period))
        log_action(g.user["display_name"], f"Marked everything available for {period} ({menu_date})")
        db.commit()
        flash("Everything marked as available.", "success")
    return redirect(url_for("staff.dashboard", date=menu_date, period=period))


# ------------------------------------------------------------------ food items (managers)
FOOD_FIELDS = {
    # field: (type, required)
    "name": (str, True), "description": (str, False), "emoji": (str, False),
    "station": (str, True), "category": (str, True), "serving_size": (str, True),
    "calories": (int, True), "protein_g": (float, True), "carbs_g": (float, True), "fat_g": (float, True),
    "sugar_g": (float, True), "fiber_g": (float, False), "sodium_mg": (int, False),
}
CATEGORIES = ["Breakfast", "Entree", "Side", "Dessert", "Drink"]


def nice_label(field):
    """protein_g -> protein, serving_size -> serving size (for error messages)"""
    for unit in ("_mg", "_g"):
        if field.endswith(unit):
            field = field[: -len(unit)]
    return field.replace("_", " ")


def parse_food_form(form):
    """Validate the add/edit food form. Returns (values, errors)."""
    values, errors = {}, []
    for field, (kind, required) in FOOD_FIELDS.items():
        raw = form.get(field, "").strip()
        if not raw:
            if required:
                errors.append(f"{nice_label(field)} is required")
            values[field] = "" if kind is str else 0
            continue
        if kind is str:
            values[field] = raw[:200]
        else:
            try:
                values[field] = kind(raw)
                if values[field] < 0:
                    errors.append(f"{nice_label(field)} can't be negative")
            except ValueError:
                errors.append(f"{nice_label(field)} must be a number")
    if values.get("category") and values["category"] not in CATEGORIES:
        errors.append("pick a valid category")
    values["emoji"] = values.get("emoji") or "🍽️"
    for diet_col in ml.DIETS.values():
        values[diet_col] = 1 if form.get(diet_col) else 0
    # vegan food is always vegetarian too
    if values["is_vegan"]:
        values["is_vegetarian"] = 1
    values["allergens"] = ",".join(a for a in ml.ALLERGENS if form.get(f"allergen_{a}"))
    return values, errors


@bp.get("/foods")
@manager_required
def foods():
    rows = get_db().execute("SELECT * FROM food_items ORDER BY active DESC, station, name").fetchall()
    return render_template("staff/foods.html", foods=[ml.food_to_dict(r) for r in rows])


@bp.route("/foods/new", methods=["GET", "POST"])
@bp.route("/foods/<int:food_id>/edit", methods=["GET", "POST"])
@manager_required
def edit_food(food_id=None):
    food = None
    if food_id is not None:
        food = ml.get_food(food_id)
        if food is None:
            abort(404)

    if request.method == "POST":
        values, errors = parse_food_form(request.form)
        if errors:
            for e in errors:
                flash(e.capitalize() + ".", "error")
            food = {**(food or {}), **values, "allergens": values["allergens"].split(",")}
        else:
            db = get_db()
            cols = list(values.keys())
            try:
                if food_id is None:
                    db.execute(f"INSERT INTO food_items ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                               [values[c] for c in cols])
                    action = f"Created food item {values['name']}"
                else:
                    db.execute(f"UPDATE food_items SET {', '.join(c + ' = ?' for c in cols)} WHERE id = ?",
                               [values[c] for c in cols] + [food_id])
                    action = f"Edited food item {values['name']}"
                log_action(g.user["display_name"], action)
                db.commit()
                flash(action + ".", "success")
                return redirect(url_for("staff.foods"))
            except Exception as exc:  # most likely a duplicate name
                db.rollback()
                if "UNIQUE" in str(exc):
                    flash("A food with that name already exists.", "error")
                else:
                    raise
                food = {**(food or {}), **values, "allergens": values["allergens"].split(",")}

    return render_template("staff/food_form.html", food=food, categories=CATEGORIES,
                           stations=ml.STATION_ORDER, diets=ml.DIETS, diet_labels=ml.DIET_LABELS,
                           allergens=ml.ALLERGENS)


@bp.post("/foods/<int:food_id>/toggle-active")
@manager_required
def toggle_active(food_id):
    food = ml.get_food(food_id)
    if food is None:
        abort(404)
    db = get_db()
    db.execute("UPDATE food_items SET active = ? WHERE id = ?", (0 if food["active"] else 1, food_id))
    log_action(g.user["display_name"], f"{'Retired' if food['active'] else 'Restored'} {food['name']}")
    db.commit()
    return redirect(url_for("staff.foods"))
