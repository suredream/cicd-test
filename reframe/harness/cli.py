"""Command line for users and agents. Run from reframe/."""
import argparse
import json
import platform
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path
from .model import ROOT, read_json, write_json, mid, digest, read_message
from .generator import generate
from .workflow import Sandbox

def benchmark():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);generate(root,1000);s=Sandbox(root)
        t=time.perf_counter();s.sync(True);cold=(time.perf_counter()-t)*1000
        t=time.perf_counter();s.sync();warm=(time.perf_counter()-t)*1000
        expression="status IN (new,ready) AND tag NOT IN (duplicate)"
        s.index.query(expression);times=[]
        tracemalloc.start()
        for _ in range(30):
            t=time.perf_counter();s.index.query(expression);times.append((time.perf_counter()-t)*1000)
        _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        end_to_end=[]
        for _ in range(30):
            t=time.perf_counter();s.query(expression);end_to_end.append((time.perf_counter()-t)*1000)
        avg_bytes=round(statistics.mean(f.stat().st_size for f in (root/"messages").glob("*.md")))
        s.close()
        p95=sorted(times)[28]
        return {"dataset":1000,"average_message_bytes":avg_bytes,"iterations":30,"sync_plus_query_p95_ms":round(sorted(end_to_end)[28],2),"p50_ms":round(statistics.median(times),2),"p95_ms":round(p95,2),"rebuild_ms":round(cold,2),"incremental_no_change_ms":round(warm,2),"peak_python_bytes":peak,"platform":platform.platform(),"python":platform.python_version(),"target_met":p95<=200,"scope":"warm index only, no UI"}

def scenario():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);generate(root,100);s=Sandbox(root)
        chosen=s.select(f"id:{mid(2)} OR id:{mid(5)}",include=[mid(8)],exclude=[mid(5)])
        session=s.compose("Review portable adapters and skill tests",skills=["skill-01"])
        sid=session["session_id"];s.start(sid,"mock")
        r=s.mock_result(sid)
        assert s.receive(sid,r)==sid and s.receive(sid,r)==sid
        s.review(sid,"accept","synthetic-scenario-reviewer",True)
        s.close_session(sid,confirm=True)
        result_message=s.publish_result(sid)
        asset=s.asset(sid,"synthetic:registry-design-v1","synthetic-scenario-reviewer",True)
        s.reuse("skill","skill-01","accept")
        report=s.evaluate()
        report.update({"selection":chosen["ids"],"session_id":sid,"result_message":result_message,"asset":asset,"session_outcome":s.session(sid)["outcome"],"source_tasks_unchanged":all(s.message(x)[0]["status"]=="ready" for x in chosen["ids"]),"simulation_only":True})
        s.close();return report

