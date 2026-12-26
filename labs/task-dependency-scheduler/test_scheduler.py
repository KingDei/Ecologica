import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from app import build_server
from scheduler import ValidationError, validated_schedule


def task(id, priority=3, deps=(), title=None):
    return {"id": id, "title": title or id, "priority": priority, "dependencies": list(deps)}


class AlgorithmTests(unittest.TestCase):
    def order(self, raw):
        return [t.id for t in validated_schedule(raw)[1]]

    def test_empty(self):
        self.assertEqual(self.order([]), [])

    def test_dependency_beats_priority(self):
        self.assertEqual(self.order([task("dependent",5,["first"]),task("first",1)]),
                         ["first","dependent"])

    def test_priority_then_id_tiebreak(self):
        graph = [task("b",3), task("a",3), task("z",5)]
        self.assertEqual(self.order(graph), ["z","a","b"])
        self.assertEqual(self.order(list(reversed(graph))), ["z","a","b"])

    def test_diamond(self):
        graph = [task("release",5,["api","ui"]),task("ui",3,["db"]),
                 task("api",4,["db"]),task("db",1)]
        self.assertEqual(self.order(graph), ["db","api","ui","release"])

    def test_cycle(self):
        with self.assertRaisesRegex(ValidationError,"cycle"):
            self.order([task("a",3,["b"]),task("b",3,["a"]),task("c",1,["b"])])

    def test_bad_references(self):
        for graph in ([task("a",3,["x"])],[task("a",3,["a"])],
                      [task("a"),task("a")],[task("a"),task("b",3,["a","a"])]):
            with self.subTest(graph=graph), self.assertRaises(ValidationError):
                self.order(graph)

    def test_bad_priorities(self):
        for value in (True, "5", 0, 6, 1.5):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                self.order([task("a",value)])

    def test_bad_shape_and_title(self):
        for value in ({}, [1], [{"id":"x","title":"  ","priority":3}]):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                self.order(value)


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name)/"test.sqlite3")
        self.start()

    def start(self):
        self.server = build_server(self.db,0)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def tearDown(self):
        self.stop()
        self.temp.cleanup()

    def get(self, path):
        with urlopen(self.url+path,timeout=3) as response:
            return response.status, response.read()

    def post(self, obj):
        req = Request(self.url+"/api/tasks",data=json.dumps(obj).encode(),
                      headers={"Content-Type":"application/json"},method="POST")
        try:
            with urlopen(req,timeout=3) as response:
                return response.status,json.load(response)
        except HTTPError as error:
            return error.code,json.load(error)

    def test_ui_and_health(self):
        code, html = self.get("/")
        self.assertEqual(code,200)
        self.assertIn(b'id="save"',html)
        self.assertIn(b'/api/tasks',html)
        self.assertEqual(json.loads(self.get("/health")[1]),{"status":"ok"})

    def test_round_trip(self):
        status, data = self.post([task("a"),task("b",5,["a"])])
        self.assertEqual(status,200)
        self.assertEqual([x["id"] for x in data["schedule"]],["a","b"])
        self.assertEqual(json.loads(self.get("/api/schedule")[1]),data["schedule"])

    def test_failed_validation_preserves_previous_graph(self):
        self.post([task("x")])
        status, data = self.post([task("a",3,["b"]),task("b",3,["a"])])
        self.assertEqual(status,400)
        self.assertIn("cycle",data["error"])
        self.assertEqual([x["id"] for x in json.loads(self.get("/api/tasks")[1])],["x"])

    def test_restart_persists(self):
        self.post([task("x")])
        self.stop()
        self.start()
        self.assertEqual([x["id"] for x in json.loads(self.get("/api/schedule")[1])],["x"])

    def test_replace_and_clear(self):
        self.post([task("a"),task("b",3,["a"])])
        self.assertEqual(self.post([]),(200,{"tasks":0,"schedule":[]}))
        self.assertEqual(json.loads(self.get("/api/tasks")[1]),[])

    def test_missing_route(self):
        with self.assertRaises(HTTPError) as e:
            self.get("/missing")
        self.assertEqual(e.exception.code,404)


if __name__ == "__main__":
    unittest.main()
