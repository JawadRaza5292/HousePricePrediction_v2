"""Read-only SQLite access for analytics, including Vercel's packaged snapshot."""
from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3


@contextmanager
def analytics_connection(db_path: Path):
    # The committed database is a complete, immutable snapshot on Vercel.
    # WAL-mode SQLite otherwise attempts to create -wal/-shm beside the DB.
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    if os.environ.get("VERCEL"):
        uri += "&immutable=1"
    conn = sqlite3.connect(uri, uri=True)
    try:
        conn.row_factory = sqlite3.Row
        yield conn
    finally:
        conn.close()
