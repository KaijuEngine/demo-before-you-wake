"""Serve the packaged game only, on loopback. Close the terminal to stop."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import webbrowser


def play():
    root = Path(__file__).resolve().parent / "build" / "web"
    if not (root / "game.wasm.gz").is_file():
        raise SystemExit("Export the web target in Kaiju before starting.")
    with ThreadingHTTPServer(("127.0.0.1", 8080),
                             partial(SimpleHTTPRequestHandler, directory=str(root))) as server:
        url = "http://127.0.0.1:8080/"
        print("Before You Wake  /  " + url, flush=True)
        print("Keep this window open. Press Ctrl+C to stop.", flush=True)
        webbrowser.open_new_tab(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    play()
