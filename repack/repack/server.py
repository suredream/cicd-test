"""Dependency-free loopback HTTP server."""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from .core import Store, MarkdownStore, GitAssets, Invalid, compile_instruction, validate_state

STATIC = Path(__file__).parent / "static"
MAX_BODY = 3_000_000


def make_server(workspace, repos=(), port=8765, host="127.0.0.1"):
    store, markdown, git = Store(workspace), MarkdownStore(workspace), GitAssets(repos)
    lock = threading.Lock()

    def load_state():
        state = store.read()
        state["topics"] = markdown.read_topics(state["topics"])
        validate_state(state)
        return state

    def save_state(state):
        for topic in state.get("topics", []):
            for session in topic.get("sessions", []):
                session.setdefault("version", 1)
                session.setdefault("derived_from", None)
        result = store.save(state)
        markdown.write_state(result)
        return result

    class Handler(BaseHTTPRequestHandler):
        def send(self, status, data, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)

        def json(self, data, status=200):
            self.send(status, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def check_origin(self):
            host = self.headers.get("Host", "")
            allowed = {"127.0.0.1:" + str(self.server.server_port), "localhost:" + str(self.server.server_port)}
            if host not in allowed:
                raise Invalid("Invalid Host")
            origin = self.headers.get("Origin")
            if origin and origin != "http://" + host:
                raise Invalid("Cross-origin request denied")

        def dispatch(self, method):
            try:
                self.check_origin()
                url = urlparse(self.path)
                path = url.path
                q = parse_qs(url.query)
                if method == "GET":
                    if path in ("/", "/selection.js", "/app.js", "/styles.css"):
                        name, mime = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/selection.js": ("selection.js", "text/javascript"), "/styles.css": ("styles.css", "text/css")}[path]
                        self.send(200, (STATIC / name).read_bytes(), mime + "; charset=utf-8")
                    elif path in ("/api/workspace", "/api/reload"):
                        with lock:
                            self.json(load_state())
                    elif path == "/api/repos":
                        self.json(git.list_repos())
                    elif path == "/api/refs":
                        self.json(git.refs(q.get("repo", [""])[0]))
                    elif path == "/api/files":
                        self.json(git.files(q.get("repo", [""])[0], q.get("ref", [""])[0]))
                    else:
                        self.json({"error": "Not found"}, 404)
                    return
                if path not in ("/api/save", "/api/compile", "/api/import-update"):
                    self.json({"error": "Not found"}, 404)
                    return
                if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                    raise Invalid("JSON required")
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= MAX_BODY:
                    raise Invalid("Invalid request size")
                body = json.loads(self.rfile.read(length))
                if path == "/api/save":
                    with lock:
                        self.json(save_state(body))
                elif path == "/api/import-update":
                    content = body.get("content")
                    if not isinstance(content, str) or not content.strip():
                        raise Invalid("Update Markdown is required")
                    with lock:
                        state = load_state()
                        state = markdown.import_update(state, content)
                        self.json(save_state(state))
                else:
                    self.json({"instruction": compile_instruction(body["topic"], body["session"], git)})
            except (Invalid, ValueError, KeyError, TypeError) as error:
                self.json({"error": str(error)}, 400)
            except OSError:
                self.json({"error": "Local file operation failed"}, 500)

        def do_GET(self):
            self.dispatch("GET")

        def do_POST(self):
            self.dispatch("POST")

    return ThreadingHTTPServer((host, port), Handler)


def main():
    p = argparse.ArgumentParser(description="Repack local session composer")
    p.add_argument("--workspace", type=Path, default=Path.home() / ".repack")
    p.add_argument("--repo", action="append", default=[], help="Local Git repository (repeatable)")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--host", default="127.0.0.1")
    args = p.parse_args()
    server = make_server(args.workspace, args.repo, args.port, args.host)
    display_host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
    print(f"Repack: http://{display_host}:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
