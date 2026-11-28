"""The "brains" of the app: menus, filters, meal math, and stats.

Keeping this separate from the routes made it way easier to test.
"""
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from flask import current_app

from . import seed_data
from .db import get_db, now_str

MEAL_PERIODS = ("breakfast", "lunch", "dinner")

# Placeholder hours (Mon-Fri vs weekends). Easy to change if the real hours are different.
HOURS = {
    "weekday": {
        "breakfast": (time(7, 0), time(10, 0)),
        "lunch": (time(11, 0), time(14, 0)),
        "dinner": (time(16, 30), time(19, 30)),
    },
    "weekend": {
        "breakfast": (time(9, 0), time(11, 0)),
        "lunch": (time(11, 30), time(14, 0)),
        "dinner": (time(16, 30), time(19, 0)),
    },
}

DIETS = {
    "vegan": "is_vegan",
    "vegetarian": "is_vegetarian",
    "gluten_free": "is_gluten_free",
    "halal": "is_halal",
}
DIET_LABELS = {"vegan": "Vegan", "vegetarian": "Vegetarian", "gluten_free": "Gluten-Free", "halal": "Halal"}

ALLERGENS = ["milk", "eggs", "wheat", "soy", "fish", "sesame"]

# the order stations show up on the menu (roughly how you walk through the caf)
STATION_ORDER = ["Breakfast Bar", "Home Style", "Grill", "Global Eats", "Fresh Greens", "Bakery & Sweets", "Drinks"]

# FDA daily values for a 2,000 calorie diet, plus a couple of fitness presets
GOALS = {
    "standard": {"label": "Standard (2,000 cal)", "calories": 2000, "protein_g": 50, "carbs_g": 275,
                 "fat_g": 78, "sugar_g": 50, "fiber_g": 28, "sodium_mg": 2300},
    "high_protein": {"label": "High Protein / Gym", "calories": 2400, "protein_g": 150, "carbs_g": 250,
                     "fat_g": 80, "sugar_g": 50, "fiber_g": 30, "sodium_mg": 2300},
    "low_carb": {"label": "Lower Carb", "calories": 1800, "protein_g": 110, "carbs_g": 130,
                 "fat_g": 90, "sugar_g": 30, "fiber_g": 25, "sodium_mg": 2300},
}

NUTRIENTS = ["calories", "protein_g", "carbs_g", "fat_g", "sugar_g", "fiber_g", "sodium_mg"]

SORTS = {
    "name": "name ASC",
    "protein": "protein_g DESC",
    "calories_low": "calories ASC",
    "calories_high": "calories DESC",
    "price_low": "price ASC",
    "protein_per_dollar": "(protein_g / CASE WHEN price > 0 THEN price ELSE 1 END) DESC",
}


# ---------------------------------------------------------------- time helpers
def nashville_now():
    return datetime.now(ZoneInfo(current_app.config["TIMEZONE"]))


def today_str():
    return nashville_now().date().isoformat()


def hours_for(d):
    return HOURS["weekend" if d.weekday() >= 5 else "weekday"]


def fmt_time(t):
    return t.strftime("%I:%M %p").lstrip("0")


def current_period(now=None):
    """Figure out which meal is being served right now (or which one is next).

    Returns a dict like:
      {"period": "lunch", "is_open": True, "label": "Lunch", "message": "Open until 2:00 PM"}
    """
    now = now or nashville_now()
    hours = hours_for(now.date())
    t = now.time()

    for period in MEAL_PERIODS:
        start, end = hours[period]
        if start <= t < end:
            return {"period": period, "is_open": True, "label": period.title(),
                    "message": f"Open until {fmt_time(end)}"}

    # closed: show the next meal coming up today
    for period in MEAL_PERIODS:
        start, _ = hours[period]
        if t < start:
            return {"period": period, "is_open": False, "label": period.title(),
                    "message": f"Closed right now. {period.title()} starts at {fmt_time(start)}"}

    # after dinner -> show tomorrow's breakfast would be confusing, so keep showing dinner
    _, dinner_end = hours["dinner"]
    return {"period": "dinner", "is_open": False, "label": "Dinner",
            "message": f"Closed for the night (dinner ended at {fmt_time(dinner_end)}). See you tomorrow!"}


def hours_table(d=None):
    d = d or nashville_now().date()
    return [
        {"period": p, "label": p.title(), "start": fmt_time(s), "end": fmt_time(e)}
        for p, (s, e) in hours_for(d).items()
    ]


def parse_date(value):
    """Return a valid YYYY-MM-DD string, or today if the value is junk."""
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        return today_str()


