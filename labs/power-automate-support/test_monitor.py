import json
import subprocess
import sys
import unittest
from monitor import Monitor

def event(key="a", run="r", status="failed", error="transient"):
    return dict(event_id=key,run_id=run,status=status,error_class=error)

class SupportTests(unittest.TestCase):
    def test_duplicate(self):
        m = Monitor()
        m.ingest(event(),0)
        self.assertEqual(m.ingest(event(),1),"duplicate")
        self.assertEqual(len(m.incidents),1)
        self.assertEqual(len(m.history),1)

    def test_conflicting_event(self):
        m = Monitor()
        m.ingest(event(),0)
        with self.assertRaises(ValueError):
            m.ingest(event(run="other"),0)
        self.assertEqual(len(m.incidents),1)

    def test_backoff_retry_limit(self):
        m = Monitor()
        m.ingest(event(),0)
        self.assertEqual(m.tick(4),[])
        self.assertEqual(m.tick(5)[0]["action"],"retry_requested")
        self.assertEqual(m.tick(10)[0]["action"],"retry_requested")
        self.assertEqual(m.tick(19),[])
        self.assertEqual(m.tick(20)[0]["action"],"escalated_sla")
        self.assertEqual(m.incidents["r"]["attempts"],2)

    def test_escalates_permanent(self):
        m = Monitor()
        m.ingest(event(error="permanent"),0)
        self.assertEqual(m.incidents["r"]["status"],"escalated")
        self.assertEqual(m.tick(5),[])

    def test_permanent_escalates_pending(self):
        m = Monitor()
        m.ingest(event(),0)
        m.ingest(event(key="b",error="permanent"),1)
        self.assertEqual(m.incidents["r"]["status"],"escalated")
        self.assertEqual(m.tick(5),[])

    def test_recovery_clears_retries(self):
        m = Monitor()
        m.ingest(event(),0)
        m.ingest(event(key="b",status="succeeded",error=""),2)
        self.assertEqual(m.tick(20),[])
        self.assertEqual(m.incidents["r"]["status"],"resolved")

    def test_bad_event(self):
        m = Monitor()
        with self.assertRaises(ValueError):
            m.ingest(event(error="unknown"),0)
        self.assertEqual(m.incidents,{})

    def test_cli(self):
        out = subprocess.check_output([sys.executable,"monitor.py","demo"],text=True)
        result = json.loads(out)
        self.assertEqual([x["status"] for x in result["tickets"]],["resolved","escalated"])
        self.assertEqual(len(result["history"]),4)
