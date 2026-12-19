"""Fetch public book records and persist validated records in SQLite.

Example: python assignment_examples/api_books.py --query 'machine learning'
"""
import argparse, json, sqlite3, time
from urllib.parse import quote
from urllib.request import Request, urlopen

API = "https://openlibrary.org/search.json"

def fetch_books(query: str, limit: int = 10, timeout: int = 15):
    url = f"{API}?q={quote(query)}&limit={limit}"
    request = Request(url, headers={"User-Agent": "AccuKnoxAssignmentDemo/1.0"})
    last_error = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=timeout) as response:
                if response.status != 200:
                    raise RuntimeError(f"API returned HTTP {response.status}")
                payload = json.loads(response.read().decode("utf-8"))
            rows = []
            for item in payload.get("docs", []):
                title = str(item.get("title") or "").strip()
                if not title:
                    continue
                rows.append({"title": title, "author": (item.get("author_name") or [None])[0],
                             "year": item.get("first_publish_year")})
            return rows
        except Exception as exc:
            last_error = exc
            if attempt < 2: time.sleep(0.5 * (2 ** attempt))
    raise RuntimeError(f"Book API request failed after retries: {last_error}")

def save_books(rows, db_path="books.db"):
    with sqlite3.connect(db_path) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS books(
            id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT,
            year INTEGER, UNIQUE(title, author, year))""")
        before = conn.total_changes
        conn.executemany("INSERT OR IGNORE INTO books(title,author,year) VALUES(?,?,?)",
                         [(r["title"], r["author"], r["year"]) for r in rows])
        return conn.total_changes - before

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--query", default="data science")
    ap.add_argument("--limit", type=int, default=10); ap.add_argument("--db", default="books.db")
    a = ap.parse_args(); records = fetch_books(a.query, max(1, min(a.limit, 100)))
    inserted = save_books(records, a.db)
    print(json.dumps({"fetched": len(records), "inserted": inserted, "database": a.db}, indent=2))
