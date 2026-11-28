"""Start the Fisk Campus Dining dashboard locally.

Usage:
    python run.py
Then open http://127.0.0.1:5000 in your browser (or your phone if you're on the same wifi
and you run it with --host 0.0.0.0).
"""
import sys

from dining import create_app

app = create_app()

if __name__ == "__main__":
    host = "0.0.0.0" if "--host" in sys.argv else "127.0.0.1"
    app.run(host=host, port=5000, debug=True)
