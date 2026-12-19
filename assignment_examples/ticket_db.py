"""Relational ticket database example: constraints, indexes, joins and transactions."""
import sqlite3

def connect(path="tickets.db"):
    conn=sqlite3.connect(path); conn.row_factory=sqlite3.Row; conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL,
      title TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','closed')),
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(user_id) REFERENCES users(id));
    CREATE INDEX IF NOT EXISTS idx_tickets_user_status ON tickets(user_id,status);
    """); return conn

def create_ticket(conn,email,title):
    with conn:
        row=conn.execute("SELECT id FROM users WHERE email=?",(email,)).fetchone()
        if row is None:
            cur=conn.execute("INSERT INTO users(email) VALUES(?)",(email,)); user_id=cur.lastrowid
        else: user_id=row["id"]
        cur=conn.execute("INSERT INTO tickets(user_id,title) VALUES(?,?)",(user_id,title))
        return cur.lastrowid

def list_tickets(conn):
    return [dict(r) for r in conn.execute("""SELECT t.id,u.email,t.title,t.status,t.created_at
      FROM tickets t JOIN users u ON u.id=t.user_id ORDER BY t.id""")]

if __name__ == "__main__":
    c=connect(); create_ticket(c,"demo@example.com","Example support request")
    print(list_tickets(c)); c.close()
