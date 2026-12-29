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
        self.assertTrue(read_json(ROOT/"contracts/workflow-v1.json")["selection"]["exclusion_wins"])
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
    def test_package_tamper(self):
        self.s.select("id:"+mid(2));p=self.s.compose("review")
        atomic(self.root/"packages"/p["package_id"]/"prompt.md","tamper")
        with self.assertRaises(ValueError):self.s.package(p["package_id"])
    def test_optional_resource(self):
        self.s.select("id:"+mid(2))
        with self.assertRaises(ValueError):self.s.compose("review",memories=["memory-05"])
        p=self.s.compose("review");self.assertEqual(p["memories"],[]);self.assertEqual(p["skills"],[])
        self.assertIn(mid(2),(self.root/"packages"/p["package_id"]/"prompt.md").read_text())

class ClosureTests(HarnessTest):
    def setup_result(self,status="completed"):
        self.s.select("id:"+mid(2));p=self.s.compose("review",skills=["skill-01"])
        r=self.s.mock_result(p["package_id"],status);return r,self.s.receive(r)
    def test_closure(self):
        r,rid=self.setup_result();self.assertEqual(self.s.receive(r),rid)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
        self.assertEqual(self.s.supervisor()["unreviewed"],[rid])
        with self.assertRaises(ValueError):self.s.review(rid,"accept","human")
        self.s.review(rid,"accept","synthetic-reviewer",True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"done")
        a=self.s.asset(rid,"synthetic:deliverable","synthetic-reviewer",True)
        self.assertEqual(a,self.s.asset(rid,"synthetic:deliverable","synthetic-reviewer",True))
        self.s.reuse("skill","skill-01","accept")
        e=self.s.evaluate();self.assertEqual(e["assets"],1);self.assertEqual(e["unreviewed"],0);self.assertEqual(e["accepted_reuse"],1)
        self.assertEqual(e["human_time_savings"],"not_measured")
        self.assertEqual({m["type"] for m in self.s.query("","all")},{"task","result","review","asset"})
    def test_partial(self):
        _,rid=self.setup_result("partial")
        with self.assertRaises(ValueError):self.s.review(rid,"accept","human",True)
        self.s.review(rid,"reject","human",True)
        self.assertEqual(self.s.message(mid(2))[0]["status"],"ready")
        with self.assertRaises(ValueError):self.s.asset(rid,"synthetic:no","human",True)
    def test_conflicting_duplicate(self):
        r,rid=self.setup_result();r["summary"]="different"
        with self.assertRaises(ValueError):self.s.receive(r)
    def test_missing_checks(self):
        self.s.select("id:"+mid(2));p=self.s.compose("review");r=self.s.mock_result(p["package_id"]);r["checks"]={}
        rid=self.s.receive(r)
        with self.assertRaises(ValueError):self.s.review(rid,"accept","human",True)
    def test_supervisor(self):
        self.assertGreater(self.s.supervisor(1)["over_budget"],0)
        self.assertIn(mid(7),self.s.supervisor()["blocked"])
        m,b,h=self.s.message(mid(8));m["source"]=self.s.message(mid(2))[0]["source"];write_message(self.s.path(mid(8)),m,b)
        self.assertEqual(len(self.s.supervisor()["duplicate_sources"]),1)
