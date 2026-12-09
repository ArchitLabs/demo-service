"""The demo shop: a small web page over the service's pricing, served on this machine only.

    python web.py start     serve it in the background on http://127.0.0.1:8765 (log: web.log)
    python web.py stop      stop it
    python web.py serve     serve it in this terminal (Ctrl+C stops it)

GET / is the quote form (web/index.html, web/app.js). POST /api/quote takes {"sku", "quantity", "coupon"} and answers
with the quote as JSON: {"sku", "quantity", "coupon", "subtotal", "discount", "shipping", "total"}, in dollars.
"""
import json
import os
import socket
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from coupons import apply_coupon
from quotes import quote
from shipping import shipping

HERE = Path(__file__).resolve().parent
PAGES = HERE / "web"
HOST = "127.0.0.1"
PORT = int(os.environ.get("WEB_PORT", "8765"))
PID_FILE = HERE / "web.pid"
LOG_FILE = HERE / "web.log"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8"}


def price(body: dict) -> dict:
    """The quote for one order: the items, the coupon if one is given, then shipping."""
    sku = str(body.get("sku") or "")
    quantity = int(body.get("quantity") or 0)
    code = str(body.get("coupon") or "").strip().upper()
    subtotal = quote(sku, quantity)
    after = apply_coupon(subtotal, code) if code else subtotal
    ship = shipping(after)
    return {"sku": sku, "quantity": quantity, "coupon": code or None, "subtotal": subtotal,
            "discount": round(subtotal - after, 2), "shipping": ship, "total": round(after + ship, 2)}


class Shop(BaseHTTPRequestHandler):
    def send(self, status: int, body: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        name = "index.html" if self.path in ("/", "/index.html") else self.path.lstrip("/")
        page = PAGES / name
        if "/" in name or not page.is_file():
            return self.send(404, b"not found", "text/plain")
        self.send(200, page.read_bytes(), TYPES.get(page.suffix, "text/plain"))

    def do_POST(self):
        if self.path != "/api/quote":
            return self.send(404, b"not found", "text/plain")
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            answer, status = price(body), 200
        except KeyError as e:
            answer, status = {"error": f"unknown product: {e.args[0]}"}, 400
        except ValueError as e:
            answer, status = {"error": str(e)}, 400
        self.send(status, json.dumps(answer).encode(), "application/json")

    def log_message(self, fmt, *args):
        sys.stderr.write(time.strftime("%H:%M:%S ") + fmt % args + "\n")


def serve() -> None:
    ThreadingHTTPServer((HOST, PORT), Shop).serve_forever()


def listening() -> bool:
    try:
        socket.create_connection((HOST, PORT), timeout=0.5).close()
        return True
    except OSError:
        return False


def start() -> int:
    if PID_FILE.exists() or listening():
        print(f"something already listens on port {PORT}: python web.py stop")
        return 1
    with LOG_FILE.open("a") as log:
        p = subprocess.Popen([sys.executable, __file__, "serve"], cwd=HERE, stdout=log, stderr=log,
                             stdin=subprocess.DEVNULL, start_new_session=True)
    PID_FILE.write_text(str(p.pid))
    for _ in range(50):
        if listening():
            print(f"Serving the demo shop at http://{HOST}:{PORT} (python web.py stop to stop it)")
            return 0
        time.sleep(0.1)
    print("the demo shop did not start: see web.log")
    return 1


def stop() -> int:
    if not PID_FILE.exists():
        print("the demo shop is not running")
        return 0
    try:
        os.kill(int(PID_FILE.read_text().strip()), 15)
    except (ProcessLookupError, ValueError):
        pass
    PID_FILE.unlink()
    print("Stopped the demo shop")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "serve":
        serve()
    elif cmd in ("start", "stop"):
        sys.exit(start() if cmd == "start" else stop())
    else:
        print(__doc__.strip().split("\n\n")[1])
        sys.exit(2)
