-- Campus Dining Dashboard database
-- SQLite. Run through `flask --app run init-db` (or it runs automatically the first time).

-- bump this number whenever the tables change, so old databases get rebuilt
PRAGMA user_version = 2;

DROP TABLE IF EXISTS update_log;
DROP TABLE IF EXISTS menu_entries;
DROP TABLE IF EXISTS food_items;
DROP TABLE IF EXISTS staff_users;

-- every food the caf can serve, with nutrition per serving
CREATE TABLE food_items (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT    NOT NULL UNIQUE,
    description    TEXT    NOT NULL DEFAULT '',
    emoji          TEXT    NOT NULL DEFAULT '🍽️',
    station        TEXT    NOT NULL,           -- Home Style, Grill, Global Eats, etc.
    category       TEXT    NOT NULL,           -- Entree, Side, Dessert, Breakfast, Drink
    serving_size   TEXT    NOT NULL,
    calories       INTEGER NOT NULL CHECK (calories >= 0),
    protein_g      REAL    NOT NULL CHECK (protein_g >= 0),
    carbs_g        REAL    NOT NULL CHECK (carbs_g >= 0),
    fat_g          REAL    NOT NULL CHECK (fat_g >= 0),
    sugar_g        REAL    NOT NULL CHECK (sugar_g >= 0),
    fiber_g        REAL    NOT NULL DEFAULT 0,
    sodium_mg      INTEGER NOT NULL DEFAULT 0,
    is_vegan       INTEGER NOT NULL DEFAULT 0,
    is_vegetarian  INTEGER NOT NULL DEFAULT 0,
    is_gluten_free INTEGER NOT NULL DEFAULT 0,
    is_halal       INTEGER NOT NULL DEFAULT 0,
    allergens      TEXT    NOT NULL DEFAULT '',  -- comma separated, ex: "milk,wheat"
    active         INTEGER NOT NULL DEFAULT 1    -- 0 = retired from the menu
);

-- what is actually being served on a date + meal period
CREATE TABLE menu_entries (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    food_id     INTEGER NOT NULL REFERENCES food_items (id) ON DELETE CASCADE,
    menu_date   TEXT    NOT NULL,              -- YYYY-MM-DD
    meal_period TEXT    NOT NULL CHECK (meal_period IN ('breakfast', 'lunch', 'dinner')),
    available   INTEGER NOT NULL DEFAULT 1,    -- 0 = ran out / not out yet
    updated_by  TEXT,
    updated_at  TEXT,
    UNIQUE (food_id, menu_date, meal_period)
);

CREATE INDEX idx_menu_date ON menu_entries (menu_date, meal_period);

-- student workers + dining staff who can update the menu
CREATE TABLE staff_users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    display_name  TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'student_worker'  -- or 'manager'
);

-- so everyone can see who updated the menu and when
CREATE TABLE update_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL,
    action     TEXT NOT NULL,
    created_at TEXT NOT NULL
);
