"""Run a no-dependency, loopback-only synthetic UI: python -m ui.server."""
import argparse
import json
import secrets
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs
from harness.model import ROOT
from harness.generator import generate
from .service import UIService

STATIC={"/":("index.html","text/html"),"/app.js":("app.js","text/javascript"),"/style.css":("style.css","text/css")}
def handler(service,token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,fmt,*args):
            # Do not log query, prompt or result content.
            pass
        def reply(self,status,data,content_type="application/json"):
            payload=json.dumps(data,ensure_ascii=False).encode() if content_type=="application/json" else data
            self.send_response(status)
            self.send_header("Content-Type",content_type+"; charset=utf-8")
            self.send_header("Content-Length",str(len(payload)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers();self.wfile.write(payload)
        def origin_allowed(self):
            port=self.server.server_port
            hosts={f"127.0.0.1:{port}",f"localhost:{port}"}
            if self.headers.get("Host") not in hosts:return False
            origin=self.headers.get("Origin")
            return origin is None or origin=="http://"+self.headers.get("Host")
        def dispatch(self,post=False):
            if not self.origin_allowed():
                self.reply(403,{"error":"forbidden host or origin"});return
            if post and self.headers.get("X-Reframe-Token")!=token:
                self.reply(403,{"error":"missing local write token"});return
            try:
                u=urlsplit(self.path);parts=u.path.strip("/").split("/");q=parse_qs(u.query,keep_blank_values=True)
                arg=lambda k,d:q.get(k,[d])[0]
                if not post and u.path in STATIC:
                    name,typ=STATIC[u.path];self.reply(200,(Path(__file__).parent/name).read_bytes(),typ);return
                d={}
                if post:
                    n=int(self.headers.get("Content-Length","0"))
                    if not 0<n<=1_000_000 or not self.headers.get("Content-Type","").startswith("application/json"):raise ValueError("JSON request required, maximum 1 MB")
                    d=json.loads(self.rfile.read(n))
                    if not isinstance(d,dict):raise ValueError("object required")
                if not post and u.path=="/api/bootstrap":out={"token":token,"resources":service.resources()}
                elif not post and u.path=="/api/messages":out=service.messages(arg("query",""),arg("scope","active"),int(arg("page","1")),int(arg("size","35")),arg("sort","priority"))
                elif not post and len(parts)==3 and parts[:2]==["api","messages"]:out=service.detail(parts[2])
                elif post and u.path=="/api/selection":out=service.resolve(d)
                elif post and u.path=="/api/preview":out=service.preview(d)
                elif post and u.path=="/api/create":out=service.create(d)
                elif post and u.path=="/api/bulk-preview":out=service.bulk_preview(d)
                elif post and u.path=="/api/bulk-apply":out=service.bulk_apply(d)
                elif not post and u.path=="/api/sessions":out=service.sessions()
                elif not post and len(parts)==3 and parts[:2]==["api","sessions"]:out=service.session(parts[2])
                elif post and len(parts)==4 and parts[:2]==["api","sessions"]:out=service.session_action(parts[2],parts[3],d)
                else:self.reply(404,{"error":"not found"});return
                self.reply(200,out)
            except (ValueError,KeyError,TypeError,FileNotFoundError,IndexError) as e:
                message=str(e);status=409 if any(word in message for word in ("stale","changed","expired","conflict")) else 400
                self.reply(status,{"error":message})
            except Exception:
                self.reply(500,{"error":"operation failed; inspect workspace before retry"})
        def do_GET(self):self.dispatch()
        def do_POST(self):self.dispatch(True)
    return Handler

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT/"runtime"/"ui-demo")
    p.add_argument("--port",type=int,default=8765);p.add_argument("--count",type=int,default=100)
    a=p.parse_args();root=a.root.resolve()
    if not (root/"fixtures"/"dataset.json").exists():
        if root.exists() and any(root.iterdir()):raise SystemExit("choose an empty synthetic workspace")
        generate(root,a.count)
    service=UIService(root)
    server=HTTPServer(("127.0.0.1",a.port),handler(service,secrets.token_urlsafe(32)))
    print(f"Reframe synthetic UI: http://127.0.0.1:{server.server_port}/",flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();service.close()
if __name__=="__main__":main()
