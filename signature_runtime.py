"""Shared lock for expensive public signature searches."""
import threading
from contextlib import contextmanager

_LOCK = threading.Lock()

@contextmanager
def signature_resources(con):
    # DuckDB settings may be shared by connections to the same database.
    # Keep the restriction temporary and serialize signature requests.
    with _LOCK:
        old = con.execute("SELECT current_setting('memory_limit'), current_setting('threads')").fetchone()
        try:
            con.execute("SET memory_limit = '650MB'")
            con.execute("SET threads = 1")
            yield
        finally:
            con.execute("SET memory_limit = '" + str(old[0]).replace("'", "''") + "'")
            con.execute("SET threads = " + str(int(old[1])))
