import sqlite3

import pytest

from text_to_sql.scorer import score

GOLD = "SELECT name, age FROM people WHERE age > 20"
ENDLESS = "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT count(*) FROM n"


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "test.sqlite"
    conn = sqlite3.connect(path)
    conn.executescript(
        "CREATE TABLE people (name TEXT, age INTEGER);"
        "INSERT INTO people VALUES ('Ana', 30), ('Bo', 25), ('Cy', 18);"
    )
    conn.close()
    return path


@pytest.mark.parametrize(
    "predicted, expected",
    [
        (GOLD, "correct"),
        (f"{GOLD} ORDER BY age", "correct"),
        (f"{GOLD} UNION ALL {GOLD}", "correct"),
        ("SELECT age, name FROM people WHERE age > 20", "silent_failure"),
        ("SELECT name, age FROM people", "silent_failure"),
        ("SELECT nme FROM people", "sql_error"),
        ("DELETE FROM people", "sql_error"),
    ],
)
def test_score(db, predicted, expected):
    assert score(db, predicted, GOLD) == expected


def test_timeout(db):
    assert score(db, ENDLESS, GOLD, timeout=0.1) == "timeout"
