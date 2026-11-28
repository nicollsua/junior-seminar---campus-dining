"""Tests for the pages, the JSON API, and the staff tools."""
import pytest


# ------------------------------------------------------------------ public pages
@pytest.mark.parametrize("url", ["/", "/menu", "/builder", "/dashboard", "/staff/login"])
def test_public_pages_load(client, url):
    res = client.get(url)
    assert res.status_code == 200
    assert b"Campus Dining" in res.data


def test_home_has_diet_filters(client):
    html = client.get("/").get_data(as_text=True)
    for diet in ("vegan", "vegetarian", "gluten_free", "halal"):
        assert f'data-diet="{diet}"' in html


# ------------------------------------------------------------------ API
def test_api_foods_and_filters(client):
    all_foods = client.get("/api/foods").get_json()
    vegan = client.get("/api/foods?diet=vegan").get_json()
    assert 0 < vegan["count"] < all_foods["count"]
    assert all("vegan" in f["diets"] for f in vegan["items"])


def test_api_food_detail_and_404(client):
    food = client.get("/api/foods/1").get_json()
    assert food["name"] and "calories" in food
    assert client.get("/api/foods/99999").status_code == 404


def test_api_menu(client):
    data = client.get("/api/menu?date=2026-12-02&period=lunch").get_json()
    assert data["period"] == "lunch" and data["date"] == "2026-12-02"
    assert data["count"] == data["available_count"] > 0
    assert data["last_update"] is None  # nobody updated it yet


def test_api_menu_rejects_bad_period(client):
    res = client.get("/api/menu?period=brunch")
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_api_menu_bad_date_falls_back_to_today(client):
    data = client.get("/api/menu?date=not-a-date&period=lunch").get_json()
    assert data["is_today"]


def test_api_meal(client):
    res = client.post("/api/meal", json={"items": [{"id": 1, "qty": 2}], "goal": "low_carb"})
    data = res.get_json()
    assert res.status_code == 200
    assert data["items"][0]["qty"] == 2 and data["goal"] == "low_carb"


def test_api_meal_bad_body(client):
    assert client.post("/api/meal", json={"items": "nope"}).status_code == 400
    assert client.post("/api/meal", data="garbage").get_json()["items"] == []


def test_no_per_item_prices(client):
    # Fisk charges one flat price per meal, so foods shouldn't have prices
    food = client.get("/api/foods/1").get_json()
    assert "price" not in food
    assert client.post("/api/meal", json={"items": [{"id": 1}]}).get_json()["meal_price"] == 15.0


def test_api_stats(client):
    data = client.get("/api/stats").get_json()
    assert data["kpis"]["total_items"] > 0
    assert data["kpis"]["meal_price"] == 15.0
    assert len(data["top_lean_protein"]) == 10
    assert [d["label"] for d in data["diet_counts"]] == ["Vegan", "Vegetarian", "Gluten-Free", "Halal"]


# ------------------------------------------------------------------ staff
def test_staff_requires_login(client):
    res = client.get("/staff/")
    assert res.status_code == 302 and "/staff/login" in res.headers["Location"]


def test_bad_login(client, staff):
    res = staff.login(password="wrong")
    assert res.status_code == 200
    assert b"Wrong username or password" in res.data


def test_post_without_csrf_is_rejected(client):
    res = client.post("/staff/login", data={"username": "worker", "password": "fisk2026"})
    assert res.status_code == 400


def test_open_redirect_blocked(client, staff):
    from tests.conftest import get_csrf
    token = get_csrf(client)
    res = client.post("/staff/login?next=https://evil.example.com",
                      data={"username": "worker", "password": "fisk2026", "csrf_token": token})
    assert res.headers["Location"].endswith("/staff/")


