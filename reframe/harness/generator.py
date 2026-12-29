"""Deterministic registry-specific datasets; golden cases are maintained separately."""
import random
from .model import NOW, mid, write_message, write_json

FIRST = [
    ("Skill Registry design", "new", ["tracking"], 90),
    ("Portable adapters", "ready", ["portable"], 75),
    ("Duplicate tracking proposal", "ready", ["tracking","duplicate"], 65),
    ("Old adapter design", "dismissed", ["portable","deprecated"], 95),
    ("Version contract", "ready", ["contract"], 85),
    ("Tracking history", "done", ["tracking"], 40),
    ("Adapter blocked", "blocked", ["portable"], 70),
    ("Review skill tests", "ready", ["testing"], 80),
]

def generate(root, count=100, seed=42):
    if count < 8:
        raise ValueError("dataset must include 8 golden records")
    rng = random.Random(seed)
    for n in range(1,count+1):
        title,status,tags,priority = FIRST[n-1] if n <= 8 else (
            f"Registry {rng.choice(['versioning','adapter','discovery','tracking','test','metadata'])} case {n}",
            rng.choice(["new","ready","running","blocked","review","done","dismissed"]),
            [rng.choice(["portable","tracking","testing","duplicate","contract"])], rng.randrange(101))
        m = {"schema_version":1,"id":mid(n),"title":title,"type":"task","goal":"skill-registry","tags":tags,
             "status":status,"attention":"consumed" if status in ("done","dismissed") else "pending",
             "created_at":NOW,"updated_at":NOW,"source":{"type":"human","provider":"synthetic","external_id":f"registry-{n}"},
             "relations":[],"priority":priority,"classification":"synthetic","closure_contract":{"expected_outcome":"Reviewable registry design","acceptance_checks":["design-reviewed","source-traceable"]},
             "fixture_number":n}
        body=f"# Context\nEvaluate {title}.\n"
        if count>=1000:
            body += ("Registry adapter and version contract: preserve canonical definitions, validate interfaces, record review evidence.\n"*11)
        write_message(root/"messages"/(m["id"]+".md"),m,body)
    write_json(root/"fixtures"/"memory.json", [{"id":f"memory-{i:02}","version":1,"status":"expired" if i%5==0 else "active","body":f"Registry constraint {i}"} for i in range(1,21)])
    write_json(root/"fixtures"/"skills.json", [{"id":f"skill-{i:02}","version":1,"body":f"Review registry capability {i}","runtimes":["codex","copilot","devin"]} for i in range(1,11)])
    events=[{"id":f"event-{i:02}","revision":1,"scenario":"normal","source":"registry-mock","expected":"create"} for i in range(40)]
    events += [dict(events[i],scenario="duplicate",expected="ignore") for i in range(5)]
    events += [{"id":"event-00","revision":3,"scenario":"new_revision","source":"registry-mock","expected":"create"},
               {"id":"event-00","revision":2,"scenario":"out_of_order","source":"registry-mock","expected":"diagnose"},
               {"id":"","revision":1,"scenario":"missing_id","source":"registry-mock","expected":"reject"},
               {"id":"event-48","revision":1,"scenario":"permission_denied","source":"registry-mock","expected":"reject"},
               {"id":"event-49","revision":1,"scenario":"timeout","source":"registry-mock","expected":"retry_or_stop"}]
    write_json(root/"fixtures"/"mcp-events.json",events)
    # Independent scenario inputs, not actual immutable packages/results.
    cases=[]
    for i in range(15):
        cases.append({"fixture_id":f"context-{i+1:02}","message_ids":[mid(2),mid(5+(i%2)*3)],"memory_ids":[] if i%3==0 else ["memory-01"],"skill_ids":[] if i%2==0 else ["skill-01"],"mode":"full","target":"isolated-chat","expected":"self-contained"})
    write_json(root/"fixtures"/"context-cases.json",cases)
    result_cases=[]
    for i in range(30):
        condition=["completed","partial","failed","missing_evidence","wrong_source","duplicate"][i%6]
        result_cases.append({"fixture_id":f"result-{i+1:02}","context_fixture_id":cases[i%15]["fixture_id"],"condition":condition,"expected":{"completed":"review_required","partial":"not_acceptable","failed":"not_acceptable","missing_evidence":"not_acceptable","wrong_source":"reject","duplicate":"idempotent"}[condition]})
    write_json(root/"fixtures"/"result-cases.json",result_cases)
    # Negative records are deliberately not indexed.
    write_json(root/"fixtures"/"invalid-cases.json",[{"case":"unknown_schema","patch":{"schema_version":99}},{"case":"missing_closure","remove":"closure_contract"},{"case":"invalid_status","patch":{"status":"invalid"}},{"case":"priority_out_of_range","patch":{"priority":101}}])
    write_json(root/"fixtures"/"feedback.json", [{"id":f"feedback-{i}","resource_id":f"skill-{i%10+1:02}","outcome":["accept","reject","unknown"][i%3]} for i in range(100)])
    write_json(root/"fixtures"/"dataset.json", {"seed":seed,"message_count":count,"domain":"skill-registry","synthetic":True})
