#!/usr/bin/env bash
# ===========================================================
#  Campus Dining Dashboard - one-command start for Mac/Linux
#  Run:  bash start.sh
#  It sets everything up the first time (about a minute) and
#  then opens the site in your browser.
# ===========================================================
set -e
cd "$(dirname "$0")"

echo
echo " ===== Fisk Campus Dining Dashboard ====="
echo

# ---- find Python 3.9+ ----
PY=""
for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>/dev/null; then
        PY="$candidate"
        break
    fi
done
if [ -z "$PY" ]; then
    echo " [!] Python 3.9 or newer was not found."
    echo "     Mac: install it from https://www.python.org/downloads/ (or: brew install python)"
    echo "     Then run: bash start.sh"
    exit 1
fi

# ---- virtual environment (first time only) ----
if [ ! -x ".venv/bin/python" ]; then
    echo " [1/3] Creating a virtual environment (first time only)..."
    "$PY" -m venv .venv
else
    echo " [1/3] Virtual environment found."
fi

# ---- install packages ----
echo " [2/3] Installing packages (needs internet the first time)..."
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt

# ---- start ----
echo " [3/3] Starting the app. Your browser should open by itself."
echo "       Keep this terminal open while you use the site. Press CTRL+C to stop."
exec .venv/bin/python run.py --open
