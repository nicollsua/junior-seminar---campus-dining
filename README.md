# Campus Dining Data Dashboard 🍽️

**CSCI 310: Junior Seminar · Fall 2026 · Nicoll Suarez · Fisk University (Nashville, TN)**

A mobile-friendly website that shows what's being served in the caf, with nutrition info, dietary filters, a meal builder, and charts. Student workers can update it every shift so the menu is actually accurate.

> **👩‍🏫 Grading / want to try it?** See **[HOW_TO_RUN.md](HOW_TO_RUN.md)**. On Windows just double-click `start.bat`, on Mac run `bash start.sh`. It sets everything up and opens the site.

![Available Now page](docs/screenshots/available-now.png)

---

## Why I made this

Our cafeteria doesn't post any macros (calories, carbs, fat, protein), and there's no posted menu, so you don't know what's there until you walk in. That's annoying for everyone, but it's really hard if you have a dietary restriction (vegan, halal, gluten-free, etc.) or if you're trying to hit fitness goals.

So the goal of this project was to build something that:
- shows every food with **nutrition info**
- lets you **build a meal** and see your total macros before you get in line
- has **filters** for dietary restrictions and allergens
- gets **updated by staff/student workers each shift** so it's always up to date
- works well on your **phone**, since that's what everyone's going to use it on
- is open to students, staff, and the public (no login needed to look at the menu)

---

## Features

| Feature (from my proposal) | Where it is |
|---|---|
| Nutrition info for all foods | Every food card + the **More Info** popup with a full Nutrition Facts label |
| Meal builder (combine foods, see totals) | **Meal Builder** page: totals, macro donut chart, % of daily goal |
| Dietary filters | Vegan, Vegetarian, Gluten-Free, Halal + "avoid" filters for milk, eggs, wheat, soy, fish, sesame |
| Daily updates from student workers | **Staff** page: flip an item off when it runs out, add/remove foods, everyone sees who updated it last |
| Interactive graphs and charts | **More Info** donut charts + the **Insights** page (6 charts with hover tooltips) |
| Mobile dashboard | Responsive layout with a bottom tab bar on phones |

**Extra stuff I added along the way:**
- **Available Now** knows what meal it is (breakfast/lunch/dinner) based on Nashville time and shows whether the caf is open
- A **weekly rotation menu** fills in each day automatically, so workers only have to flip things on/off instead of typing the whole menu every shift
- Southern / Nashville food in the data: hot chicken, fried catfish, mac & cheese, collard greens, candied yams, cornbread, banana pudding, peach cobbler, sweet tea 🍑
- **Fitness goals** in the meal builder (Standard 2,000 cal, High Protein / Gym, Lower Carb)
- **Save meals** on your device and **share a meal** with a link
- **Sort by leanest protein** (most protein per calorie, for my gym people 💪)
- Shows the real Fisk setup: **one flat price per meal ($15, or a swipe / dining points)** instead of per-item prices, plus the real caf hours (breakfast 7-10am, lunch 11am-2pm, dinner 4-7pm)
- **Manager vs. student worker** accounts. Workers update the menu, managers can also add/edit/retire foods
- A **"Runs out the most"** list so the kitchen knows what to make more of
- Every chart has a **"Show data"** table for accessibility

### Screenshots

| More Info popup | Meal Builder |
|---|---|
| ![More info](docs/screenshots/more-info.png) | ![Meal builder](docs/screenshots/meal-builder.png) |

| Insights | Staff shift update |
|---|---|
| ![Insights](docs/screenshots/insights.png) | ![Staff page](docs/screenshots/staff-shift-update.png) |

<img src="docs/screenshots/mobile.png" alt="Mobile view" width="300">

---

## Tech stack

My proposal said "Streamlit or React" for the frontend and "Flask/Django" for the backend. Here's what I ended up using and why:

- **Backend:** Python + **Flask**. Smaller than Django and easier for a project this size.
- **Database:** **SQLite** with plain SQL (no ORM). It's one file and needs no setup. I wanted to practice writing the queries myself.
- **Frontend:** Flask (Jinja) templates + plain **JavaScript** + CSS. I didn't go with Streamlit because it doesn't really do logins or a custom mobile layout, and React would've meant installing Node and a whole build setup for not much gain.
- **Charts:** **Chart.js**
- **Testing:** **pytest**

