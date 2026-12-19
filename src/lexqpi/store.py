import json, sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
 document_id TEXT PRIMARY KEY, source_name TEXT NOT NULL, court TEXT,
 decision_date TEXT, metadata_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks (
 chunk_id TEXT PRIMARY KEY, document_id TEXT NOT NULL, ordinal INTEGER NOT NULL,
 section TEXT NOT NULL, text TEXT NOT NULL, court TEXT, decision_date TEXT,
 metadata_json TEXT NOT NULL,
 FOREIGN KEY(document_id) REFERENCES documents(document_id)
);
"""

class SQLiteStore:
    def __init__(self, path="data/lexqpi.sqlite3"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as con:
            con.executescript(SCHEMA)

    def connect(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        return con

    def add_document(self, metadata, chunks):
        with self.connect() as con:
            con.execute("INSERT OR REPLACE INTO documents VALUES (?, ?, ?, ?, ?)",
                (metadata["document_id"], metadata["source_name"], metadata["court"],
                 metadata["date"], json.dumps(metadata)))
            con.executemany("INSERT OR REPLACE INTO chunks VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [(c.chunk_id, c.document_id, c.ordinal, c.section, c.text, c.court, c.date,
                  json.dumps({"citations": c.citations, "statutes": c.statutes, "topics": c.topics}))
                 for c in chunks])

    def all_chunks(self):
        with self.connect() as con:
            rows = con.execute("SELECT * FROM chunks").fetchall()
        out = []
        for row in rows:
            item = dict(row)
            item.update(json.loads(item.pop("metadata_json")))
            out.append(item)
        return out
