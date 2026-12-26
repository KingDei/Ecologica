"""Local-only, explicitly authorized catalog fixture crawler. Python standard library."""
import argparse
import csv
import re
import sqlite3
import time
from dataclasses import dataclass
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit, parse_qs
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request

MAX_BYTES = 256_000
FIELDS = ("sku", "name", "price_cents", "stock")


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price_cents: int
    stock: int


def normalize(attrs):
    sku = attrs.get("data-sku", "").strip().upper()
    name = " ".join(attrs.get("data-name", "").split())
    price = attrs.get("data-price", "").strip()
    stock = attrs.get("data-stock", "").strip()
    if not re.fullmatch(r"[A-Z0-9_-]{1,32}", sku) or not 1 <= len(name) <= 120 or name[0] in '=+-@':
        raise ValueError("Invalid SKU or name")
    if not re.fullmatch(r"[0-9]{1,7}(?:\.[0-9]{1,2})?", price):
        raise ValueError("Invalid USD price")
    if not re.fullmatch(r"[0-9]{1,6}", stock):
        raise ValueError("Invalid stock")
    return Product(sku, name, int(Decimal(price) * 100), int(stock))


class CatalogParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.products, self.rejected, self.next_links = [], 0, []

    def handle_starttag(self, tag, attrs):
        data = {k: v or "" for k, v in attrs}
        if tag == "article" and "product" in data.get("class", "").split():
            try:
                self.products.append(normalize(data))
            except ValueError:
                self.rejected += 1
        if tag == "a" and "next" in data.get("rel", "").split():
            self.next_links.append(data.get("href", ""))


class NeverRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def scope(url, origin):
    """Only loopback fixture catalog, exact origin, explicit numeric page."""
    parts = urlsplit(url)
    query = parse_qs(parts.query, keep_blank_values=True)
    if (parts.scheme != "http" or parts.hostname != "127.0.0.1"
            or parts.netloc != origin or parts.username is not None
            or parts.path != "/catalog" or parts.fragment
            or set(query) != {"page"} or len(query["page"]) != 1
            or not re.fullmatch(r"[1-9][0-9]{0,5}", query["page"][0])):
        raise ValueError("URL outside authorized fixture scope: " + url)
    return url


class Crawler:
    def __init__(self, start, max_pages=20, min_delay=0.1, retries=2,
                 sleeper=time.sleep):
        self.origin = urlsplit(start).netloc
        self.start = scope(start, self.origin)
        if not 1 <= max_pages <= 100 or min_delay < 0.05 or not 0 <= retries <= 3:
            raise ValueError("Invalid bounded crawl configuration")
        self.max_pages, self.min_delay, self.retries = max_pages, min_delay, retries
        self.sleep = sleeper
        self.opener = build_opener(ProxyHandler({}), NeverRedirect())

    def fetch(self, url):
        scope(url, self.origin)
        for attempt in range(self.retries + 1):
            self.sleep(self.min_delay)
            try:
                req = Request(url, headers={"User-Agent": "CatalogFixtureLab/1.0"})
                with self.opener.open(req, timeout=3) as response:
                    if response.headers.get_content_type() != "text/html":
                        raise ValueError("Expected HTML")
                    body = response.read(MAX_BYTES + 1)
                    if len(body) > MAX_BYTES:
                        raise ValueError("Page exceeds size limit")
                    return body.decode("utf-8")
            except HTTPError as exc:
                code = exc.code
                exc.close()
                if code not in {429, 500, 502, 503, 504} or attempt == self.retries:
                    raise
            except (URLError, TimeoutError):
                if attempt == self.retries:
                    raise
            self.sleep(self.min_delay * 2 ** (attempt + 1))
        raise RuntimeError("unreachable")

    def crawl(self):
        url = self.start
        products, seen, rejected, duplicates = {}, set(), 0, 0
        while url:
            url = scope(url, self.origin)
            # Canonical page key prevents equivalent escaped query loops.
            page_key = int(parse_qs(urlsplit(url).query)["page"][0])
            if page_key in seen or len(seen) >= self.max_pages:
                raise ValueError("Pagination cycle or page limit")
            seen.add(page_key)
            parser = CatalogParser()
            parser.feed(self.fetch(url))
            parser.close()
            rejected += parser.rejected
            if not parser.products and not parser.rejected:
                raise ValueError("Unexpected empty page")
            for row in parser.products:
                if row.sku in products:
                    duplicates += 1
                # Explicit last valid observation wins; rejected rows never replace.
                products[row.sku] = row
            if len(parser.next_links) > 1:
                raise ValueError("Ambiguous pagination")
            if parser.next_links and not parser.next_links[0]:
                raise ValueError("Empty pagination link")
            url = urljoin(url, parser.next_links[0]) if parser.next_links else None
        if not products:
            raise ValueError("No valid products")
        return [products[k] for k in sorted(products)], {
            "pages": len(seen), "rejected": rejected, "duplicates": duplicates}


def persist(rows, database, csv_path):
    """Replace the complete snapshot atomically in SQLite; write a sorted CSV."""
    tuples = [(r.sku, r.name, r.price_cents, r.stock) for r in rows]
    with sqlite3.connect(database) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS catalog (
            sku TEXT PRIMARY KEY, name TEXT NOT NULL,
            price_cents INTEGER NOT NULL CHECK(price_cents >= 0),
            stock INTEGER NOT NULL CHECK(stock >= 0))""")
        conn.execute("DELETE FROM catalog")
        conn.executemany("INSERT INTO catalog VALUES (?, ?, ?, ?)", tuples)
    destination = Path(csv_path)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows(tuples)
    temporary.replace(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="http://127.0.0.1:<fixture-port>/catalog?page=1")
    parser.add_argument("--db", default="catalog.sqlite3")
    parser.add_argument("--csv", default="catalog.csv")
    args = parser.parse_args()
    rows, stats = Crawler(args.url).crawl()
    persist(rows, args.db, args.csv)
    print(f"{stats}; exported {len(rows)} products")


if __name__ == "__main__":
    main()
