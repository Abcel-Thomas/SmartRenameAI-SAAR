from __future__ import annotations
import sqlite3
from pathlib import Path

class ModelCacheIndex:
    """SQLite LRU index only; Ollama owns model files and resident weights."""
    def __init__(self, db_path: str | Path = "data/saar.sqlite3", max_entries: int = 8):
        self.db_path, self.max_entries = str(db_path), max(1, max_entries)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS model_cache(
                model TEXT PRIMARY KEY, last_used REAL NOT NULL, hit_count INTEGER NOT NULL DEFAULT 0)""")

    def _db(self):
        return sqlite3.connect(self.db_path)

    def touch(self, model: str) -> list[str]:
        import time
        with self._db() as db:
            row = db.execute("SELECT hit_count FROM model_cache WHERE model=?", (model,)).fetchone()
            hits = (row[0] + 1) if row else 1
            db.execute("INSERT INTO model_cache(model,last_used,hit_count) VALUES(?,?,?) "
                       "ON CONFLICT(model) DO UPDATE SET last_used=excluded.last_used, hit_count=excluded.hit_count",
                       (model, time.time(), hits))
            rows = db.execute("SELECT model FROM model_cache ORDER BY last_used DESC").fetchall()
            evicted = [r[0] for r in rows[self.max_entries:]]
            if evicted:
                db.executemany("DELETE FROM model_cache WHERE model=?", [(m,) for m in evicted])
            return evicted

    def stats(self) -> list[dict]:
        with self._db() as db:
            return [{"model":r[0],"last_used":r[1],"hit_count":r[2]}
                    for r in db.execute("SELECT model,last_used,hit_count FROM model_cache ORDER BY last_used DESC")]
