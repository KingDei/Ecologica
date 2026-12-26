"""Black-box HTTP and browser acceptance tests, with isolated state per test."""
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from app import Server
from playwright.sync_api import sync_playwright, expect

class LocalLab(unittest.TestCase):
    def setUp(self):
        self.server = Server(("127.0.0.1", 0))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        self.addCleanup(self.shutdown)

    def shutdown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self, method, path, data=None):
        if data is not None:
            data = json.dumps(data).encode()
        request = Request(self.base + path, data=data, method=method,
                          headers={"Content-Type": "application/json"})
        try:
            result = urlopen(request, timeout=5)
        except HTTPError as err:
            result = err
        with result:
            return result.status, json.load(result)

    def create(self, subject="Caso sintético", priority="alta"):
        return self.request("POST", "/api/tickets", {"subject":subject,"priority":priority})

class API(LocalLab):
    def test_API01_create_and_list(self):
        status, ticket = self.create()
        self.assertEqual(status, 201)
        self.assertEqual(ticket["status"], "abierto")
        self.assertEqual(self.request("GET", "/api/tickets"), (200, [ticket]))

    def test_API02_subject_boundaries(self):
        for subject in ("", "  ", "ab", "x"*81, 123):
            with self.subTest(subject=subject):
                self.assertEqual(self.create(subject)[0], 400)
        for subject in ("abc", "x"*80):
            self.assertEqual(self.create(subject)[0], 201)

    def test_API03_invalid_priority(self):
        self.assertEqual(self.create(priority="urgente")[0], 400)
        self.assertEqual(self.request("GET", "/api/tickets"), (200, []))

    def test_API04_duplicate_normalized(self):
        self.assertEqual(self.create("Consulta de ejemplo")[0], 201)
        self.assertEqual(self.create("  consulta DE ejemplo  ")[0], 409)
        self.assertEqual(len(self.request("GET", "/api/tickets")[1]), 1)

    def test_API05_close_and_reopen_as_new(self):
        _, ticket = self.create()
        path = f"/api/tickets/{ticket['id']}/close"
        self.assertEqual(self.request("PATCH", path)[1]["status"], "cerrado")
        self.assertEqual(self.request("PATCH", path)[0], 409)
        self.assertEqual(self.create()[0], 201)

    def test_API06_missing_ticket(self):
        self.assertEqual(self.request("PATCH", "/api/tickets/99/close")[0], 404)

    def test_DEF01_seeded_defect_evidence(self):
        self.server.simulate_defect = True
        self.assertEqual(self.create()[0], 201)
        # Deliberate broken fixture violates AC-03; evidence is the observed 201.
        self.assertEqual(self.create()[0], 201)
        self.assertEqual(len(self.request("GET", "/api/tickets")[1]), 2)

class UI(LocalLab):
    def setUp(self):
        super().setUp()
        self.pw = sync_playwright().start()
        self.addCleanup(self.pw.stop)
        browser = self.pw.chromium.launch()
        self.addCleanup(browser.close)
        self.page = browser.new_page(viewport={"width":390,"height":844})
        self.page.goto(self.base)
        expect(self.page.get_by_role("heading", name="Mesa de ayuda")).to_be_visible()

    def fill(self, subject):
        self.page.get_by_label("Asunto").fill(subject)
        self.page.get_by_role("button", name="Crear ticket").click()

    def test_UI01_create_and_close(self):
        self.page.get_by_label("Prioridad").select_option("alta")
        self.fill("Problema ficticio")
        expect(self.page.get_by_role("status")).to_have_text("Ticket creado")
        expect(self.page.get_by_role("listitem")).to_contain_text("Problema ficticio · alta · abierto")
        self.page.get_by_role("button", name="Cerrar Problema ficticio").click()
        expect(self.page.get_by_role("listitem")).to_contain_text("cerrado")
        expect(self.page.get_by_role("status")).to_have_text("Ticket cerrado")

    def test_UI02_invalid_input(self):
        self.fill("ab")
        expect(self.page.get_by_role("status")).to_contain_text("entre 3 y 80")
        expect(self.page.get_by_role("listitem")).to_have_count(0)

    def test_UI03_duplicate_message(self):
        self.fill("Caso duplicado")
        expect(self.page.get_by_role("status")).to_have_text("Ticket creado")
        self.fill(" caso DUPLICADO ")
        expect(self.page.get_by_role("status")).to_have_text("Ya existe un ticket abierto")
        expect(self.page.get_by_role("listitem")).to_have_count(1)

    def test_UI04_literal_markup_and_reload(self):
        self.fill("<b>Ejemplo</b>")
        expect(self.page.get_by_role("listitem")).to_contain_text("<b>Ejemplo</b>")
        expect(self.page.locator("#tickets b")).to_have_count(0)
        self.page.reload()
        expect(self.page.get_by_role("listitem")).to_contain_text("<b>Ejemplo</b>")

if __name__ == "__main__":
    unittest.main(verbosity=2)
