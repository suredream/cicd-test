import copy
import tempfile
import unittest
from pathlib import Path
from harness.model import *
from harness.generator import generate
from harness.workflow import Sandbox
from harness.query import compile_query

class HarnessTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        generate(self.root,8);self.s=Sandbox(self.root)
    def tearDown(self):
        self.s.close();self.temp.cleanup()

class ContractTests(HarnessTest):
    def test_contracts(self):
        self.assertEqual(CONTRACT["schema_version"],1)
        w=read_json(ROOT/"contracts/workflow-v1.json")
        self.assertTrue(w["selection"]["exclusion_wins"])
        self.assertEqual(w["schema_version"],2)
        self.assertEqual(w["session"]["states"],["prepared","running","review","reviewed","closed"])
        self.assertTrue(w["review"]["does_not_close_source_tasks"])
        for f in (self.root/"messages").glob("*.md"):read_message(f)
    def test_missing_closure(self):
        m,b,h=self.s.message(mid(1));del m["closure_contract"]
        with self.assertRaises(ValueError):validate(m)
    def test_invalid_status(self):
        m,b,h=self.s.message(mid(1));m["status"]="bogus"
        with self.assertRaises(ValueError):validate(m)
    def test_determinism(self):
        with tempfile.TemporaryDirectory() as t:
            other=Path(t);generate(other,8)
            for f in self.root.rglob("*.md"):
                self.assertEqual(f.read_bytes(),(other/f.relative_to(self.root)).read_bytes())

    def test_dataset_counts(self):
        for name,n in [("memory",20),("skills",10),("mcp-events",50),("context-cases",15),("result-cases",30),("feedback",100)]:
            self.assertEqual(len(read_json(self.root/"fixtures"/(name+".json"))),n)
    def test_invalid_fixtures(self):
        original,_,_=self.s.message(mid(1))
        for case in read_json(self.root/"fixtures"/"invalid-cases.json"):
            m=copy.deepcopy(original)
            m.update(case.get("patch",{}))
            if "remove" in case:m.pop(case["remove"])
            with self.subTest(case=case["case"]),self.assertRaises(ValueError):validate(m)

class GoldenTests(HarnessTest):
    def test_independent_golden(self):
        for case in read_json(ROOT/"fixtures/golden/selection.json")["cases"]:
            with self.subTest(case=case):
                r=self.s.select(case["query"],case["scope"],[mid(i) for i in case.get("include",[])],[mid(i) for i in case.get("exclude",[])])
                self.assertEqual(set(r["ids"]),{mid(i) for i in case["expected"]})
    def test_negative_control(self):
        actual={m["id"] for m in self.s.query("status:ready")}
        with self.assertRaises(AssertionError):self.assertEqual(actual,{mid(1)})
    def test_query_errors(self):
        for q in ("status:bogus","unknown:value","tag IN ()","(tag:x","priority >= 101","tag > x","status:ready OR"):
            with self.subTest(q=q),self.assertRaises(ValueError):compile_query(q)
    def test_overrides_persist(self):
        self.s.select("status:ready",include=[mid(4)],exclude=[mid(2)])
        r=self.s.select("status:new")
        self.assertEqual(set(r["ids"]),{mid(1),mid(4)})
        self.assertNotIn(mid(2),r["ids"])

