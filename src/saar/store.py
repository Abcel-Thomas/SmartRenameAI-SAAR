import sqlite3
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

class RuntimeStore:
    def __init__(self, path: str | Path = "data/saar.sqlite3"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def _init(self):
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS schema_meta(version INTEGER NOT NULL)")
            if db.execute("SELECT COUNT(*) FROM schema_meta").fetchone()[0] == 0:
                db.execute("INSERT INTO schema_meta VALUES (?)", (SCHEMA_VERSION,))
            db.executescript("""
            CREATE TABLE IF NOT EXISTS model_events(id INTEGER PRIMARY KEY, model TEXT NOT NULL,
              event TEXT NOT NULL, duration_ms REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS proposals(id INTEGER PRIMARY KEY, path TEXT NOT NULL,
              content_hash TEXT, proposed_name TEXT NOT NULL, model TEXT, accepted INTEGER,
              duration_ms REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS metrics(id INTEGER PRIMARY KEY, category TEXT NOT NULL,
              model TEXT, accepted INTEGER, duration_ms REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE INDEX IF NOT EXISTS idx_proposals_hash ON proposals(content_hash);
            """)

    def record_model_event(self, model: str, event: str, duration_ms: float | None = None):
        with self.connect() as db:
            db.execute("INSERT INTO model_events(model,event,duration_ms) VALUES(?,?,?)",
                       (model, event, duration_ms))

    def record_proposal(self, path: str, digest: str | None, name: str,
                        model: str | None, duration_ms: float | None = None) -> int:
        with self.connect() as db:
            cur = db.execute("INSERT INTO proposals(path,content_hash,proposed_name,model,duration_ms) VALUES(?,?,?,?,?)",
                             (path, digest, name, model, duration_ms))
            return int(cur.lastrowid)

    def recent_model_events(self, limit: int = 20) -> list[dict[str, Any]]:
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM model_events ORDER BY id DESC LIMIT ?", (max(1, limit),))]