# ---------------------------------------------------------------- foods
def food_to_dict(row):
    d = dict(row)
    for key in ("is_vegan", "is_vegetarian", "is_gluten_free", "is_halal", "active"):
        if key in d:
            d[key] = bool(d[key])
    if "available" in d:
        d["available"] = bool(d["available"])
    d["allergens"] = [a for a in (d.get("allergens") or "").split(",") if a]
    d["diets"] = [name for name, col in DIETS.items() if d.get(col)]
    return d


def build_filters(diets=(), exclude_allergens=(), search="", station="", category=""):
    """Turn the filter options into a SQL WHERE clause + params (always parameterized!)."""
    where, params = ["f.active = 1"], []
    for diet in diets:
        if diet in DIETS:  # only allow known columns so nobody can inject SQL
            where.append(f"f.{DIETS[diet]} = 1")
    for allergen in exclude_allergens:
        if allergen in ALLERGENS:
            where.append("(',' || f.allergens || ',') NOT LIKE ?")
            params.append(f"%,{allergen},%")
    if search:
        where.append("(f.name LIKE ? OR f.description LIKE ?)")
        params += [f"%{search}%", f"%{search}%"]
    if station:
        where.append("f.station = ?")
        params.append(station)
    if category:
        where.append("f.category = ?")
        params.append(category)
    return " AND ".join(where), params


def list_foods(sort="name", **filters):
    where, params = build_filters(**filters)
    order = SORTS.get(sort, SORTS["name"])
    rows = get_db().execute(f"SELECT f.* FROM food_items f WHERE {where} ORDER BY {order}", params).fetchall()
    return [food_to_dict(r) for r in rows]


def get_food(food_id):
    row = get_db().execute("SELECT * FROM food_items WHERE id = ?", (food_id,)).fetchone()
    return food_to_dict(row) if row else None


def stations():
    return [r[0] for r in get_db().execute(
        "SELECT DISTINCT station FROM food_items WHERE active = 1 ORDER BY station")]


# ---------------------------------------------------------------- menus
def ensure_menu(menu_date):
    """If nobody has set up a menu for this date yet, fill it in from the weekly rotation.

    This way the site always shows *something*, and student workers just have to
    flip items on/off instead of typing the whole menu every shift.
    """
    db = get_db()
    exists = db.execute("SELECT 1 FROM menu_entries WHERE menu_date = ? LIMIT 1", (menu_date,)).fetchone()
    if exists:
        return False

    weekday = date.fromisoformat(menu_date).weekday()
    name_to_id = {r["name"]: r["id"] for r in db.execute("SELECT id, name FROM food_items WHERE active = 1")}

    for period in MEAL_PERIODS:
        names = seed_data.EVERY_DAY[period] + seed_data.ROTATION[period][weekday]
        for name in dict.fromkeys(names):  # dict.fromkeys = remove duplicates but keep order
            if name in name_to_id:
                db.execute(
                    "INSERT OR IGNORE INTO menu_entries (food_id, menu_date, meal_period, available, updated_by, updated_at)"
                    " VALUES (?, ?, ?, 1, 'rotation', ?)",
                    (name_to_id[name], menu_date, period, now_str()),
                )
    db.commit()
    return True


def get_menu(menu_date, period, include_unavailable=True, **filters):
    ensure_menu(menu_date)
    where, params = build_filters(**filters)
    sql = f"""
        SELECT f.*, m.available, m.updated_by, m.updated_at, m.id AS entry_id
        FROM menu_entries m JOIN food_items f ON f.id = m.food_id
        WHERE m.menu_date = ? AND m.meal_period = ? AND {where}
    """
    if not include_unavailable:
        sql += " AND m.available = 1"
    station_rank = " ".join(f"WHEN '{s}' THEN {i}" for i, s in enumerate(STATION_ORDER))
    sql += f" ORDER BY CASE f.station {station_rank} ELSE 99 END," \
           " CASE f.category WHEN 'Side' THEN 1 WHEN 'Dessert' THEN 2 WHEN 'Drink' THEN 3 ELSE 0 END, f.name"
    rows = get_db().execute(sql, [menu_date, period] + params).fetchall()
    return [food_to_dict(r) for r in rows]


def last_update(menu_date):
    row = get_db().execute(
        """SELECT m.updated_by, m.updated_at, s.display_name
           FROM menu_entries m LEFT JOIN staff_users s ON s.username = m.updated_by
           WHERE m.menu_date = ? AND m.updated_by != 'rotation'
           ORDER BY m.updated_at DESC LIMIT 1""",
        (menu_date,),
    ).fetchone()
    if not row:
        return None
    return {"by": row["display_name"] or row["updated_by"], "at": row["updated_at"]}


