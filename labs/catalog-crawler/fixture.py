"""Local authorized fixture: fictional products, no external sources."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

PAGES = {
    "1": """<!doctype html><html lang="en"><title>Demo catalog</title>
    <article class="product" data-sku=" abc-1 " data-name="  Recycled   Notebook " data-price="4.50" data-stock="24"><h2>Notebook</h2></article>
    <article class="product" data-sku="ABC-2" data-name="Water Bottle &amp; Sleeve" data-price="12.95" data-stock="0"><h2>Bottle</h2></article>
    <article class="product" data-sku="BAD" data-name="Broken" data-price="unknown" data-stock="1"></article>
    <a rel="next" href="/catalog?page=2">Next</a></html>""",
    "2": """<!doctype html><html lang="en"><title>Demo catalog, page 2</title>
    <article class="product" data-sku="ABC-1" data-name="Recycled Notebook" data-price="4.25" data-stock="20"></article>
    <article class="product" data-sku="ABC-3" data-name="Pencil Set" data-price="3" data-stock="50"></article>
    </html>""",
}


class Handler(BaseHTTPRequestHandler):
    pages = PAGES
    failures = None
    calls = None

    def do_GET(self):
        parts = urlsplit(self.path)
        page = parse_qs(parts.query).get("page", [""])[0]
        if self.calls is not None:
            self.calls.append(self.path)
        if self.failures and self.failures.get(page, 0):
            self.failures[page] -= 1
            self.send_error(503)
            return
        if parts.path != "/catalog" or page not in self.pages:
            self.send_error(404)
            return
        content = self.pages[page].encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, *_args):
        pass


if __name__ == "__main__":
    print("Authorized synthetic catalog: http://127.0.0.1:8769/catalog?page=1", flush=True)
    with ThreadingHTTPServer(("127.0.0.1", 8769), Handler) as server:
        server.serve_forever()
