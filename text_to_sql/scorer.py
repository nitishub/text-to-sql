import sqlite3
import time
from pathlib import Path

TIMEOUT_SECONDS = 30.0

# runs a sql query against the database with a timeout
def run_sql(db_path, sql, timeout=TIMEOUT_SECONDS):
    conn = sqlite3.connect(f"{Path(db_path).resolve().as_uri()}?mode=ro", uri=True)
    deadline = time.monotonic() + timeout
    # A true return value makes SQLite abort the running query.
    conn.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
    try:
        return conn.execute(sql).fetchall()
    except sqlite3.OperationalError as error:
        if time.monotonic() > deadline:
            raise TimeoutError from error
        raise
    finally:
        conn.close()

# scores the predicted SQL against the gold SQL for a given database
def score(db_path, predicted_sql, gold_sql, timeout=TIMEOUT_SECONDS):
    # A failing gold query is a harness bug, so let it raise.
    gold_rows = run_sql(db_path, gold_sql, timeout)
    try:
        rows = run_sql(db_path, predicted_sql, timeout)
    except TimeoutError:
        return "timeout"
    except (sqlite3.Error, ValueError):
        return "sql_error"
    return "correct" if set(rows) == set(gold_rows) else "silent_failure"
