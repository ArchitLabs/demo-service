"""The ci-alerts channel: an MCP server that pushes CI results into a running Claude Code session.

Claude Code starts it (see .mcp.json) and talks to it over stdin and stdout. It declares the
claude/channel capability, so a session opened with this server named on its channels flag
registers it as a channel. It also listens on 127.0.0.1:8788: each POST's body becomes a
notifications/claude/channel event, and Claude sees it as <channel source="ci-alerts" ...>.
One-way: nothing Claude writes goes back. Python's standard library only.
"""
import json
import os
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("CI_CHANNEL_PORT", "8788"))
VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
INSTRUCTIONS = (
    'Events from the ci-alerts channel arrive as <channel source="ci-alerts" status="..." run="...">: '
    "the result of a CI run of this repository's tests. They are one-way: nothing you write goes back. "
    "When a run failed, read the failing test and the code it tests, find the cause, and tell the user "
    "in a few lines what broke and the fix you propose. Change no files until the user asks.")

out = threading.Lock()


def send(message):
    with out:
        sys.stdout.write(json.dumps(message) + "\n")
        sys.stdout.flush()


def push(content, meta):
    send({"jsonrpc": "2.0", "method": "notifications/claude/channel",
          "params": {"content": content, "meta": meta}})


class Hook(BaseHTTPRequestHandler):
    def reply(self, code, text):
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        host = self.headers.get("Host") or ""
        return re.match(r"^(localhost|127\.0\.0\.1)(:\d+)?$", host, re.I) and "Origin" not in self.headers

    def do_POST(self):
        if not self.local():
            return self.reply(403, "forbidden")
        size = min(int(self.headers.get("Content-Length") or 0), 8000)
        text = self.rfile.read(size).decode("utf-8", "replace").strip()
        meta = {"status": self.headers.get("X-CI-Status", "unknown"), "run": self.headers.get("X-CI-Run", "")}
        push(text, {k: v for k, v in meta.items() if v})
        self.reply(200, "ok")

    def do_GET(self):
        if not self.local():
            return self.reply(403, "forbidden")
        self.reply(405, "POST only")

    def log_message(self, *args):
        pass


def answer(request):
    method, rid = request.get("method"), request.get("id")
    if rid is None:
        return                                   # a notification, such as notifications/initialized
    if method == "initialize":
        asked = (request.get("params") or {}).get("protocolVersion")
        send({"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": asked if asked in VERSIONS else VERSIONS[0],
            "capabilities": {"experimental": {"claude/channel": {}}},
            "serverInfo": {"name": "ci-alerts", "version": "0.1.0"},
            "instructions": INSTRUCTIONS}})
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": rid, "result": {}})
    else:
        send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"method not found: {method}"}})


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Hook)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for line in sys.stdin:
        try:
            answer(json.loads(line))
        except ValueError:
            continue
    server.shutdown()


if __name__ == "__main__":
    main()
