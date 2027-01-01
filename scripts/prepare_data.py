import hashlib
import json
import sqlite3
import urllib.request
import zipfile
from pathlib import Path

REVISION = "5b256b5a9c17478f06ed6912612e9a14d17065c8"
QUESTIONS_URL = f"https://huggingface.co/datasets/birdsql/bird_mini_dev/resolve/{REVISION}/data/mini_dev_sqlite.jsonl"
QUESTIONS_SHA256 = "926af2a0d1b47e5d0d15a7aa8a34d4721007f4550a881555b6a89496b54a2606"
DATABASES_URL = "https://bird-bench.oss-cn-beijing.aliyuncs.com/minidev.zip"

DATA = Path(__file__).resolve().parent.parent / "data"
QUESTIONS = DATA / "mini_dev_sqlite.jsonl"
ARCHIVE = DATA / "minidev.zip"
DB_PREFIX = "minidev/MINIDEV/dev_databases/"

# downloads data from urls if it does not already exist. Saves them with temporary ".part" extension first, then renames to final path
def download(url, path):
    if path.exists():
        return
    print(f"Downloading {path.name}...")
    partial = path.with_name(path.name + ".part")
    urllib.request.urlretrieve(url, partial)
    partial.rename(path)

# Counts and prints the queries that fail to return any rows or raise an error
def check_queries():
    rows = [json.loads(line) for line in QUESTIONS.read_text().splitlines()]
    failed = 0
    for row in rows:
        db = DATA / DB_PREFIX / row["db_id"] / f"{row['db_id']}.sqlite"
        conn = sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)
        try:
            if not conn.execute(row["SQL"]).fetchall():
                failed += 1
                print(row["question_id"], "no rows")
        except sqlite3.Error as error:
            failed += 1
            print(row["question_id"], error)
        finally:
            conn.close()
    print(f"{len(rows)} queries, {failed} failed")
    return failed

#Download database and questions, run each question's SQL against the corresponding database
def main():
    DATA.mkdir(exist_ok=True)
    download(QUESTIONS_URL, QUESTIONS)
    if hashlib.sha256(QUESTIONS.read_bytes()).hexdigest() != QUESTIONS_SHA256:
        raise SystemExit("Question file checksum mismatch")
    download(DATABASES_URL, ARCHIVE)
    with zipfile.ZipFile(ARCHIVE) as archive:
        archive.extractall(DATA, [n for n in archive.namelist() if n.startswith(DB_PREFIX)])
    raise SystemExit(bool(check_queries()))


if __name__ == "__main__":
    main()