No API keys or paid services needed.

---

## How to run it

**Easiest way:** double-click **`start.bat`** (Windows) or run **`bash start.sh`** (Mac/Linux). It makes the virtual environment, installs everything, and opens the site in your browser. Full step-by-step instructions with troubleshooting are in **[HOW_TO_RUN.md](HOW_TO_RUN.md)**.

**Manual way** (you need **Python 3.9+**):

```bash
# 1. clone it
git clone https://github.com/nicollsua/junior-seminar---campus-dining.git
cd junior-seminar---campus-dining

# 2. make a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Mac / Linux

# 3. install everything
pip install -r requirements.txt

# 4. run it
python run.py --open
```

It opens **http://127.0.0.1:5050** (if that port is taken it uses the next free one and prints the link). I didn't use Flask's usual port 5000 because Macs use it for AirPlay. Use `python run.py --debug` while working on the code so changes reload automatically.

The database gets created automatically the first time you run it. To reset it back to the starter data:

```bash
flask --app run init-db
```

**Want to try it on your phone?** Run `python run.py --host`, then on your phone (same wifi) go to `http://<your computer's IP>:5050`.

### Staff logins (demo)

| Username | Password | Can do |
|---|---|---|
| `worker` | `fisk2026` | Update the menu each shift |
| `manager` | `fisk2026` | Everything above + add/edit/retire food items |

> ⚠️ These are demo passwords. If this ever goes live, set `STAFF_PASSWORD` and `SECRET_KEY` as environment variables before creating the database.

### Run the tests

```bash
python -m pytest
```

There are 47 tests covering the filters, menu rotation, meal hours, meal math, the API, the staff login/permissions, and rebuilding an old database.

---

## Project structure

```
junior-seminar---campus-dining/
├── HOW_TO_RUN.md            # step-by-step guide for graders
├── start.bat               # one-click start (Windows)
├── start.sh                # one-command start (Mac/Linux)
├── run.py                  # starts the app
├── requirements.txt
├── render.yaml             # optional: deploy a live copy on Render
├── dining/
│   ├── __init__.py         # app factory (creates the Flask app)
│   ├── schema.sql          # database tables
│   ├── seed_data.py        # starter foods, weekly rotation, demo staff accounts
│   ├── db.py               # database connection + init-db command
│   ├── menu_logic.py       # filters, meal hours, rotation, meal totals, stats
│   ├── routes/
│   │   ├── pages.py        # public pages
│   │   ├── api.py          # JSON API used by the JavaScript
│   │   └── staff.py        # staff login + menu updates + food editing
│   ├── templates/          # HTML (Jinja) templates
│   └── static/             # CSS + JavaScript
├── tests/                  # pytest tests
└── docs/screenshots/
```

### Database

- **food_items**: name, station, category, serving size, calories, protein, carbs, fat, sugar, fiber, sodium, dietary tags, allergens (no prices, since every meal is the same flat price)
- **menu_entries**: which food is on which date + meal, and if it's available (or ran out)
- **staff_users**: staff accounts (passwords are hashed)
- **update_log**: every change staff make, with who did it and when

### API

The pages load their data from a small JSON API, so a mobile app could use the same endpoints later.

| Endpoint | What it does |
|---|---|
| `GET /api/menu?date=&period=` | Menu for a date + meal (supports the filters below) |
| `GET /api/foods` | All foods. Filters: `diet=vegan`, `exclude=milk`, `q=chicken`, `station=Grill`, `sort=protein` |
| `GET /api/foods/<id>` | One food |
| `POST /api/meal` | Send `{"items": [{"id": 1, "qty": 2}], "goal": "standard"}` and get totals back |
| `GET /api/stats` | Data for the Insights charts |
| `GET /api/meta` | Filter options, meal hours, current status |

---

## What went well ✅

