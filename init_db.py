import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), 'decisions.db')

conn = sqlite3.connect(DB_PATH)
cur  = conn.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    UNIQUE NOT NULL,
    email         TEXT    UNIQUE NOT NULL,
    password_hash TEXT    NOT NULL,
    avatar_color  TEXT    DEFAULT '#00d4ff',
    created_at    TEXT    DEFAULT CURRENT_TIMESTAMP
);""")

cur.execute("""CREATE TABLE IF NOT EXISTS decisions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    item_name  TEXT    NOT NULL,
    category   TEXT    DEFAULT 'Other',
    price      REAL    DEFAULT 0,
    q1  INTEGER DEFAULT 0,
    q2  INTEGER DEFAULT 0,
    q3  INTEGER DEFAULT 0,
    q4  INTEGER DEFAULT 0,
    q5  INTEGER DEFAULT 0,
    q6  INTEGER DEFAULT 0,
    q7  INTEGER DEFAULT 0,
    q8  INTEGER DEFAULT 0,
    score      INTEGER DEFAULT 0,
    result     TEXT,
    notes      TEXT    DEFAULT '',
    regretted  INTEGER DEFAULT 0,
    created_at TEXT    DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);""")

conn.commit()
conn.close()
print("✓ Database initialized at", DB_PATH)
