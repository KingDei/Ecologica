import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app import make_server

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.db=Path(self.temp.name)/"test.sqlite"
        self.start()
    def start(self):
        self.server=make_server(self.db,port=0)
        self.base=f"http://127.0.0.1:{self.server.server_port}"
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
    def tearDown(self):
        self.stop()
        self.temp.cleanup()
    def req(self,path,method="GET",data=None):
        body=None if data is None else json.dumps(data).encode()
        try:
            with urlopen(Request(self.base+path,data=body,method=method,
                headers={"Content-Type":"application/json"}),timeout=3) as r:
                return r.status,json.loads(r.read())
        except HTTPError as e:
            return e.code,json.loads(e.read())
    def create(self,region="CO",reference="demo-101",**kw):
        return self.req("/api/cases","POST",{"region":region,"reference":reference,
            "summary":"Test case", **kw})
    def test_ui_entry_point(self):
        with urlopen(self.base+"/",timeout=3) as r:
            self.assertEqual(r.status,200)
            self.assertIn("Regional Case Workflow Lab",r.read().decode())
    def test_health_and_policies(self):
        self.assertEqual(self.req("/health"),(200,{"status":"ok"}))
        self.assertEqual(set(self.req("/api/policies")[1]),{"CO","BR","IN"})
    def test_regional_routing(self):
        for region,queue,lang in [("CO","LATAM","es"),("BR","BRAZIL","pt"),("IN","INDIA","en")]:
            status,c=self.create(region,client_code="SYNTH")
            self.assertEqual(status,201)
            self.assertEqual((c["queue"],c["language"],c["status"]),(queue,lang,"new"))
    def test_regional_required_field(self):
        for region in ("BR","IN"):
            self.assertEqual(self.create(region)[0],400)
        self.assertEqual(self.create("CO")[0],201)
        self.assertEqual(len(self.req("/api/cases")[1]),1)
    def test_reference_collision_regression(self):
        self.assertEqual(self.create("CO"," demo-101 ")[0],201)
        self.assertEqual(self.create("BR","DEMO-101",client_code="B1")[0],201)
        self.assertEqual(self.create("CO","DEMO-101")[0],409)
        self.assertEqual(self.create("BR","demo-101",client_code="B2")[0],409)
        self.assertEqual(len(self.req("/api/cases")[1]),2)
    def test_validation(self):
        for region,ref in [("ZZ","X"),("CO","   "),("CO","x"*61),("CO",123)]:
            self.assertEqual(self.create(region,ref)[0],400)
        self.assertEqual(self.req("/api/cases","POST",
            {"region":"CO","reference":"X","summary":"   "})[0],400)
        self.assertEqual(self.req("/api/cases","POST",[])[0],400)
        self.assertEqual(self.req("/api/cases")[1],[])
    def test_transition_audit_and_reopen(self):
        c=self.create()[1]; path=f"/api/cases/{c['id']}"
        for state,note in [("in_review","Review started"),("resolved","Validated"),("in_review","Follow-up")]:
            code,row=self.req(path,"PATCH",{"status":state,"note":note})
            self.assertEqual((code,row["status"]),(200,state))
        history=self.req(path)[1]["history"]
        self.assertEqual(len(history),4)
        self.assertIn("resolved -> in_review",history[-1]["detail"])
    def test_invalid_transition_has_no_mutation(self):
        c=self.create()[1]; path=f"/api/cases/{c['id']}"
        for state,note,expected in [("resolved","skip",409),("in_review"," ",400),("unknown","bad",400)]:
            self.assertEqual(self.req(path,"PATCH",{"status":state,"note":note})[0],expected)
        row=self.req(path)[1];self.assertEqual(row["status"],"new");self.assertEqual(len(row["history"]),1)
        self.assertEqual(self.req("/api/cases/999","PATCH",{"status":"in_review","note":"x"})[0],404)
    def test_filters(self):
        self.create("CO"); c=self.create("BR",client_code="B")[1]
        self.req(f"/api/cases/{c['id']}","PATCH",{"status":"in_review","note":"Investigate"})
        self.assertEqual([x["region"] for x in self.req("/api/cases?region=BR&status=in_review")[1]],["BR"])
        self.assertEqual(self.req("/api/cases?region=CO&status=in_review")[1],[])
        self.assertEqual(self.req("/api/cases?status=bad")[0],400)
    def test_persistence(self):
        c=self.create()[1];self.stop();self.start()
        self.assertEqual(self.req(f"/api/cases/{c['id']}")[1]["reference"],"DEMO-101")

if __name__=="__main__":
    unittest.main(verbosity=2)
