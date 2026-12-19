"""Validate CSV student rows, upsert by normalized email and report score statistics."""
import argparse, csv, sqlite3, json
from pathlib import Path

def import_students(csv_path, db_path="students.db"):
    inserted = updated = invalid = 0
    with sqlite3.connect(db_path) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE, score REAL CHECK(score BETWEEN 0 AND 100))""")
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            required = {"name", "email", "score"}
            if not required.issubset(set(reader.fieldnames or [])):
                raise ValueError(f"CSV must contain columns: {sorted(required)}")
            for row in reader:
                try:
                    name, email = row["name"].strip(), row["email"].strip().lower()
                    score = float(row["score"])
                    if not name or "@" not in email or not 0 <= score <= 100: raise ValueError
                    exists = conn.execute("SELECT 1 FROM students WHERE email=?", (email,)).fetchone()
                    conn.execute("""INSERT INTO students(name,email,score) VALUES(?,?,?)
                        ON CONFLICT(email) DO UPDATE SET name=excluded.name, score=excluded.score""",
                        (name, email, score))
                    updated += int(bool(exists)); inserted += int(not exists)
                except (ValueError, TypeError, KeyError): invalid += 1
        values = [r[0] for r in conn.execute("SELECT score FROM students WHERE score IS NOT NULL")]
        average = sum(values) / len(values) if values else None
    return {"inserted": inserted, "updated": updated, "invalid": invalid,
            "valid_students": len(values), "average_score": average}

if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("csv_path"); p.add_argument("--db",default="students.db")
    a=p.parse_args(); print(json.dumps(import_students(a.csv_path,a.db),indent=2))
