from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/assistment2017")
OUTPUT_PATH = Path("data/processed/bkt_first_attempt_100.csv")
NUM_STUDENTS = 100
RANDOM_SEED = 42
COLS = ["ITEST_id", "skill", "correct", "startTime",
        "problemId", "hintCount", "attemptCount"]

# ---------- 1. Load all ten files ----------
frames = []
for i in range(1, 11):
    frames.append(pd.read_csv(DATA_DIR / f"student_log_{i}.csv",
                              usecols=COLS, low_memory=False))
df = pd.concat(frames, ignore_index=True)
df = df.dropna(subset=COLS)
df["correct"] = pd.to_numeric(df["correct"], errors="coerce")
df = df[df["correct"].isin([0, 1])].copy()
df["correct"] = df["correct"].astype(int)

# ---------- 2. Sortable time column ----------
t = pd.to_numeric(df["startTime"], errors="coerce")
if t.notna().mean() > 0.9:
    df["time_key"] = t
else:
    df["time_key"] = pd.to_datetime(df["startTime"], errors="coerce")
df = df.dropna(subset=["time_key"])

# ---------- 3. Randomly choose students (reproducible) ----------
all_students = pd.Series(sorted(df["ITEST_id"].unique()))
chosen = all_students.sample(n=NUM_STUDENTS, random_state=RANDOM_SEED)
df = df[df["ITEST_id"].isin(chosen)].copy()
print(f"Selected {NUM_STUDENTS} students, {len(df):,} attempt rows")

# ---------- 4. First attempt per (student, problem, skill) ----------
df = df.sort_values(["ITEST_id", "time_key", "attemptCount"], kind="stable")
first = df.groupby(["ITEST_id", "problemId", "skill"], sort=False).head(1).copy()
first["correct"] = ((first["correct"] == 1)
                    & (first["hintCount"] == 0)).astype(int)
first = first.sort_values(["ITEST_id", "time_key"], kind="stable")
first = first.reset_index(drop=True)

ordered = all(g["time_key"].is_monotonic_increasing
              for _, g in first.groupby("ITEST_id"))

# ---------- 5. Save and report ----------
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
first[["ITEST_id", "skill", "correct", "startTime", "problemId"]].to_csv(
    OUTPUT_PATH, index=False)

seq_len = first.groupby(["ITEST_id", "skill"]).size()
print("\n===== FIRST-ATTEMPT DATASET (100 students) =====")
print(f"Observations : {len(first):,}")
print(f"Students     : {first['ITEST_id'].nunique()}")
print(f"Skills       : {first['skill'].nunique()}")
print(f"Correct rate : {first['correct'].mean():.3f}")
print(f"Chronological order verified: {ordered}")
print(f"Student-skill sequences       : {len(seq_len)}")
print(f"Sequences with >= 5 observations : {(seq_len >= 5).sum()}")
print(f"Sequences with >= 10 observations: {(seq_len >= 10).sum()}")
print(f"\nSaved to: {OUTPUT_PATH}")