class ComponentTests(HarnessTest):
    def test_index(self):
        self.assertEqual(self.s.sync()["updated"],8);self.assertEqual(self.s.sync()["updated"],0)
        m,b,h=self.s.message(mid(1));m["new_field"]="preserved";write_message(self.s.path(mid(1)),m,b)
        self.s.path(mid(8)).unlink()
        self.assertEqual(self.s.sync(),{"updated":1,"removed":1,"unchanged":6,"total":7})
        before=self.s.index.rows();self.s.sync(True)
        self.assertEqual(sorted(before,key=lambda x:x[0]["id"]),sorted(self.s.index.rows(),key=lambda x:x[0]["id"]))
    def test_drop_restore_and_unknown(self):
        m,b,h=self.s.message(mid(2));m["unknown"]="preserved";write_message(self.s.path(mid(2)),m,b)
        self.s.select("id:"+mid(2))
        self.assertFalse(self.s.bulk("drop",reason="test")["applied"])
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
        self.s.bulk("drop",reason="test",apply=True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"dismissed")
        self.s.select("id:"+mid(2),"all");self.s.bulk("restore",apply=True)
        self.assertEqual(self.s.message(mid(2))[0]["unknown"],"preserved")
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
    def test_snapshot_stale(self):
        self.s.select("id:"+mid(2));m,b,h=self.s.message(mid(2));write_message(self.s.path(mid(2)),m,b+"changed")
        with self.assertRaises(ValueError):self.s.compose("review")
    def test_session_prompt_tamper(self):
        self.s.select("id:"+mid(2));p=self.s.compose("review")
        atomic(self.root/"sessions"/p["session_id"]/"prompt.md","tamper")
        with self.assertRaises(ValueError):self.s.session(p["session_id"])
    def test_manifest_input_tamper(self):
        self.s.select("id:"+mid(2));m=self.s.compose("review")
        path=self.root/"sessions"/m["session_id"]/"manifest.yaml";m["objective"]="changed";write_json(path,m)
        with self.assertRaises(ValueError):self.s.session(m["session_id"])
    def test_legacy_runtime_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"packages").mkdir()
            with self.assertRaises(ValueError):Sandbox(root)
    def test_optional_resource(self):
        self.s.select("id:"+mid(2))
        with self.assertRaises(ValueError):self.s.compose("review",memories=["memory-05"])
        p=self.s.compose("review");self.assertEqual(p["memories"],[]);self.assertEqual(p["skills"],[])
        self.assertIn(mid(2),(self.root/"sessions"/p["session_id"]/"prompt.md").read_text())

