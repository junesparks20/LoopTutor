
import csv
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data/assistment2017")

files = sorted(DATA_DIR.glob("student_log_*.csv"))

if not files:
    print("No student_log_*.csv files found.")
    print("Check the folder path:", DATA_DIR.resolve())
    raise SystemExit

for path in files:
    print("\n" + "=" * 65)
    print("FILE:", path.name)
    print("=" * 65)

    row_count = 0
    students = set()
    skills = set()
    correctness = Counter()
    row_lengths = Counter()
    sample_rows = []

    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        headers = reader.fieldnames or []
        print("Number of columns:", len(headers))
        print("Column names:")
        print(headers)

        required = [
            "ITEST_id", "skill", "correct",
            "startTime", "endTime"
        ]
        print("\nRequired fields present:")
        for field in required:
            print(f"{field}: {field in headers}")

        for row in reader:
            row_count += 1

            # Detect rows whose field count differs from the header.
            row_lengths[len(row)] += 1

            if row.get("ITEST_id"):
                students.add(row["ITEST_id"])

            if row.get("skill"):
                skills.add(row["skill"])

            if row.get("correct") is not None:
                correctness[row["correct"]] += 1

            if len(sample_rows) < 2:
                sample_rows.append(row)

    print("\nTotal records:", row_count)
    print("Unique students:", len(students))
    print("Unique skills:", len(skills))
    print("Correctness values:", correctness)
    print("Parsed row lengths:", row_lengths)

    print("\nSample records:")
    for row in sample_rows:
        print({
            key: row.get(key)
            for key in [
                "ITEST_id", "skill", "problemId",
                "startTime", "endTime", "correct"
            ]
        })

print("\nInspection complete.")