- **Splitting the logic from the routes.** I put all the "thinking" (filters, meal math, rotation, stats) in `menu_logic.py`, so I could test it without clicking through the site every time.
- **The meal builder math happens on the server**, not in JavaScript, so the totals always match what's in the database. I made it match the rice + salmon + salad example from my presentation, and there's a test for that exact meal.
- **The weekly rotation idea.** At first I thought workers would have to enter the whole menu every shift, which nobody would actually do. Auto-filling from a rotation and having workers just flip switches is way more realistic.
- **Using an API.** Having the pages fetch from `/api/...` made the frontend simpler and means a future mobile app could reuse it.
- **Chart.js** was pretty easy to pick up once I figured out the options.

## Challenges I ran into 😤

1. **There's no real nutrition data.** That's literally the problem I'm trying to solve, so I had to estimate values from typical serving sizes. To catch typos, I wrote a test that checks that calories roughly equal `4×protein + 4×carbs + 9×fat`. It actually caught a mistake (my broccoli numbers didn't add up), so the test paid off right away.
2. **Flask was reordering my chart data.** My diet chart kept showing up in alphabetical order instead of the order I wanted. Turns out Flask sorts dictionary keys when it turns them into JSON, so I had to send a list instead.
3. **My changes weren't showing up.** When I ran the server without debug mode, Flask cached the templates, and the new HTML wasn't loading while the new JavaScript was. That broke the page and I was confused for a while. Lesson learned: use debug mode while developing.
4. **Time zones.** "Available Now" has to know if it's breakfast, lunch, or dinner in *Nashville*, not whatever time the server is in. I used Python's `zoneinfo`, but on Windows it also needs the `tzdata` package or it crashes.
5. **Security for the staff side.** I didn't want random people changing the menu, so I added hashed passwords, CSRF tokens on every form, and a check so the login page can't redirect you to some other website. The filters build SQL, so I only allow known column names and use parameters for everything else, to avoid SQL injection (there's a test for this too).
6. **Picking the right charts.** My first idea was a pie chart for dietary options, but one food can be vegan *and* gluten-free *and* halal, so the slices would add up to more than 100%. A bar chart made more sense. I also made sure the protein/carbs/fat colors are colorblind-friendly.
7. **Changing my mind about prices.** My proposal said "see total macros + cost", so at first I gave every food its own price and the meal builder added them up. Then I remembered that's not how our caf works: you pay one flat price per meal ($15 if you don't have a swipe or dining points) no matter what you get. So I took prices out of the database, the cards, the meal builder, and the charts, and replaced the "protein per dollar" stuff with "protein per 100 calories", which is more useful anyway. I also added a check so if someone already had the old database, the app rebuilds it automatically instead of crashing.
8. **Making sure other people can run it.** It worked on my laptop, but my graders have to be able to launch it too. I made `start.bat` / `start.sh` so it's basically double-click and go, and a [HOW_TO_RUN.md](HOW_TO_RUN.md) with troubleshooting. I also tested it by downloading a fresh copy from GitHub like a grader would.
9. **Making it work on phones.** The top nav didn't fit on small screens, so I added a bottom tab bar like a real app. I also had to make sure the meal builder still works if a browser blocks local storage (like some private modes).

## Limitations

- **Data accuracy:** nutrition values are estimates. The real dining staff would need to confirm them, especially allergens, halal, and gluten-free.
- **Menu variability:** the weekly rotation is a placeholder I made up (the meal hours and the $15 meal price are the real ones). They're easy to change in `seed_data.py` and `menu_logic.py`.
- **Technical constraints:** SQLite is great for a project like this, but for real campus traffic I'd switch to PostgreSQL and host it somewhere.
- **Limited scope:** it only covers one dining hall right now, and saved meals only live on your own device.

## Future extensions

- Personalized recommendations ("you have 40g protein left today, try...")
- Integration with campus apps / meal plan swipes
- Feedback and rating system for dishes
- Expanded analytics for dining services (what runs out, what nobody eats)
- A real mobile app version (the API is already there for it)
- Deploying it online so people can actually use it (`render.yaml` is already set up for this)

---

*Nutrition values are estimates for a typical serving. If you have a serious allergy, always double check with dining staff.*