def test_worker_can_mark_item_ran_out(client, staff):
    assert staff.login().status_code == 302
    menu = client.get("/api/menu?date=2026-12-02&period=lunch").get_json()
    item = menu["items"][0]

    html = client.get("/staff/?date=2026-12-02&period=lunch").get_data(as_text=True)
    import re
    entry_id = int(re.search(rf'data-entry="(\d+)"[^>]*aria-label="{re.escape(item["name"])} available"', html).group(1))

    res = client.post("/staff/menu/toggle", json={"entry_id": entry_id, "available": False},
                      headers={"X-CSRF-Token": staff.token()})
    assert res.get_json() == {"ok": True, "available": False}

    after = client.get("/api/menu?date=2026-12-02&period=lunch").get_json()
    assert after["available_count"] == menu["available_count"] - 1
    assert after["last_update"]["by"] == "Student Worker"
    sold_out = next(i for i in after["items"] if i["id"] == item["id"])
    assert sold_out["available"] is False


def test_toggle_requires_csrf_header(client, staff):
    staff.login()
    res = client.post("/staff/menu/toggle", json={"entry_id": 1, "available": False})
    assert res.status_code == 400


def test_worker_can_add_and_remove_food(client, staff):
    staff.login()
    client.get("/api/menu?date=2026-12-02&period=breakfast")  # make sure the menu exists
    salmon = next(f for f in client.get("/api/foods?q=salmon").get_json()["items"])
    res = client.post("/staff/menu/add", data={
        "csrf_token": staff.token(), "food_id": salmon["id"], "date": "2026-12-02", "period": "breakfast"})
    assert res.status_code == 302
    names = [i["name"] for i in client.get("/api/menu?date=2026-12-02&period=breakfast").get_json()["items"]]
    assert "Grilled Salmon" in names


def test_worker_cannot_edit_foods(client, staff):
    staff.login("worker")
    res = client.get("/staff/foods")
    assert res.status_code == 302


def test_manager_can_create_food(client, staff):
    staff.login("manager")
    assert client.get("/staff/foods").status_code == 200
    token = staff.token()
    form = {
        "csrf_token": token, "name": "Hot Honey Wings", "station": "Grill", "category": "Entree",
        "serving_size": "6 wings", "calories": "540", "protein_g": "34",
        "carbs_g": "20", "fat_g": "36", "sugar_g": "14", "is_vegan": "on", "allergen_soy": "on",
    }
    res = client.post("/staff/foods/new", data=form)
    assert res.status_code == 302

    wings = client.get("/api/foods?q=Hot Honey").get_json()["items"][0]
    assert wings["allergens"] == ["soy"]
    assert wings["is_vegetarian"]  # vegan automatically counts as vegetarian

    # same name again -> friendly error, not a crash
    res = client.post("/staff/foods/new", data=form, follow_redirects=True)
    assert b"already exists" in res.data


def test_manager_form_validation(client, staff):
    staff.login("manager")
    res = client.post("/staff/foods/new", data={
        "csrf_token": staff.token(), "name": "", "station": "Grill", "category": "Entree",
        "serving_size": "1", "calories": "lots", "protein_g": "-2", "carbs_g": "1",
        "fat_g": "1", "sugar_g": "1"})
    html = res.get_data(as_text=True)
    assert "Name is required" in html
    assert "Calories must be a number" in html
    assert "Protein can&#39;t be negative" in html or "Protein can't be negative" in html


def test_old_database_gets_rebuilt(tmp_path):
    """If someone ran an older version (with prices), the app should rebuild the database instead of crashing."""
    import sqlite3
    from dining import create_app

    db_path = tmp_path / "old.sqlite3"
    with sqlite3.connect(db_path) as conn:
        conn.execute("CREATE TABLE food_items (id INTEGER PRIMARY KEY, name TEXT, price REAL)")
    conn.close()

    app = create_app({"TESTING": True, "DATABASE": str(db_path)})
    assert app.test_client().get("/api/foods").get_json()["count"] > 0


def test_manager_can_retire_food(client, staff):
    staff.login("manager")
    before = client.get("/api/foods").get_json()["count"]
    client.post("/staff/foods/1/toggle-active", data={"csrf_token": staff.token()})
    assert client.get("/api/foods").get_json()["count"] == before - 1
    assert client.get("/api/foods/1").status_code == 404


def test_logout(client, staff):
    staff.login()
    client.post("/staff/logout", data={"csrf_token": staff.token()})
    assert client.get("/staff/").status_code == 302
