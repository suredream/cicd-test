"""Synthetic-only application adapter. No global UI selection state or AI calls."""
import secrets
import time
from pathlib import Path
from harness.workflow import Sandbox
from harness.model import read_json, canonical, digest

class UIService:
    def __init__(self,root):
        self.root=Path(root)
        if read_json(self.root/"fixtures"/"dataset.json").get("synthetic") is not True:
            raise ValueError("synthetic workspace required")
        self.s=Sandbox(self.root);self.tokens={}
    def close(self):self.s.close()
    def _synthetic(self,m):
        if m.get("classification")!="synthetic":raise ValueError("only synthetic messages allowed in UI")
        return m
    def _message(self,mid):
        m,b,h=self.s.message(mid);self._synthetic(m);return m,b,h
    def messages(self,query="",scope="active",page=1,size=35,sort="priority"):
        rows=[self._synthetic(m) for m in self.s.query(query,scope)]
        if sort=="updated":rows.sort(key=lambda m:m["updated_at"],reverse=True)
        elif sort!="priority":raise ValueError("invalid sort")
        if page<1 or not 1<=size<=100:raise ValueError("invalid page")
        total=len(rows);page=min(page,max(1,(total+size-1)//size))
        return {"rows":rows[(page-1)*size:page*size],"total":total,"page":page,"size":size}
    def detail(self,mid):
        m,b,h=self._message(mid)
        links=[{"session_id":s["session_id"],"objective":s["objective"],"status":s["status"],"outcome":s["outcome"]} for s in self.s.sessions() if mid in {r["id"] for r in s["messages"]}]
        return {"message":m,"body":b,"revision":h,"sessions":links}
    def resolve(self,d):
        mode=d.get("mode","manual");q=d.get("query","");scope=d.get("scope","active")
        if mode not in ("manual","query"):raise ValueError("invalid selection mode")
        inc=set(d.get("include",[]));exc=set(d.get("exclude",[]))
        for mid in inc|exc:self._message(mid)
        rows=[self._synthetic(m) for m in self.s.query(q,scope)]
        match={m["id"] for m in rows}
        ids=sorted(((match if mode=="query" else set())|inc)-exc)
        if len(ids)>1000:raise ValueError("selection too large; narrow query")
        records=[self._message(mid) for mid in ids]
        snap={"mode":mode,"query":q,"scope":scope,"include":sorted(inc-exc),"exclude":sorted(exc),"ids":ids,"revisions":{m["id"]:h for m,_,h in records}}
        return {"snapshot":snap,"selected":[{"id":m["id"],"title":m["title"],"status":m["status"]} for m,_,_ in records],"match_count":len(match)}
    def _check(self,snapshot):
        actual=self.resolve(snapshot)["snapshot"]
        if actual!=snapshot:raise ValueError("stale selection; refresh selection and preview again")
        if not actual["ids"]:raise ValueError("empty selection")
        return actual
    def resources(self):
        return {"memories":read_json(self.root/"fixtures"/"memory.json"),"skills":read_json(self.root/"fixtures"/"skills.json")}
    def _token(self,kind,payload):
        now=time.monotonic()
        self.tokens={k:v for k,v in self.tokens.items() if v["expires"]>now}
        if len(self.tokens)>128:self.tokens.pop(next(iter(self.tokens)))
        token=secrets.token_urlsafe(24);self.tokens[token]={"kind":kind,"payload":payload,"expires":now+600}
        return token
    def _take(self,token,kind):
        entry=self.tokens.pop(token,None)
        if not entry or entry["kind"]!=kind or entry["expires"]<=time.monotonic():raise ValueError("preview expired or already used; preview again")
        return entry["payload"]
    def preview(self,d):
        snap=self._check(d["snapshot"])
        args={"objective":d.get("objective",""),"memories":d.get("memories",[]),"skills":d.get("skills",[]),"selection":snap}
        m,prompt=self.s.build_session(**args)
        if len(prompt.encode())>200000:raise ValueError("context exceeds 200 KB; narrow selection")
        return {"token":self._token("compose",{"args":args,"manifest":m}),"prompt":prompt,"manifest":m,"bytes":len(prompt.encode())}
    def create(self,d):
        p=self._take(d["token"],"compose");self._check(p["args"]["selection"])
        m,prompt=self.s.build_session(**p["args"],session_id=p["manifest"]["session_id"])
        if m["input_sha256"]!=p["manifest"]["input_sha256"]:raise ValueError("input changed; preview again")
        return self.s.persist_session(m,prompt)
    def bulk_preview(self,d):
        snap=self._check(d["snapshot"]);action=d["action"]
        if action not in ("boost","drop","restore","tag"):raise ValueError("unsupported bulk action")
        delta=int(d.get("delta",10))
        if not -100<=delta<=100:raise ValueError("invalid priority delta")
        args={"action":action,"selection":snap,"delta":delta,"reason":str(d.get("reason","")),"tag":d.get("tag")}
        result=self.s.bulk(**args)
        return {"token":self._token("bulk",args),**result}
    def bulk_apply(self,d):
        args=self._take(d["token"],"bulk");self._check(args["selection"])
        return self.s.bulk(**args,apply=True)
    def sessions(self):
        return sorted(self.s.sessions(),key=lambda m:m["created_at"],reverse=True)
    def session(self,sid):
        m=self.s.session(sid);folder=self.s.session_dir(sid)
        return {"manifest":m,"prompt":(folder/"prompt.md").read_text(),"result":self.s.result(sid) if (folder/"result.md").exists() else None}
    def session_action(self,sid,action,d):
        self.s.session(sid)
        if action=="start":return self.s.start(sid,d.get("mode","manual"))
        if action=="mock-result":return self.s.mock_result(sid,d.get("status","completed"))
        if action=="receive":return {"session_id":self.s.receive(sid,d["result"])}
        if action=="review":return self.s.review(sid,d["decision"],d["reviewer"],d.get("confirm") is True)
        if action=="close":return self.s.close_session(sid,d.get("reason",""),d.get("confirm") is True)
        if action=="close-task":return self.s.close_task(sid,d["message_id"],d["reviewer"],d.get("confirm") is True)
        if action=="publish-result":return {"message_id":self.s.publish_result(sid)}
        if action=="asset":return self.s.asset(sid,d["asset_ref"],d["reviewer"],d.get("confirm") is True)
        raise ValueError("unknown session action")
