import pandas as pd

STUDENT = 1941
SKILL = "probability"
COLS = ["ITEST_id", "skill", "correct", "startTime",
        "problemId", "hintCount", "attemptCount"]

frames = []
for i in range(1, 11):
    part = pd.read_csv(f"data/assistment2017/student_log_{i}.csv",
                       usecols=COLS, low_memory=False)
    frames.append(part[(part["ITEST_id"] == STUDENT) & (part["skill"] == SKILL)])
d = pd.concat(frames, ignore_index=True)

t = pd.to_numeric(d["startTime"], errors="coerce")
d["t"] = t if t.notna().mean() > 0.9 else pd.to_datetime(d["startTime"], errors="coerce")
d = d.sort_values("t", kind="stable").reset_index(drop=True)

print(f"Rows: {len(d)}   Unique problemIds: {d['problemId'].nunique()}")
print("\nRows per problemId:")
print(d.groupby("problemId").size().describe().round(2))

print("\nFirst 30 rows:")
print(d[["problemId", "correct", "hintCount", "attemptCount"]].head(30).to_string())

print("\nCorrect rate by attemptCount (first 8 values):")
print(d.groupby("attemptCount")["correct"].agg(["count", "mean"]).head(8).round(3))

print("\nCorrect rate by hintCount (first 8 values):")
print(d.groupby("hintCount")["correct"].agg(["count", "mean"]).head(8).round(3))