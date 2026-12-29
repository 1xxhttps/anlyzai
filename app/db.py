import sqlite3
from pathlib import Path
DB = Path("data/titan.sqlite3")
def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c=sqlite3.connect(DB)
    c.row_factory=sqlite3.Row
    return c
def init():
    with conn() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS sources(chat_id TEXT PRIMARY KEY, title TEXT, enabled INTEGER DEFAULT 1, added_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS source_messages(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT, message_id INTEGER, body TEXT, parsed TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS signals(id INTEGER PRIMARY KEY AUTOINCREMENT, fixture_id INTEGER, market TEXT, selection TEXT, confidence REAL, rationale TEXT, status TEXT DEFAULT 'PENDING', result TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, settled_at TEXT);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, detail TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        ''')
def add_source(chat_id, title):
    with conn() as c: c.execute("INSERT OR REPLACE INTO sources(chat_id,title,enabled) VALUES(?,?,1)",(str(chat_id),title))
def remove_source(chat_id):
    with conn() as c: c.execute("DELETE FROM sources WHERE chat_id=?",(str(chat_id),))
def sources():
    with conn() as c: return c.execute("SELECT * FROM sources ORDER BY title").fetchall()
def save_source_message(chat_id, message_id, body, parsed):
    with conn() as c: c.execute("INSERT INTO source_messages(chat_id,message_id,body,parsed) VALUES(?,?,?,?)",(str(chat_id),message_id,body,parsed))
def add_signal(fixture_id, market, selection, confidence, rationale):
    with conn() as c: c.execute("INSERT INTO signals(fixture_id,market,selection,confidence,rationale) VALUES(?,?,?,?,?)",(fixture_id,market,selection,confidence,rationale))
def recent_signals(limit=10):
    with conn() as c: return c.execute("SELECT * FROM signals ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
def stats():
    with conn() as c:
        return c.execute("SELECT COUNT(*) total, SUM(CASE WHEN status='WON' THEN 1 ELSE 0 END) won, SUM(CASE WHEN status='LOST' THEN 1 ELSE 0 END) lost FROM signals").fetchone()
def log(kind, detail):
    with conn() as c: c.execute("INSERT INTO events(kind,detail) VALUES(?,?)",(kind,detail))
