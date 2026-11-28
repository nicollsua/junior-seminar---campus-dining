"""Tests for the core logic: filters, rotation menus, meal hours, and meal totals."""
from datetime import datetime
from zoneinfo import ZoneInfo

from dining import menu_logic as ml
from dining import seed_data

CST = ZoneInfo("America/Chicago")


def test_seed_loads_every_food(app):
    with app.app_context():
        assert len(ml.list_foods()) == len(seed_data.FOODS)


def test_seed_calories_roughly_match_macros():
    # catches typos in the seed data: 4 cal/g protein & carbs, 9 cal/g fat
    for food in seed_data.FOODS:
        name, cal, p, c, f = food[0], food[6], food[7], food[8], food[9]
        if cal < 50:
            continue
        estimate = 4 * p + 4 * c + 9 * f
        assert abs(estimate - cal) / cal < 0.2, f"{name} macros don't add up ({estimate} vs {cal})"


def test_rotation_only_uses_real_foods():
    names = {f[0] for f in seed_data.FOODS}
    for period, days in seed_data.ROTATION.items():
        for day, items in days.items():
            for item in items:
                assert item in names, f"{item} in {period} rotation isn't a real food"
    for items in seed_data.EVERY_DAY.values():
        assert set(items) <= names


def test_vegan_filter_only_returns_vegan(app):
    with app.app_context():
        foods = ml.list_foods(diets=["vegan"])
        assert foods and all(f["is_vegan"] for f in foods)


def test_vegan_foods_are_also_vegetarian(app):
    with app.app_context():
        for f in ml.list_foods(diets=["vegan"]):
            assert f["is_vegetarian"], f["name"]


def test_multiple_filters_stack(app):
    with app.app_context():
        foods = ml.list_foods(diets=["vegan", "gluten_free"], exclude_allergens=["soy"])
        assert foods
        for f in foods:
            assert f["is_vegan"] and f["is_gluten_free"] and "soy" not in f["allergens"]


def test_allergen_filter_excludes_items(app):
    with app.app_context():
        names = [f["name"] for f in ml.list_foods(exclude_allergens=["milk"])]
        assert "Baked Mac & Cheese" not in names
        assert "Steamed Broccoli" in names


def test_unknown_filters_are_ignored_not_injected(app):
    with app.app_context():
        # a made-up diet name must not end up in the SQL
        foods = ml.list_foods(diets=["vegan; DROP TABLE food_items"], exclude_allergens=["nope"])
        assert len(foods) == len(seed_data.FOODS)


def test_search_finds_hot_chicken(app):
    with app.app_context():
        names = [f["name"] for f in ml.list_foods(search="hot chicken")]
        assert "Nashville Hot Chicken" in names and "Hot Chicken Sandwich" in names


def test_sort_by_protein(app):
    with app.app_context():
        foods = ml.list_foods(sort="protein")
        proteins = [f["protein_g"] for f in foods]
        assert proteins == sorted(proteins, reverse=True)


def test_menu_auto_fills_from_rotation(app):
    with app.app_context():
        # 2026-12-02 is a Wednesday -> hot chicken lunch
        names = [f["name"] for f in ml.get_menu("2026-12-02", "lunch")]
        assert "Nashville Hot Chicken" in names
        assert "Garden Salad" in names  # every-day item
        assert len(names) == len(set(names))  # no duplicates


def test_ensure_menu_only_runs_once(app):
    with app.app_context():
        assert ml.ensure_menu("2026-12-03") is True
        assert ml.ensure_menu("2026-12-03") is False


def at(hour, minute=0):
    """A time on Monday Dec 7 2026 in Nashville."""
    return datetime(2026, 12, 7, hour, minute, tzinfo=CST)


def test_current_period_during_meals():
    # breakfast 7-10am, lunch 11am-2pm, dinner 4-7pm
    assert ml.current_period(at(7, 0))["period"] == "breakfast"
    assert ml.current_period(at(9, 59))["period"] == "breakfast"
    assert ml.current_period(at(12, 15))["period"] == "lunch"
    assert ml.current_period(at(16, 0))["period"] == "dinner"
    for t in (at(7, 0), at(12, 15), at(16, 0), at(18, 59)):
        assert ml.current_period(t)["is_open"]


def test_current_period_between_meals():
    early = ml.current_period(at(5, 0))
    assert early["period"] == "breakfast" and not early["is_open"]
    assert "7:00 AM" in early["message"]

    gap = ml.current_period(at(10, 30))  # between breakfast and lunch
    assert gap["period"] == "lunch" and not gap["is_open"]

    afternoon = ml.current_period(at(15, 0))
    assert afternoon["period"] == "dinner" and not afternoon["is_open"]
    assert "4:00 PM" in afternoon["message"]

    late = ml.current_period(at(19, 0))  # dinner ends at 7
    assert late["period"] == "dinner" and not late["is_open"]


def test_same_hours_on_weekends():
    saturday_lunch = datetime(2026, 12, 5, 12, 0, tzinfo=CST)
    assert ml.current_period(saturday_lunch)["is_open"]


def test_meal_totals_rice_salmon_salad(app):
    """The example from my presentation: rice + salmon + salad."""
    with app.app_context():
        ids = {f["name"]: f["id"] for f in ml.list_foods()}
        result = ml.meal_totals([
            {"id": ids["Steamed White Rice"], "qty": 1},
            {"id": ids["Grilled Salmon"], "qty": 1},
            {"id": ids["Garden Salad"], "qty": 1},
        ])
        assert result["totals"]["calories"] == 205 + 290 + 70
        assert result["totals"]["carbs_g"] == 45 + 0 + 12
        assert result["meal_price"] == ml.MEAL_PRICE  # flat price no matter what you pick
        assert sum(result["macro_split"].values()) in (99, 100, 101)  # rounding


def test_meal_totals_quantity_and_bad_input(app):
    with app.app_context():
        result = ml.meal_totals([
            {"id": 1, "qty": 3},
            {"id": "abc"},          # junk
            {"id": 99999, "qty": 1},  # doesn't exist
            {"id": 2, "qty": -4},   # negative
        ])
        egg = ml.get_food(1)
        assert result["totals"]["calories"] == egg["calories"] * 3
        assert len(result["items"]) == 1


def test_meal_totals_empty(app):
    with app.app_context():
        result = ml.meal_totals([])
        assert result["totals"]["calories"] == 0 and result["protein_per_100_cal"] == 0
        assert result["macro_split"] == {"protein": 0, "carbs": 0, "fat": 0}


def test_goal_changes_percent_daily_value(app):
    with app.app_context():
        items = [{"id": 1, "qty": 1}]
        standard = ml.meal_totals(items, goal="standard")["percent_dv"]["protein_g"]
        gym = ml.meal_totals(items, goal="high_protein")["percent_dv"]["protein_g"]
        assert gym < standard
        assert ml.meal_totals(items, goal="made_up")["goal"] == "standard"
