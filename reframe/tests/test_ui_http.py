"""HTTP integration tests without any browser dependency."""
import json,subprocess,tempfile,sys,unittest
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from harness.model import mid

class UIHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.proc=subprocess.Popen([sys.executable,"-m","ui.server","--root",str(Path(cls.tmp.name)/"workspace"),"--port","0","--count","1000"],stdout=subprocess.PIPE,text=True)
        cls.url=cls.proc.stdout.readline().strip().split()[-1]
        cls.token=cls.call("bootstrap")["token"]
    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate();cls.proc.wait(timeout=10);cls.proc.stdout.close();cls.tmp.cleanup()
    @classmethod
    def call(cls,path,data=None,headers=None):
        h={"Content-Type":"application/json","X-Reframe-Token":getattr(cls,"token","")}
        if headers:h.update(headers)
        req=Request(cls.url+"api/"+path,data=json.dumps(data).encode() if data is not None else None,headers=h)
        with urlopen(req,timeout=10) as r:return json.load(r)
    def test_static_and_security(self):
        with urlopen(self.url) as r:self.assertIn(b"page-check",r.read())
        with self.assertRaises(HTTPError) as error:self.call("selection",{},{"X-Reframe-Token":""})
        self.assertEqual(error.exception.code,403)
        with self.assertRaises(HTTPError) as error:self.call("selection",{},{"Origin":"https://example.org"})
        self.assertEqual(error.exception.code,403)
        with self.assertRaises(HTTPError) as error:urlopen(self.url+"../harness/workflow.py")
        self.assertEqual(error.exception.code,404)
    def test_1000_message_http_session(self):
        self.assertEqual(self.call("messages?scope=all")["total"],1000)
        d={"mode":"manual","query":"status:ready","scope":"active","include":[mid(2),mid(5)],"exclude":[]}
        selected=self.call("selection",d)
        self.assertEqual(set(selected["snapshot"]["ids"]),{mid(2),mid(5)})
        preview=self.call("preview",{"snapshot":selected["snapshot"],"objective":"HTTP integration","skills":[],"memories":[]})
        self.assertEqual(self.call("sessions"),[])
        m=self.call("create",{"token":preview["token"]});sid=m["session_id"];base="sessions/"+sid
        self.assertEqual(m["status"],"prepared")
        self.assertEqual(self.call(base)["prompt"],preview["prompt"])
        self.call(base+"/start",{"mode":"mock"})
        self.call(base+"/receive",{"result":self.call(base+"/mock-result",{})})
        self.call(base+"/review",{"decision":"accept","reviewer":"http test","confirm":True})
        self.call(base+"/close",{"confirm":True})
        self.assertEqual(self.call(base)["manifest"]["status"],"closed")
        self.assertEqual(self.call("messages/"+mid(2))["message"]["status"],"ready")
