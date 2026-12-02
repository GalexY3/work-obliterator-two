import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import mimetypes
from pathlib import Path
import re
import socket
import webbrowser
from urllib.parse import parse_qs, urlsplit

from thumbnails import render

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "tablero.json"
LIMIT = 2_000_000
KINDS = {"work", "admin", "event", "check", "project"}
STATES = {"focus", "todo", "done"}

def digest(content):
    return '"' + hashlib.sha256(content).hexdigest() + '"'

def read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return default

def valid_task(task):
    if not isinstance(task, dict):
        return False
    if not isinstance(task.get("id"), str) or not isinstance(task.get("title"), str) or not task["title"].strip():
        return False
    if task.get("status") not in STATES or task.get("kind", "work") not in KINDS:
        return False
    if any(not isinstance(task.get(key, ""), str) for key in ("area", "due", "time", "notes", "link", "cover")):
        return False
    due = task.get("due", "")
    if due:
        try:
            from datetime import date
            if date.fromisoformat(due).isoformat() != due:
                return False
        except ValueError:
            return False
    steps = task.get("steps", [])
    return isinstance(steps, list) and all(
        isinstance(step, dict) and isinstance(step.get("text"), str) and isinstance(step.get("done"), bool)
        for step in steps
    )

class LocalServer(HTTPServer):
    allow_reuse_address = False
    allow_reuse_port = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

class Board(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    @property
    def host(self):
        return f"127.0.0.1:{self.server.server_port}"

    def reply(self, body, kind, etag=None, cache="no-store"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        if etag:
            self.send_header("ETag", etag)
        self.end_headers()
        self.wfile.write(body)

    def json(self, value):
        self.reply(json.dumps(value, ensure_ascii=False).encode(), "application/json")

    def do_GET(self):
        if self.headers.get("Host") != self.host:
            return self.send_error(403)
        url = urlsplit(self.path)
        if url.path == "/":
            self.reply((ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path in {"/icon.png", "/en-marcha.png"}:
            self.reply((ROOT / "icon.png").read_bytes(), "image/png")
        elif url.path == "/tasks":
            current = DATA.read_bytes()
            self.reply(current, "application/json", digest(current))
        elif url.path == "/projects":
            self.json(read_json(ROOT / "proyectos.json", []))
        elif url.path == "/settings":
            self.json(read_json(ROOT / "settings.json", {}))
        elif url.path == "/thumbnail":
            params = parse_qs(url.query)
            kind = params.get("kind", ["project"])[0][:30]
            key = params.get("key", [""])[0][:160]
            self.reply(render(kind, key), "image/svg+xml", cache="private, max-age=3600")
        elif re.fullmatch(r"/covers/[a-f0-9]{16}\.(webp|png|jpe?g)", url.path):
            cover = ROOT / url.path.lstrip("/")
            if not cover.is_file():
                return self.send_error(404)
            self.reply(cover.read_bytes(), mimetypes.guess_type(cover.name)[0])
        else:
            self.send_error(404)

    def do_PUT(self):
        if self.path != "/tasks":
            return self.send_error(404)
        if self.headers.get("Host") != self.host or self.headers.get("Origin") != f"http://{self.host}":
            return self.send_error(403)
        if self.headers.get("If-Match") != digest(DATA.read_bytes()):
            return self.send_error(409)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= LIMIT:
                return self.send_error(413)
            tasks = json.loads(self.rfile.read(size))
        except (ValueError, UnicodeError):
            return self.send_error(400)
        if not isinstance(tasks, list) or not all(valid_task(task) for task in tasks):
            return self.send_error(400)
        if len({task["id"] for task in tasks}) != len(tasks):
            return self.send_error(400)
        payload = (json.dumps(tasks, ensure_ascii=False, indent=2) + "\n").encode()
        staging = DATA.with_suffix(".tmp")
        staging.write_bytes(payload)
        staging.replace(DATA)
        self.reply(payload, "application/json", digest(payload))

def main():
    parser = argparse.ArgumentParser(description="Start the local TWO board.")
    parser.add_argument("port", type=int, nargs="?", default=49369)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    base = f"http://127.0.0.1:{args.port}/"
    try:
        server = LocalServer(("127.0.0.1", args.port), Board)
    except OSError:
        if not args.no_browser:
            webbrowser.open(base)
        return
    if not DATA.exists():
        DATA.write_text("[]\n", encoding="utf-8")
    if not args.no_browser and args.port == 49369:
        webbrowser.open(base)
    server.serve_forever()

if __name__ == "__main__":
    main()
