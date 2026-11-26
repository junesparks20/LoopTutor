import csv
import random
from datetime import datetime
from pathlib import Path

DATA_DIR = Path("data/assistment2017")
OUTPUT_PATH = Path("data/processed/bkt_first_attempt_100.csv")
NUM_STUDENTS = 100
SEED = 42
NEEDED = ["ITEST_id", "skill", "correct", "startTime",
          "problemId", "hintCount", "attemptCount"]
FILES = [DATA_DIR / f"student_log_{i}.csv" for i in range(1, 11)]


def parse_time(text):
    """Return a sortable number from startTime (numeric or date string)."""
    try:
        return float(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text.strip()).timestamp()
    except ValueError:
        pass
    for fmt in ("%m/%d/%Y %H:%M", "%m/%d/%y %H:%M",
                "%d-%m-%Y %H:%M:%S", "%m/%d/%Y %H:%M:%S"):
        try:
            return datetime.strptime(text.strip(), fmt).timestamp()
        except ValueError:
            continue
    return None


# ---------- Pass 1: find all student IDs ----------
print("Pass 1: collecting student IDs...")
all_ids = set()
for f in FILES:
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            sid = row.get("ITEST_id")
            if sid:
                all_ids.add(sid.strip())
all_ids = sorted(all_ids, key=lambda s: (len(s), s))
print(f"  found {len(all_ids)} students")

chosen = set(random.Random(SEED).sample(all_ids, NUM_STUDENTS))

# ---------- Pass 2: load chosen students' rows ----------
print("Pass 2: loading rows for the chosen students...")
rows = []
skipped = 0
for f in FILES:
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            sid = (row.get("ITEST_id") or "").strip()
            if sid not in chosen:
                continue
            try:
                correct = int(float(row["correct"]))
                hints = int(float(row["hintCount"]))
                attempt = int(float(row["attemptCount"]))
                skill = row["skill"].strip()
                problem = row["problemId"].strip()
                tkey = parse_time(row["startTime"])
            except (KeyError, ValueError, AttributeError):
                skipped += 1
                continue
            if correct not in (0, 1) or not skill or not problem or tkey is None:
                skipped += 1
                continue
            rows.append((sid, tkey, attempt, skill, problem, correct,
                         hints, row["startTime"]))
print(f"  attempt rows kept: {len(rows):,}   skipped: {skipped:,}")

# ---------- First attempt per (student, problem, skill) ----------
rows.sort(key=lambda r: (r[0], r[1], r[2]))
seen = set()
first = []
for sid, tkey, attempt, skill, problem, correct, hints, raw_t in rows:
    key = (sid, problem, skill)
    if key in seen:
        continue
    seen.add(key)
    final_correct = 1 if (correct == 1 and hints == 0) else 0
    first.append((sid, tkey, skill, final_correct, raw_t, problem))

first.sort(key=lambda r: (r[0], r[1]))

# ---------- Verify chronological order per student ----------
ordered = True
last_t = {}
for sid, tkey, *_ in first:
    if sid in last_t and tkey < last_t[sid]:
        ordered = False
    last_t[sid] = tkey

# ---------- Save ----------
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["ITEST_id", "skill", "correct", "startTime", "problemId"])
    for sid, tkey, skill, correct, raw_t, problem in first:
        w.writerow([sid, skill, correct, raw_t, problem])

# ---------- Report ----------
seq_len = {}
for sid, _, skill, *_ in first:
    seq_len[(sid, skill)] = seq_len.get((sid, skill), 0) + 1
n_correct = sum(r[3] for r in first)
print("\n===== FIRST-ATTEMPT DATASET (100 students, pure Python) =====")
print(f"Observations : {len(first):,}")
print(f"Students     : {len({r[0] for r in first})}")
print(f"Skills       : {len({r[2] for r in first})}")
print(f"Correct rate : {n_correct / len(first):.3f}")
print(f"Chronological order verified: {ordered}")
print(f"Student-skill sequences          : {len(seq_len)}")
print(f"Sequences with >= 5 observations : "
      f"{sum(1 for v in seq_len.values() if v >= 5)}")
print(f"Sequences with >= 10 observations: "
      f"{sum(1 for v in seq_len.values() if v >= 10)}")
print(f"\nSaved to: {OUTPUT_PATH}")