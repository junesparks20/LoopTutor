import pandas as pd

from bkt_model import BKTTracker

# ---------- Part 1: hand-made sequences ----------
print("=== Hand-made test: student 'A' on skill 'fractions' ===")
tracker = BKTTracker()
answers = [0, 0, 1, 1, 1, 0, 1, 1]
print(f"{'#':<3} {'answer':<8} {'before':<8} {'after':<8}")
for i, a in enumerate(answers, start=1):
    before, after = tracker.update("A", "fractions", a)
    label = "correct" if a == 1 else "wrong"
    print(f"{i:<3} {label:<8} {before:<8.3f} {after:<8.3f}")

# ---------- Part 2: real data ----------
df = pd.read_csv("data/processed/bkt_sample.csv")

# Find the longest student-skill sequence in the sample
sizes = df.groupby(["ITEST_id", "skill"]).size()
(student, skill) = sizes.idxmax()
print(f"\n=== Real data: student {student}, skill '{skill}' "
      f"({sizes.max()} attempts) ===")

seq = df[(df["ITEST_id"] == student) & (df["skill"] == skill)]
tracker = BKTTracker()
print(f"{'#':<4} {'answer':<8} {'before':<8} {'after':<8}")
for i, a in enumerate(seq["correct"], start=1):
    before, after = tracker.update(student, skill, a)
    label = "correct" if a == 1 else "wrong"
    print(f"{i:<4} {label:<8} {before:<8.3f} {after:<8.3f}")

# ---------- Part 3: run the whole sample ----------
tracker = BKTTracker()
for row in df.itertuples():
    tracker.update(row.ITEST_id, row.skill, row.correct)
print(f"\nTracked {len(tracker.mastery)} student-skill pairs.")
final = pd.Series(tracker.mastery)
print("Final mastery distribution:")
print(final.describe().round(3))