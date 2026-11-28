# How to Run (for graders) 🍽️

This guide shows how to launch the **Campus Dining Data Dashboard** on your own computer. It takes about 2 minutes the first time. No accounts, API keys, or database setup needed.

**The only requirement is Python 3.9 or newer.** Check by opening a terminal and typing `python --version` (Mac: `python3 --version`). If you don't have it, download it from [python.org/downloads](https://www.python.org/downloads/). On Windows, **check "Add python.exe to PATH"** during install.

---

## Step 1: Get the code

**Option A: Download ZIP (easiest)**
1. On the GitHub page, click the green **Code** button → **Download ZIP**
2. Unzip it (right-click → Extract All on Windows, double-click on Mac)

**Option B: git**
```bash
git clone https://github.com/nicollsua/junior-seminar---campus-dining.git
cd junior-seminar---campus-dining
```

## Step 2: Start it

### Windows
Double-click **`start.bat`** in the project folder.

### Mac / Linux
Open Terminal in the project folder and run:
```bash
bash start.sh
```
(Tip for Mac: in Finder, right-click the folder → **New Terminal at Folder**.)

The script will:
1. create a virtual environment (first time only)
2. install the packages from `requirements.txt` (needs internet the first time)
3. start the app and **open it in your browser automatically**

You'll see a box in the terminal with the link, usually **http://127.0.0.1:5050**. Keep that window open while you use the site. Close it (or press `Ctrl+C`) to stop.

### Manual way (if you'd rather type the commands)
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac / Linux
pip install -r requirements.txt
python run.py --open
```

---

## Step 3: Things to try

| # | Try this | Feature from the proposal |
|---|---|---|
| 1 | On **Available Now**, switch between Breakfast / Lunch / Dinner and change the date | Always up-to-date menu |
| 2 | Click **More Info** on any food | Nutrition info for all foods + interactive chart |
| 3 | Tap **Vegan**, **Halal**, or **No milk** in the filters | Dietary filters |
| 4 | Click **+ Add** on a few foods, then open **Meal Builder** | Meal builder: combine foods, see totals |
| 5 | In Meal Builder, change the goal to **High Protein / Gym** | Health and fitness goals |
| 6 | Open **Insights** and hover over the charts | Interactive graphs and charts |
| 7 | Click **Staff** → log in as `worker` / `fisk2026` → turn off a food's switch → go back to **Available Now** | Daily updates from student workers |
| 8 | Log out, log in as `manager` / `fisk2026` → **Food Items** → **+ New food item** | Staff can update the menu |
| 9 | Make the browser window narrow (or open it on a phone, see below) | Mobile dashboard |

**Staff accounts (demo):**

| Username | Password | Role |
|---|---|---|
| `worker` | `fisk2026` | Student worker: updates what's available each shift |
| `manager` | `fisk2026` | Dining manager: everything above + add/edit foods |

**Note:** Fisk charges one flat price per meal ($15, or a meal swipe / dining points) no matter what you eat, so foods don't have individual prices. Nutrition numbers are estimates (the caf doesn't publish any, which is the problem this project solves).

---

## Run the automated tests (optional)

```bash
.venv\Scripts\python -m pytest      # Windows
.venv/bin/python -m pytest          # Mac / Linux
```
All 47 tests should pass.

## Open it on your phone (optional)
Start it with `python run.py --host` (with the virtual environment activated), then on a phone on the **same wifi** go to `http://<the computer's IP address>:5050`.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` / `Python was not found` | Install Python from python.org and check **"Add python.exe to PATH"**, then reopen the terminal. On Windows you can also try `py` instead of `python`. |
| `start.sh: Permission denied` | Run it with `bash start.sh` (not `./start.sh`). |
| `pip install` fails | It needs internet the first time. If you're on school wifi with a proxy, try another network. |
| The browser didn't open | Copy the link from the terminal (e.g. `http://127.0.0.1:5050`) into your browser. |
| "Address already in use" | The app automatically tries the next port (5051, 5052...). Use whatever link the terminal prints. |
| Charts or fonts don't show | The charts and fonts load from a CDN, so the computer needs internet. Everything else works offline. |
| Want to reset the data back to the start | Stop the app, delete the `instance` folder, and start it again. |