def dataset_evaluate():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);generate(root,8);s=Sandbox(root)
        cases=[]
        for case in read_json(ROOT/"fixtures/golden/selection.json")["cases"]:
            expected={mid(i) for i in case["expected"]}
            actual=set(s.select(case["query"],case["scope"],[mid(i) for i in case.get("include",[])],[mid(i) for i in case.get("exclude",[])])["ids"])
            tp=len(actual&expected);fp=len(actual-expected);fn=len(expected-actual)
            cases.append({"query":case["query"],"scope":case["scope"],"tp":tp,"fp":fp,"fn":fn,"exact":actual==expected})
        s.close()
        tp=sum(c["tp"] for c in cases);fp=sum(c["fp"] for c in cases);fn=sum(c["fn"] for c in cases)
        return {"cases":cases,"exact_matches":sum(c["exact"] for c in cases),"case_count":len(cases),"precision":tp/(tp+fp) if tp+fp else None,"recall":tp/(tp+fn) if tp+fn else None,"scope":"hand-authored golden fixture only"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT/"runtime")
    sub=p.add_subparsers(dest="command",required=True)
    def cmd(name):return sub.add_parser(name)
    seed=cmd("seed");seed.add_argument("count",nargs="?",type=int,default=100);seed.add_argument("--seed",type=int,default=42)
    sync=cmd("db-sync");sync.add_argument("--rebuild",action="store_true")
    for name in ("db-init","db-status","dataset-info","dataset-validate","dataset-evaluate","selection-reset","selected","sessions","evaluate","report","benchmark","scenario"):cmd(name)
    for name in ("query","select"):
        a=cmd(name);a.add_argument("query",nargs="?",default="");a.add_argument("--scope",choices=["active","all","history"],default="active")
    for name in ("include","exclude"):cmd(name).add_argument("id")
    a=cmd("bulk");a.add_argument("action",choices=["boost","drop","restore","ready"]);a.add_argument("--delta",type=int,default=10);a.add_argument("--reason",default="");a.add_argument("--apply",action="store_true")
    a=cmd("compose");a.add_argument("objective",nargs="?",default="");a.add_argument("--memory",action="append");a.add_argument("--skill",action="append");a.add_argument("--no-memory",action="store_true");a.add_argument("--no-skill",action="store_true");a.add_argument("--parent-session")
    a=cmd("session");a.add_argument("session_id")
    a=cmd("start");a.add_argument("session_id");a.add_argument("--mode",choices=["manual","mock"],default="manual")
    a=cmd("close");a.add_argument("session_id");a.add_argument("--reason",default="");a.add_argument("--confirm",action="store_true")
    a=cmd("close-task");a.add_argument("session_id");a.add_argument("message_id");a.add_argument("--reviewer",required=True);a.add_argument("--confirm",action="store_true")
    a=cmd("publish-result");a.add_argument("session_id")
    a=cmd("save-recipe");a.add_argument("session_id");a.add_argument("name")
    a=cmd("load-recipe");a.add_argument("name");a.add_argument("--version",type=int)
    a=cmd("mock-result");a.add_argument("session_id");a.add_argument("--status",choices=["completed","partial","failed"],default="completed")
    a=cmd("receive");a.add_argument("session_id");a.add_argument("file",type=Path)
    a=cmd("review");a.add_argument("session_id");a.add_argument("decision",choices=["accept","reject"]);a.add_argument("--reviewer",required=True);a.add_argument("--confirm",action="store_true")
    a=cmd("asset");a.add_argument("session_id");a.add_argument("asset_ref");a.add_argument("--reviewer",required=True);a.add_argument("--confirm",action="store_true")
    a=cmd("reuse");a.add_argument("kind");a.add_argument("ref");a.add_argument("outcome")
    a=cmd("supervisor");a.add_argument("--budget",type=int,default=20)
    a=cmd("gate");a.add_argument("gate",choices=[f"G{i}" for i in range(7)]);a.add_argument("--reviewer");a.add_argument("--approve",action="store_true")
    a=cmd("db-reset");a.add_argument("--confirm",action="store_true")
    args=p.parse_args(argv);root=args.root.resolve();c=args.command
    try:
        if c=="benchmark":out=benchmark()
        elif c=="scenario":out=scenario()
        elif c=="dataset-evaluate":out=dataset_evaluate()
        elif c=="seed":
            if (root/"fixtures"/"dataset.json").exists() or (root/"messages").exists():raise ValueError("sandbox already seeded; choose a fresh root")
            generate(root,args.count,args.seed);out=read_json(root/"fixtures"/"dataset.json")
        elif c=="db-reset":
            if not args.confirm:raise ValueError("confirmation required")
            (root/"reframe.db").unlink(missing_ok=True);out={"database_reset":True,"markdown_preserved":True}
        elif c=="dataset-info":out=read_json(root/"fixtures"/"dataset.json")
        elif c=="dataset-validate":
            for f in (root/"messages").glob("*.md"):read_message(f)
            out={"validated":len(list((root/"messages").glob("*.md")))}
        elif c=="gate":
            # G0–G3 automated evidence: independent suites; G4–G6 explicitly incomplete.
            suites={"G0":"tests.test_harness.ContractTests","G1":"tests.test_harness.GoldenTests","G2":"tests.test_harness.ComponentTests","G3":"tests.test_harness.ClosureTests"}
            if args.gate in suites:
                run=subprocess.run([sys.executable,"-m","unittest",suites[args.gate],"-v"],cwd=ROOT,text=True,capture_output=True)
                evidence=run.stdout+run.stderr
                files=sorted([*ROOT.glob("contracts/*.json"),*ROOT.glob("fixtures/golden/*.json"),*ROOT.glob("tests/*.py"),*ROOT.glob("harness/*.py"),*ROOT.glob("validation/*.md")])
                evidence_digest=digest("".join(str(x.relative_to(ROOT))+":"+digest(x.read_text())+"\n" for x in files))
                out={"gate":args.gate,"automated":"pass" if run.returncode==0 else "fail","human":"pending","scope":"harness only","evidence":evidence,"evidence_digest":evidence_digest}
                prior=root/"gates"/(args.gate+".json")
                if prior.exists():
                    approval=read_json(prior)
                    if approval.get("evidence_digest")==evidence_digest and not run.returncode:
                        out["human"]=approval["human"];out["reviewer"]=approval["reviewer"]
                if args.approve:
                    if not args.reviewer or run.returncode:raise ValueError("named reviewer and successful tests required")
                    if args.gate!="G0":
                        previous=root/"gates"/("G"+str(int(args.gate[1])-1)+".json")
                        if not previous.exists():raise ValueError("previous gate requires human approval first")
                        prev=read_json(previous)
                        if prev.get("human")!="approved" or prev.get("evidence_digest")!=evidence_digest:raise ValueError("previous gate approval stale or incomplete")
                    out["human"]="approved";out["reviewer"]=args.reviewer
                    write_json(root/"gates"/(args.gate+".json"),out)
                if run.returncode:print(json.dumps(out,indent=2));return 1
            else:
                if args.approve:raise ValueError("gate incomplete; real trial required")
                out={"gate":args.gate,"automated":"incomplete","human":"pending","scope":"real-world evidence required"}
        else:
            s=Sandbox(root)
            try:
                if c in ("db-init","db-sync"):out=s.sync(getattr(args,"rebuild",False))
                elif c=="db-status":out={"indexed":len(s.index.rows()),"database":str(root/"reframe.db")}
                elif c=="query":out=s.query(args.query,args.scope)
                elif c=="select":out=s.select(args.query,args.scope)
                elif c=="selected":out=s.selected()
                elif c=="selection-reset":out=s.clear_selection()
                elif c in ("include","exclude"):out=s.override(args.id,c=="include")
                elif c=="bulk":out=s.bulk(args.action,args.delta,args.reason,args.apply)
                elif c=="compose":out=s.compose(args.objective,[] if args.no_memory else args.memory,[] if args.no_skill else args.skill,args.parent_session)
                elif c=="sessions":out=s.sessions()
                elif c=="session":out=s.session(args.session_id)
                elif c=="start":out=s.start(args.session_id,args.mode)
                elif c=="close":out=s.close_session(args.session_id,args.reason,args.confirm)
                elif c=="close-task":out=s.close_task(args.session_id,args.message_id,args.reviewer,args.confirm)
                elif c=="publish-result":out={"message_id":s.publish_result(args.session_id)}
                elif c=="save-recipe":out=s.save_recipe(args.session_id,args.name)
                elif c=="load-recipe":out=s.load_recipe(args.name,args.version)
                elif c=="mock-result":out=s.mock_result(args.session_id,args.status)
                elif c=="receive":out={"session_id":s.receive(args.session_id,read_json(args.file))}
                elif c=="review":out=s.review(args.session_id,args.decision,args.reviewer,args.confirm)
                elif c=="asset":out=s.asset(args.session_id,args.asset_ref,args.reviewer,args.confirm)
                elif c=="reuse":out=s.reuse(args.kind,args.ref,args.outcome)
                elif c=="supervisor":out=s.supervisor(args.budget)
                elif c in ("evaluate","report"):
                    out=s.evaluate()
                    if c=="report":write_json(root/"reports"/"latest.json",out)
            finally:s.close()
        print(json.dumps(out,ensure_ascii=False,indent=2));return 0
    except (ValueError,FileNotFoundError,KeyError,TypeError) as e:
        print(json.dumps({"error":str(e)},ensure_ascii=False),file=sys.stderr);return 2

if __name__=="__main__":sys.exit(main())
