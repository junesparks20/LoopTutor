from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/assistment2017")
OLD_SAMPLE = Path("data/processed/bkt_sample.csv")
OUTPUT_PATH = Path("data/processed/bkt_first_attempt.csv")
COLS = ["ITEST_id", "skill", "correct", "startTime",
        "problemId", "hintCount", "attemptCount"]

# Same 20 students as before (read from the existing sample)
students = set(pd.read_csv(OLD_SAMPLE)["ITEST_id"].unique())
print(f"Using the same {len(students)} students as bkt_sample.csv")

# ---------- 1. Load only those students' rows ----------
frames = []
for i in range(1, 11):
    part = pd.read_csv(DATA_DIR / f"student_log_{i}.csv",
                       usecols=COLS, low_memory=False)
    frames.append(part[part["ITEST_id"].isin(students)])
df = pd.concat(frames, ignore_index=True)
df = df.dropna(subset=COLS)
df["correct"] = pd.to_numeric(df["correct"], errors="coerce")
df = df[df["correct"].isin([0, 1])].copy()
df["correct"] = df["correct"].astype(int)
print(f"Attempt-level rows: {len(df):,}")

# ---------- 2. Sortable time column ----------
t = pd.to_numeric(df["startTime"], errors="coerce")
if t.notna().mean() > 0.9:
    df["time_key"] = t
else:
    df["time_key"] = pd.to_datetime(df["startTime"], errors="coerce")
df = df.dropna(subset=["time_key"])

# ---------- 3. Keep the FIRST attempt of each (student, problem, skill) ----------
df = df.sort_values(["ITEST_id", "time_key", "attemptCount"],
                    kind="stable")
first = df.groupby(["ITEST_id", "problemId", "skill"],
                   sort=False).head(1).copy()

# Correct only if right on the first try AND no hint used
first["correct_raw"] = first["correct"]
first["correct"] = ((first["correct_raw"] == 1)
                    & (first["hintCount"] == 0)).astype(int)

first = first.sort_values(["ITEST_id", "time_key"], kind="stable")
first = first.reset_index(drop=True)

ordered = all(g["time_key"].is_monotonic_increasing
              for _, g in first.groupby("ITEST_id"))

# ---------- 4. Save ----------
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
first[["ITEST_id", "skill", "correct", "startTime", "problemId"]].to_csv(
    OUTPUT_PATH, index=False)

# ---------- 5. Report ----------
print("\n===== FIRST-ATTEMPT DATASET =====")
print(f"Observations : {len(first):,}  (was {len(df):,} attempt rows)")
print(f"Students     : {first['ITEST_id'].nunique()}")
print(f"Skills       : {first['skill'].nunique()}")
print(f"Correct (1)  : {(first['correct'] == 1).sum():,}  "
      f"({first['correct'].mean():.3f})")
print(f"Incorrect (0): {(first['correct'] == 0).sum():,}")
print(f"First try right but hint used (counted wrong): "
      f"{((first['correct_raw'] == 1) & (first['hintCount'] > 0)).sum():,}")
print(f"Chronological order verified: {ordered}")

seq_len = first.groupby(["ITEST_id", "skill"]).size()
print(f"\nStudent-skill sequences       : {len(seq_len)}")
print(f"Sequences with >= 5 attempts  : {(seq_len >= 5).sum()}")
print(f"Sequences with >= 10 attempts : {(seq_len >= 10).sum()}")
print(f"\nSaved to: {OUTPUT_PATH}")