
import csv
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data/assistment2017")
files = sorted(DATA_DIR.glob("student_log_*.csv"))

total_rows = 0
students = set()
skills = set()
correctness = Counter()
missing = Counter()
reference_headers = None

for path in files:
    print(f"Reading {path.name}...")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []

        if reference_headers is None:
            reference_headers = headers
        elif headers != reference_headers:
            print("WARNING: Different column headers in", path.name)

        for row in reader:
            total_rows += 1

            student = row.get("ITEST_id", "").strip()
            skill = row.get("skill", "").strip()
            answer = row.get("correct", "").strip()

            if student:
                students.add(student)
            if skill:
                skills.add(skill)

            correctness[answer or "MISSING"] += 1

            for field in ["ITEST_id", "skill", "correct",
                          "startTime", "endTime"]:
                if not (row.get(field) or "").strip():
                    missing[field] += 1

print("\n===== COMBINED SUMMARY =====")
print("Files:", len(files))
print("Total records:", total_rows)
print("Unique students:", len(students))
print("Unique skills:", len(skills))
print("Correctness values:", correctness)
print("Missing required fields:", dict(missing))
print("Header column count:", len(reference_headers or []))
