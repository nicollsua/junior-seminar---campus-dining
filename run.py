"""Start the Fisk Campus Dining dashboard locally.

Usage:
    python run.py            start the app (opens on the first free port starting at 5050)
    python run.py --open     also open it in your web browser
    python run.py --host     let other devices on your wifi (like your phone) open it
    python run.py --debug    auto-reload when you change code (for development)
    python run.py --port 8000
"""
import os
import socket
import sys
import threading
import webbrowser

from dining import create_app

app = create_app()


def port_is_free(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False


def pick_port(host, preferred):
    # I don't use 5000 because Macs use it for AirPlay, which blocks Flask's default port
    for port in range(preferred, preferred + 20):
        if port_is_free(host, port):
            return port
    sys.exit(f"Couldn't find a free port between {preferred} and {preferred + 19}. Try: python run.py --port 8123")


if __name__ == "__main__":
    args = sys.argv[1:]
    host = "0.0.0.0" if "--host" in args else "127.0.0.1"
    debug = "--debug" in args
    preferred = int(args[args.index("--port") + 1]) if "--port" in args else 5050
    port = pick_port(host, preferred)
    url = f"http://127.0.0.1:{port}"

    print()
    print("  =============================================")
    print("   Fisk Campus Dining Dashboard is running!")
    print(f"   Open this in your browser:  {url}")
    print("   Staff login: worker / fisk2026  or  manager / fisk2026")
    print("   Press CTRL+C to stop the server.")
    print("  =============================================")
    print()

    # with --debug, Flask starts the script twice (reloader), so only open the browser once
    if "--open" in args and not debug and not os.environ.get("NO_BROWSER"):
        threading.Timer(1.5, webbrowser.open, [url]).start()

    app.run(host=host, port=port, debug=debug)
