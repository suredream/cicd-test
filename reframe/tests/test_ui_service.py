"""Independent UI contract tests for synthetic adapter."""
import tempfile,unittest
from pathlib import Path
from harness.generator import generate
from harness.model import ROOT,mid,read_json,write_message
from ui.service import UIService

class UIServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);generate(self.root,8);self.ui=UIService(self.root)
    def tearDown(self):self.ui.close();self.tmp.cleanup()
    def gather(self,mode="manual",query="status:ready",include=(2,),exclude=()):
        return self.ui.resolve({"mode":mode,"query":query,"scope":"active","include":[mid(i) for i in include],"exclude":[mid(i) for i in exclude]})
    def test_independent_modes(self):
        for c in read_json(ROOT/"fixtures/golden/ui/selection.json"):
            state=self.gather(c["mode"],c["query"],c["include"],c["exclude"])["snapshot"]
            self.assertEqual(set(state["ids"]),{mid(i) for i in c["expected"]})
        self.assertFalse((self.root/"selection.json").exists())
    def test_query_diagnostics(self):
        with self.assertRaises(ValueError):self.gather(query="status:bogus")
    def test_preview_create_and_closure(self):
        s=self.gather()["snapshot"];p=self.ui.preview({"snapshot":s,"objective":"Review adapters","memories":[],"skills":[]})
        self.assertFalse((self.root/"sessions").exists())
        m=self.ui.create({"token":p["token"]});sid=m["session_id"]
        self.assertEqual(m["status"],"prepared");self.assertEqual(self.ui.session(sid)["prompt"],p["prompt"])
        with self.assertRaises(ValueError):self.ui.create({"token":p["token"]})
        self.ui.session_action(sid,"start",{"mode":"mock"})
        r=self.ui.session_action(sid,"mock-result",{})
        self.ui.session_action(sid,"receive",{"result":r})
        self.ui.session_action(sid,"review",{"decision":"accept","reviewer":"test","confirm":True})
        self.ui.session_action(sid,"close",{"confirm":True})
        self.assertEqual(self.ui.session(sid)["manifest"]["status"],"closed")
        self.assertEqual(self.ui.s.message(mid(2))[0]["status"],"ready")
        self.ui.session_action(sid,"asset",{"asset_ref":"synthetic:ui","reviewer":"test","confirm":True})
        self.ui.session_action(sid,"close-task",{"message_id":mid(2),"reviewer":"test","confirm":True})
        self.assertEqual(self.ui.s.message(mid(2))[0]["status"],"done")
    def test_stale_preview(self):
        p=self.ui.preview({"snapshot":self.gather()["snapshot"],"objective":"Review"})
        m,b,_=self.ui.s.message(mid(2));write_message(self.ui.s.path(mid(2)),m,b+"changed")
        with self.assertRaises(ValueError):self.ui.create({"token":p["token"]})
        self.assertFalse((self.root/"sessions").exists())
    def test_bulk_preview(self):
        s=self.gather()["snapshot"]
        p=self.ui.bulk_preview({"snapshot":s,"action":"drop","reason":"duplicate"})
        self.assertEqual(self.ui.s.message(mid(2))[0]["status"],"ready")
        self.ui.bulk_apply({"token":p["token"]})
        self.assertEqual(self.ui.s.message(mid(2))[0]["status"],"dismissed")
        with self.assertRaises(ValueError):self.ui.bulk_apply({"token":p["token"]})
    def test_reject_non_synthetic(self):
        m,b,_=self.ui.s.message(mid(2));m["classification"]="private";write_message(self.ui.s.path(mid(2)),m,b)
        with self.assertRaises(ValueError):self.gather()
    def test_bad_session_transition(self):
        p=self.ui.preview({"snapshot":self.gather()["snapshot"],"objective":"Review"})
        sid=self.ui.create({"token":p["token"]})["session_id"]
        with self.assertRaises(ValueError):self.ui.session_action(sid,"review",{"decision":"accept","reviewer":"test","confirm":True})
