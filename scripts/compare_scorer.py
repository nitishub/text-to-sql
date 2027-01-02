"""Compare our scorer with BIRD's official evaluator on the same predictions."""

import json
import sys
import urllib.request
from collections import Counter

from scripts.prepare_data import DATA, DB_PREFIX, QUESTIONS
from text_to_sql.scorer import score

COMMIT = "1c49a375e76c471e218564da3f4617513d33e371"
BASE_URL = f"https://raw.githubusercontent.com/bird-bench/mini_dev/{COMMIT}/evaluation"
OFFICIAL = DATA / "official_eval"


def load_official():
    OFFICIAL.mkdir(exist_ok=True)
    for name in ("evaluation_ex.py", "evaluation_utils.py"):
        if not (OFFICIAL / name).exists():
            urllib.request.urlretrieve(f"{BASE_URL}/{name}", OFFICIAL / name)
    sys.path.insert(0, str(OFFICIAL))
    from evaluation_ex import execute_model

    return execute_model


def main():
    execute_model = load_official()
    rows = [json.loads(line) for line in QUESTIONS.read_text().splitlines()]
    outcomes = Counter()
    mismatches = 0
    for i, row in enumerate(rows):
        db = DATA / DB_PREFIX / row["db_id"] / f"{row['db_id']}.sqlite"
        gold = row["SQL"]
        predictions = {
            "gold": gold,
            "other_question": rows[(i + 1) % len(rows)]["SQL"],
            "broken": "SELEC 1",
        }
        for kind, sql in predictions.items():
            outcome = score(db, sql, gold)
            # The official limit covers both queries together, so allow 30 s for each.
            official = execute_model(sql, gold, str(db), i, 60.0, "SQLite")["res"]
            outcomes[kind, outcome] += 1
            if (outcome == "correct") != bool(official):
                mismatches += 1
                print("mismatch:", row["question_id"], kind, outcome, official)
    for (kind, outcome), count in sorted(outcomes.items()):
        print(f"{kind:15} {outcome:15} {count}")
    print(f"{mismatches} mismatches")
    raise SystemExit(bool(mismatches))


if __name__ == "__main__":
    main()
