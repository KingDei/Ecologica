# Catalog Crawler Lab

AI-assisted portfolio prototype prepared December 26, 2026 for practice in Python web extraction and data engineering. Synthetic data only; this is not previous employment, production work, a live merchant crawl, or a BI dashboard deployed to users.

## Run
Requires Python 3.10+ (standard library only). In this folder:
```sh
python -m unittest -v
python fixture.py
```
In a second terminal:
```sh
python crawler.py 'http://127.0.0.1:8769/catalog?page=1' --db catalog.sqlite3 --csv catalog.csv
```
Stop the fixture with Ctrl-C. The crawler handles two pages, with one malformed product rejected and one repeated normalized SKU. The last valid observation is used. Expected stats: 2 pages, 1 rejected, 1 duplicate; 3 products. Expected CSV:

```csv
sku,name,price_cents,stock
ABC-1,Recycled Notebook,425,20
ABC-2,Water Bottle & Sleeve,1295,0
ABC-3,Pencil Set,300,50
```

The currency is explicitly USD; integer cents avoid floating-point rounding. To analyze in BI, import CSV or query SQLite:

```sql
SELECT sku, name, price_cents / 100.0 AS price_usd, stock
FROM catalog ORDER BY sku;
SELECT sum(price_cents * stock) / 100.0 AS inventory_value_usd FROM catalog;
```

Expected synthetic inventory value: USD 235.00. SQLite updates atomically per complete snapshot; CSV uses temporary-file replacement. SQLite and CSV are not jointly transactional, so regenerate CSV if the filesystem export fails. Re-runs replace the prior snapshot rather than creating duplicates. There is no historical price series.

## Architecture and scope
- `fixture.py`: loopback HTTP server with fictional catalog articles and next links. This is an explicitly authorized fixture.
- `crawler.py`: parses HTML attributes and links with HTMLParser; verifies SKU, name, USD decimal price and stock; bounded scope/pagination, deterministic dedup, exact cents, SQLite/CSV.
- `test_crawler.py`: eleven tests covering actual local HTTP pagination, malformed product handling, currency conversion, deduplication, rate/retry behavior, rejected external links, cycles, page caps, and snapshot persistence.
- [Actions workflow](https://github.com/KingDei/Ecologica/actions/workflows/catalog-crawler.yml?query=branch%3Aportfolio%2Fcatalog-crawler-lab) records validation status.

The only allowed host is literal 127.0.0.1 with the starting origin's port, path /catalog and a positive numeric page parameter. Redirects and proxy use are disabled. Spreadsheet-formula-like product names are rejected at normalization. The app waits before every request, retries only transient failures with bounded exponential delay, and rejects oversized pages and repeated page numbers. Request timeout is 3 s. No live website, proxy rotation, login, anti-bot circumvention, or account is involved. Do not use this fixture crawler as-is against third-party sites. Any real crawler requires explicit authorization, scope, site policy and robots rules, applicable privacy review, retry-after handling and appropriate rate limits.

Limitations: no JS execution, selector discovery, browser automation, multi-currency support, distributed queue, historic snapshots, concurrency control or production hardening. Product observations are illustrative; all calculations are based on fictional data. Use GitHub Actions results, not this README alone, as evidence of tests passing.
