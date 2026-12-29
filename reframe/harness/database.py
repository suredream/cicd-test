"""SQLite index derived only from Markdown. Full rebuild and incremental sync."""
import sqlite3
from .model import canonical, read_message, digest
from .query import compile_query

class Index:
    def __init__(self, root):
        self.root=root
        root.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(root/"reframe.db")
        self.db.execute("CREATE TABLE IF NOT EXISTS messages (id TEXT PRIMARY KEY, hash TEXT NOT NULL, meta TEXT NOT NULL, body TEXT NOT NULL)")
    def close(self):
        self.db.close()
    def sync(self, rebuild=False):
        previous=dict(self.db.execute("SELECT id,hash FROM messages"))
        present=set(); changed=[]
        for f in sorted((self.root/"messages").glob("*.md")):
            raw=f.read_text(encoding="utf-8"); h=digest(raw)
            present.add(f.stem)
            if rebuild or previous.get(f.stem)!=h:
                m,b,h=read_message(f)
                changed.append((m["id"],h,canonical(m),b))
        removed=set(previous)-present
        with self.db:
            if rebuild: self.db.execute("DELETE FROM messages")
            self.db.executemany("DELETE FROM messages WHERE id=?",[(n,) for n in removed])
            self.db.executemany("INSERT OR REPLACE INTO messages VALUES (?,?,?,?)",changed)
        return {"updated":len(changed),"removed":len(removed),"unchanged":len(present)-len(changed),"total":len(present)}
    def rows(self):
        import json
        return [(json.loads(m),b,h) for m,b,h in self.db.execute("SELECT meta,body,hash FROM messages")]
    def query(self, expression="",scope="active"):
        if scope not in ("active","all","history"):raise ValueError("invalid scope")
        f=compile_query(expression)
        matches=[]
        for m,b,h in self.rows():
            active=m["status"]!="dismissed" and m["attention"]!="consumed"
            if (scope=="active" and not active) or (scope=="history" and active):continue
            if f(m,b):matches.append(m)
        return sorted(matches,key=lambda m:(-m.get("priority",50),m["id"]))
