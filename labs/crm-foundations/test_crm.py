import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from app import server, database

class CRMTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name)/"crm.sqlite3")
        self.start()

    def start(self):
        self.http = server(self.path, 0)
        self.url = f"http://127.0.0.1:{self.http.server_port}"
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join(timeout=3)

    def tearDown(self):
        self.stop()
        self.tmp.cleanup()

    def request(self, path, method="GET", payload=None):
        req = Request(self.url+path, method=method,
                      data=json.dumps(payload).encode() if payload is not None else None,
                      headers={"Content-Type":"application/json"})
        try:
            with urlopen(req, timeout=5) as r:
                return r.status, json.loads(r.read())
        except HTTPError as r:
            return r.code, json.loads(r.read())

    def create(self, email="alex@example.test", company="Demo Co"):
        return self.request("/api/leads", "POST", {"name":"Alex", "company":company, "email":email})

    def convert(self, i=1, cents=120000):
        return self.request(f"/api/leads/{i}/convert", "POST", {"amount_cents":cents})

    def stage(self, stage, i=1):
        return self.request(f"/api/opportunities/{i}", "PATCH", {"stage":stage})

    def snapshot(self):
        return self.request("/api/overview")[1]

    def test_entrypoint_and_health(self):
        with urlopen(self.url+"/", timeout=3) as r:
            self.assertIn("CRM Foundations Lab", r.read().decode())
        self.assertEqual(self.request("/health"), (200, {"status":"ok"}))

    def test_lead_input_and_domain(self):
        self.assertEqual(self.create("invalid")[0], 400)
        self.assertEqual(self.create("alex@real.invalid")[0], 400)
        self.assertEqual(self.request("/api/leads","POST",{"name":"  ","company":"Demo","email":"a@example.test"})[0],400)
        code, lead = self.create("Alex@EXAMPLE.TEST")
        self.assertEqual(code,201)
        self.assertEqual(lead["email"],"alex@example.test")
        self.assertEqual(lead["status"],"New")

    def test_duplicate_email(self):
        self.create()
        self.assertEqual(self.create("ALEX@example.test")[0],409)
        self.assertEqual(len(self.snapshot()["leads"]),1)

    def test_conversion_and_idempotence(self):
        self.create()
        code, op = self.convert()
        self.assertEqual(code,201)
        self.assertEqual(op["stage"],"Qualification")
        self.assertEqual(self.convert(),(200,op))
        self.assertEqual(self.convert(cents=1)[0],409)
        data = self.snapshot()
        self.assertEqual(data["leads"][0]["status"],"Converted")
        self.assertEqual(data["contacts"][0]["account_id"],op["account_id"])
        self.assertEqual(len(data["opportunities"]),1)
        self.assertEqual(len(data["accounts"]),1)

    def test_account_reuse(self):
        self.create()
        self.create("beth@example.test","demo co")
        self.convert()
        self.convert(2)
        data=self.snapshot()
        self.assertEqual(len(data["accounts"]),1)
        self.assertEqual(len(data["contacts"]),2)
        self.assertEqual(len(data["opportunities"]),2)

    def test_invalid_conversion_is_unchanged(self):
        self.create()
        for value in (-1, True, 1.2, "10"):
            self.assertEqual(self.convert(cents=value)[0],400)
        self.assertEqual(self.convert(999)[0],404)
        data=self.snapshot()
        self.assertEqual(data["leads"][0]["status"],"New")
        self.assertEqual(data["accounts"],[])

    def test_atomic_conflict(self):
        self.create()
        with database(self.path) as conn:
            acc=conn.execute("INSERT INTO account(name) VALUES('Other Company')").lastrowid
            conn.execute("INSERT INTO contact(account_id,name,email) VALUES(?,?,?)",(acc,"Other","alex@example.test"))
            conn.commit()
        self.assertEqual(self.convert()[0],409)
        data=self.snapshot()
        self.assertEqual(len(data["accounts"]),1)
        self.assertEqual(data["opportunities"],[])
        self.assertEqual(data["leads"][0]["status"],"New")

    def test_stages(self):
        self.create()
        self.convert()
        self.assertEqual(self.stage("Closed Won")[0],409)
        self.assertEqual(self.stage("unknown")[0],400)
        self.assertEqual(self.stage("Proposal")[0],200)
        self.assertEqual(self.stage("Negotiation")[0],200)
        self.assertEqual(self.stage("Closed Won")[0],200)
        self.assertEqual(self.stage("Proposal")[0],409)
        self.assertEqual(self.stage("Closed Won")[0],200)
        self.assertEqual(self.stage("Proposal",999)[0],404)

    def test_pipeline(self):
        self.create()
        self.create("b@example.test")
        self.create("c@example.test")
        self.convert(cents=12345)
        self.convert(2,25000)
        self.convert(3,999)
        self.stage("Proposal",2)
        self.stage("Closed Lost",3)
        data=self.snapshot()
        self.assertEqual(data["open_pipeline_cents"],37345)
        self.assertEqual(data["pipeline"]["Closed Lost"],{"count":1,"amount_cents":999})
        self.stage("Proposal")
        self.stage("Negotiation")
        self.stage("Closed Won")
        self.assertEqual(self.snapshot()["won_cents"],12345)
        self.assertEqual(self.snapshot()["open_pipeline_cents"],25000)

    def test_restart_and_foreign_keys(self):
        self.create()
        self.convert()
        self.stop()
        self.start()
        self.assertEqual(len(self.snapshot()["opportunities"]),1)
        with database(self.path) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO contact(account_id,name,email) VALUES(999,'x','x@example.test')")
            conn.rollback()

if __name__=="__main__":
    unittest.main()