# ---------------------------------------------------------------- meal builder math
def meal_totals(items, goal="standard"):
    """items = list of {"id": food_id, "qty": n}. Returns totals, cost, %DV, and macro split."""
    goal_info = GOALS.get(goal, GOALS["standard"])
    totals = {n: 0.0 for n in NUTRIENTS}
    cost = 0.0
    lines = []

    for item in items:
        try:
            food_id, qty = int(item.get("id")), int(item.get("qty", 1))
        except (TypeError, ValueError, AttributeError):
            continue
        if qty <= 0:
            continue
        qty = min(qty, 20)  # nobody is eating 50 cookies (hopefully)
        food = get_food(food_id)
        if not food:
            continue
        for n in NUTRIENTS:
            totals[n] += food[n] * qty
        cost += food["price"] * qty
        lines.append({"id": food["id"], "name": food["name"], "emoji": food["emoji"], "qty": qty,
                      "price": food["price"], "calories": food["calories"], "protein_g": food["protein_g"],
                      "carbs_g": food["carbs_g"], "fat_g": food["fat_g"]})

    totals = {k: round(v, 1) for k, v in totals.items()}
    percent_dv = {n: round(100 * totals[n] / goal_info[n]) if goal_info[n] else 0 for n in NUTRIENTS}

    # where the calories come from (protein & carbs = 4 cal/g, fat = 9 cal/g)
    macro_cals = {"protein": totals["protein_g"] * 4, "carbs": totals["carbs_g"] * 4, "fat": totals["fat_g"] * 9}
    macro_total = sum(macro_cals.values())
    macro_split = {k: round(100 * v / macro_total) if macro_total else 0 for k, v in macro_cals.items()}

    return {
        "items": lines,
        "totals": totals,
        "cost": round(cost, 2),
        "goal": goal if goal in GOALS else "standard",
        "goal_values": goal_info,
        "percent_dv": percent_dv,
        "macro_split": macro_split,
        "protein_per_dollar": round(totals["protein_g"] / cost, 1) if cost else 0,
    }


# ---------------------------------------------------------------- dashboard stats
def stats():
    """Everything the Insights page needs in one call."""
    db = get_db()
    foods = list_foods()  # all active foods
    today = today_str()
    status = current_period()
    now_menu = get_menu(today, status["period"])

    def avg(values):
        values = list(values)
        return round(sum(values) / len(values), 1) if values else 0

    by_station = {}
    for f in foods:
        by_station.setdefault(f["station"], []).append(f)
    station_names = [s for s in STATION_ORDER if s in by_station] + \
                    [s for s in by_station if s not in STATION_ORDER]

    macro_by_station = []
    for s in station_names:
        items = [f for f in by_station[s] if f["calories"] > 0]
        p = sum(f["protein_g"] * 4 for f in items)
        c = sum(f["carbs_g"] * 4 for f in items)
        fat = sum(f["fat_g"] * 9 for f in items)
        total = p + c + fat or 1
        macro_by_station.append({"station": s, "protein": round(100 * p / total),
                                 "carbs": round(100 * c / total), "fat": round(100 * fat / total)})

    categories = {}
    for f in foods:
        categories.setdefault(f["category"], []).append(f["price"])

    paid_protein = [f for f in foods if f["price"] > 0 and f["protein_g"] > 0]
    top_ppd = sorted(paid_protein, key=lambda f: f["protein_g"] / f["price"], reverse=True)[:10]

    ran_out = db.execute(
        """SELECT f.name, COUNT(*) AS times FROM menu_entries m JOIN food_items f ON f.id = m.food_id
           WHERE m.available = 0 GROUP BY f.id ORDER BY times DESC, f.name LIMIT 5""").fetchall()

    available_now = [f for f in now_menu if f["available"]]
    return {
        "kpis": {
            "total_items": len(foods),
            "on_menu_now": len(now_menu),
            "available_now": len(available_now),
            "period": status["label"],
            "vegan_now": sum(1 for f in available_now if f["is_vegan"]),
            "avg_price": avg(f["price"] for f in foods),
            "avg_entree_calories": round(avg(f["calories"] for f in foods if f["category"] == "Entree")),
        },
        "top_protein_per_dollar": [
            {"name": f["name"], "value": round(f["protein_g"] / f["price"], 1),
             "protein_g": f["protein_g"], "price": f["price"]} for f in top_ppd],
        "avg_calories_by_station": [
            {"label": s, "value": round(avg(f["calories"] for f in by_station[s]))} for s in station_names],
        "avg_price_by_category": [
            {"label": c, "value": round(sum(v) / len(v), 2)} for c, v in sorted(categories.items())],
        "macro_by_station": macro_by_station,
        # a list (not a dict) because Flask sorts dict keys and I want this order
        "diet_counts": [{"label": label, "value": sum(1 for f in foods if f[DIETS[key]])}
                        for key, label in DIET_LABELS.items()],
        "price_vs_protein": [
            {"name": f["name"], "x": f["price"], "y": f["protein_g"], "calories": f["calories"]}
            for f in foods if f["category"] in ("Entree", "Breakfast")],
        "most_ran_out": [dict(r) for r in ran_out],
    }