class ClosureTests(HarnessTest):
    def setup_result(self,status="completed"):
        self.s.select("id:"+mid(2));p=self.s.compose("review",skills=["skill-01"])
        sid=p["session_id"];self.s.start(sid,"mock")
        r=self.s.mock_result(sid,status);self.s.receive(sid,r);return r,sid
    def test_golden_sessions(self):
        for case in read_json(ROOT/"fixtures/golden/session.json")["cases"]:
            with self.subTest(case=case["case"]), tempfile.TemporaryDirectory() as temp:
                root=Path(temp);generate(root,8);s=Sandbox(root)
                try:
                    s.select("id:"+mid(2));sid=s.compose("review")["session_id"];s.start(sid,"mock")
                    if case["result_status"]:
                        s.receive(sid,s.mock_result(sid,case["result_status"]))
                        s.review(sid,case["review"],"synthetic-reviewer",True)
                        if case.get("close_task"):s.close_task(sid,mid(2),"synthetic-reviewer",True)
                        s.close_session(sid,confirm=True)
                    else:s.close_session(sid,"no return",True)
                    self.assertEqual(s.session(sid)["status"],case["expected_session"])
                    self.assertEqual(s.session(sid)["outcome"],case["expected_outcome"])
                    self.assertEqual(s.message(mid(2))[0]["status"],case["expected_source_status"])
                finally:s.close()
    def test_closure(self):
        r,sid=self.setup_result();self.assertEqual(self.s.receive(sid,r),sid)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
        self.assertEqual(self.s.supervisor()["unreviewed"],[sid])
        with self.assertRaises(ValueError):self.s.review(sid,"accept","human")
        self.s.review(sid,"accept","synthetic-reviewer",True)
        self.s.close_session(sid,confirm=True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
        result_message=self.s.publish_result(sid)
        self.assertEqual(result_message,self.s.publish_result(sid))
        a=self.s.asset(sid,"synthetic:deliverable","synthetic-reviewer",True)
        self.assertEqual(a,self.s.asset(sid,"synthetic:deliverable","synthetic-reviewer",True))
        self.s.reuse("skill","skill-01","accept")
        e=self.s.evaluate();self.assertEqual(e["assets"],1);self.assertEqual(e["unreviewed"],0);self.assertEqual(e["open_sessions"],0)
        self.assertEqual(e["accepted_reuse"],1);self.assertEqual(e["human_time_savings"],"not_measured")
        self.assertEqual({p.name for p in (self.root/"sessions"/sid).iterdir()},{"manifest.yaml","prompt.md","result.md"})
        for d in ("packages","runs","results","reviews"):self.assertFalse((self.root/d).exists())
    def test_partial(self):
        _,sid=self.setup_result("partial")
        with self.assertRaises(ValueError):self.s.review(sid,"accept","human",True)
        self.s.review(sid,"reject","human",True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
        with self.assertRaises(ValueError):self.s.asset(sid,"synthetic:no","human",True)
    def test_conflicting_duplicate(self):
        r,sid=self.setup_result();r["summary"]="different"
        with self.assertRaises(ValueError):self.s.receive(sid,r)
    def test_missing_checks(self):
        self.s.select("id:"+mid(2));sid=self.s.compose("review")["session_id"];self.s.start(sid,"mock");r=self.s.mock_result(sid);r["checks"]={}
        self.s.receive(sid,r);self.s.review(sid,"accept","human",True)
        with self.assertRaises(ValueError):self.s.close_task(sid,mid(2),"human",True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
    def test_separate_task_close_and_revision(self):
        _,sid=self.setup_result();self.s.review(sid,"accept","human",True)
        with self.assertRaises(ValueError):self.s.close_task(sid,mid(2),"human")
        self.s.close_task(sid,mid(2),"human",True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"done")
        self.assertEqual(self.s.message(mid(2))[0]["closure_session"],sid)
    def test_task_revision_conflict(self):
        _,sid=self.setup_result();self.s.review(sid,"accept","human",True)
        m,b,h=self.s.message(mid(2));write_message(self.s.path(mid(2)),m,b+"changed")
        with self.assertRaises(ValueError):self.s.close_task(sid,mid(2),"human",True)
    def test_result_session_and_source_mismatch(self):
        self.s.select("id:"+mid(2));sid=self.s.compose("review")["session_id"];self.s.start(sid,"mock")
        r=self.s.mock_result(sid);r["source_message_ids"]=[mid(5)]
        with self.assertRaises(ValueError):self.s.receive(sid,r)
        self.assertEqual(self.s.session(sid)["status"],"running")
    def test_same_source_multiple_sessions(self):
        self.s.select("id:"+mid(2));a=self.s.compose("analysis")["session_id"];b=self.s.compose("challenge",parent_session_id=a)["session_id"]
        self.assertNotEqual(a,b);self.assertEqual(self.s.session(b)["parent_session_id"],a)
        self.s.start(a,"mock");self.s.receive(a,self.s.mock_result(a));self.s.review(a,"accept","human",True);self.s.close_session(a,confirm=True)
        self.assertEqual(self.s.session(b)["status"],"prepared")
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
    def test_recipe_reuse_and_adjustment(self):
        _,sid=self.setup_result();self.s.review(sid,"accept","human",True);self.s.close_session(sid,confirm=True)
        recipe=self.s.save_recipe(sid,"registry-review");self.assertEqual(recipe["version"],1)
        self.s.load_recipe("registry-review");self.s.override(mid(5),True)
        next_session=self.s.compose("challenge",skills=[])
        self.assertEqual(next_session["recipe_ref"]["version"],1)
        self.assertEqual(next_session["skills"],[])
        self.assertIn(mid(5),{x["id"] for x in next_session["messages"]})
        self.assertEqual(self.s.session(sid)["status"],"closed")
    def test_invalid_session_lifecycle(self):
        self.s.select("id:"+mid(2));sid=self.s.compose("review")["session_id"]
        with self.assertRaises(ValueError):self.s.receive(sid,self.s.mock_result(sid))
        with self.assertRaises(ValueError):self.s.close_session(sid,confirm=True)
        self.s.start(sid,"mock")
        self.assertEqual(self.s.supervisor()["awaiting_result"],[sid])
        self.s.close_session(sid,"no result",True);self.assertEqual(self.s.session(sid)["outcome"],"not_returned")
    def test_supervisor(self):
        self.assertGreater(self.s.supervisor(1)["over_budget"],0)
        self.assertIn(mid(7),self.s.supervisor()["blocked"])
        m,b,h=self.s.message(mid(8));m["source"]=self.s.message(mid(2))[0]["source"];write_message(self.s.path(mid(8)),m,b)
        self.assertEqual(len(self.s.supervisor()["duplicate_sources"]),1)
