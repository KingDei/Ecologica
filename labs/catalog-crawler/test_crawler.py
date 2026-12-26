import csv
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from crawler import Crawler, Product, normalize, persist, scope
from fixture import Handler, PAGES


class TestCatalog(unittest.TestCase):
    def setUp(self):
        self.calls, self.delays = [], []
        handler = type("TestHandler", (Handler,), {
            "pages": dict(PAGES), "failures": {}, "calls": self.calls})
        self.handler = handler
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.origin = f"127.0.0.1:{self.server.server_port}"
        self.url = f"http://{self.origin}/catalog?page=1"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def crawler(self, **kw):
        return Crawler(self.url, sleeper=self.delays.append, **kw)

    def test_http_pagination_dedup_and_rejection(self):
        rows, stats = self.crawler().crawl()
        self.assertEqual(stats, {"pages": 2, "rejected": 1, "duplicates": 1})
        self.assertEqual(rows, [Product("ABC-1", "Recycled Notebook", 425, 20),
                                Product("ABC-2", "Water Bottle & Sleeve", 1295, 0),
                                Product("ABC-3", "Pencil Set", 300, 50)])
        self.assertEqual(self.calls, ["/catalog?page=1", "/catalog?page=2"])

    def test_normalization_and_currency(self):
        row = normalize({"data-sku": " a-b ", "data-name": " One  Two ",
                         "data-price": "0.29", "data-stock": "0"})
        self.assertEqual(row, Product("A-B", "One Two", 29, 0))

    def test_invalid_data(self):
        for price, stock in [("-1","1"),("1.234","1"),("NaN","1"),("1","-1"),("1","no")]:
            with self.subTest(price=price, stock=stock), self.assertRaises(ValueError):
                normalize({"data-sku":"A","data-name":"Example","data-price":price,"data-stock":stock})

    def test_formula_like_name_rejected(self):
        with self.assertRaises(ValueError):
            normalize({'data-sku':'A','data-name':'=1+1','data-price':'1','data-stock':'1'})

    def test_retry_after_transient_error(self):
        self.handler.failures["1"] = 1
        rows, _ = self.crawler().crawl()
        self.assertEqual(len(rows), 3)
        self.assertEqual(self.calls, ["/catalog?page=1", "/catalog?page=1", "/catalog?page=2"])
        self.assertEqual(self.delays, [0.1, 0.2, 0.1, 0.1])

    def test_retry_limit(self):
        self.handler.failures["1"] = 7
        with self.assertRaises(HTTPError):
            self.crawler(retries=1).crawl()
        self.assertEqual(len(self.calls), 2)

    def test_scope_rejects_external_and_non_catalog(self):
        for url in ["https://shop.example/catalog?page=1", f"http://{self.origin}/other?page=1",
                    f"http://{self.origin}/catalog?page=0", f"http://{self.origin}/catalog?page=1&other=2"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                scope(url, self.origin)

    def test_scope_rejects_external_pagination(self):
        self.handler.pages["1"] = PAGES["1"].replace("/catalog?page=2", "https://example.com/catalog?page=2")
        with self.assertRaises(ValueError):
            self.crawler().crawl()
        self.assertEqual(len(self.calls), 1)

    def test_cycle_rejected(self):
        self.handler.pages["2"] += '<a rel="next" href="/catalog?page=1">Cycle</a>'
        with self.assertRaises(ValueError):
            self.crawler().crawl()
        self.assertEqual(len(self.calls), 2)

    def test_page_limit(self):
        with self.assertRaises(ValueError):
            self.crawler(max_pages=1).crawl()
        self.assertEqual(len(self.calls), 1)

    def test_sqlite_and_csv_snapshot(self):
        rows, _ = self.crawler().crawl()
        with tempfile.TemporaryDirectory() as tmp:
            db, output = Path(tmp) / "catalog.db", Path(tmp) / "catalog.csv"
            persist(rows, db, output)
            persist(rows, db, output)
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT sku, price_cents, stock FROM catalog ORDER BY sku").fetchall(),
                                 [("ABC-1",425,20),("ABC-2",1295,0),("ABC-3",300,50)])
            with output.open(newline="", encoding="utf-8") as f:
                data = list(csv.DictReader(f))
            self.assertEqual(len(data), 3)
            self.assertEqual(data[1]["name"], "Water Bottle & Sleeve")
            persist(rows[:1], db, output)
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM catalog").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
