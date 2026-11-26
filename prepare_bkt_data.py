from pathlib import Path

import pandas as pd

# ---------- Settings ----------
DATA_DIR = Path("data/assistment2017")
OUTPUT_PATH = Path("data/processed/bkt_sample.csv")
NUM_STUDENTS = 20
RANDOM_SEED = 42

# Only the columns BKT needs. Using usecols also sidesteps the
# prev5count / Prev5count header difference, since we never load that column.
NEEDED_COLUMNS = ["ITEST_id", "skill", "correct", "startTime"]

# ---------- 1. Load all ten student-log files ----------
frames = []
for i in range(1, 11):
    file_path = DATA_DIR / f"student_log_{i}.csv"
    part = pd.read_csv(file_path, usecols=NEEDED_COLUMNS, low_memory=False)
    frames.append(part)
    print(f"Loaded {file_path.name}: {len(part):,} rows")

df = pd.concat(frames, ignore_index=True)
print(f"\nTotal rows loaded: {len(df):,}")

# ---------- 2. Clean ----------
df = df.dropna(subset=NEEDED_COLUMNS)
df["correct"] = pd.to_numeric(df["correct"], errors="coerce")
df = df[df["correct"].isin([0, 1])].copy()
df["correct"] = df["correct"].astype(int)
print(f"Rows after cleaning: {len(df):,}")

# ---------- 3. Build a sortable time column ----------
# startTime may be a numeric timestamp or a date string, so we handle both.
time_numeric = pd.to_numeric(df["startTime"], errors="coerce")
if time_numeric.notna().mean() > 0.9:
    df["time_key"] = time_numeric
else:
    df["time_key"] = pd.to_datetime(df["startTime"], errors="coerce")
df = df.dropna(subset=["time_key"])

# ---------- 4. Randomly choose 20 students (reproducible) ----------
all_students = pd.Series(sorted(df["ITEST_id"].unique()))
chosen = all_students.sample(n=NUM_STUDENTS, random_state=RANDOM_SEED)
sample = df[df["ITEST_id"].isin(chosen)].copy()

# ---------- 5. Sort chronologically within each student ----------
sample = sample.sort_values(
    ["ITEST_id", "time_key"], kind="stable"
).reset_index(drop=True)

# ---------- 6. Verify chronological order ----------
ordered = all(
    g["time_key"].is_monotonic_increasing for _, g in sample.groupby("ITEST_id")
)

# ---------- 7. Save ----------
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
sample[["ITEST_id", "skill", "correct", "startTime"]].to_csv(
    OUTPUT_PATH, index=False
)

# ---------- 8. Report ----------
print("\n===== BKT SAMPLE SUMMARY =====")
print(f"Interactions : {len(sample):,}")
print(f"Students     : {sample['ITEST_id'].nunique()}")
print(f"Skills       : {sample['skill'].nunique()}")
print(f"Incorrect (0): {(sample['correct'] == 0).sum():,}")
print(f"Correct   (1): {(sample['correct'] == 1).sum():,}")
print(f"Chronological order verified for every student: {ordered}")

print("\nInteractions per student:")
print(sample.groupby("ITEST_id").size().describe().round(1))

seq_len = sample.groupby(["ITEST_id", "skill"]).size()
print(f"\nStudent-skill sequences        : {len(seq_len)}")
print(f"Sequences with >= 5 attempts   : {(seq_len >= 5).sum()}")
print(f"Sequences with >= 10 attempts  : {(seq_len >= 10).sum()}")
print(f"\nSaved to: {OUTPUT_PATH}")