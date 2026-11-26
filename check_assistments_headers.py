
import csv
from pathlib import Path

DATA_DIR = Path("data/assistment2017")
files = sorted(DATA_DIR.glob("student_log_*.csv"))

if not files:
    print("No student log files found.")
    raise SystemExit

def read_headers(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return next(csv.reader(f), [])

reference_file = files[0]
reference = read_headers(reference_file)

print("Reference file:", reference_file.name)
print("Reference column count:", len(reference))

for path in files[1:]:
    headers = read_headers(path)

    if headers == reference:
        print(f"\n{path.name}: Headers match")
        continue

    print(f"\n{path.name}: Headers differ")
    print("Column count:", len(headers))
    print("Columns missing from this file:",
          [c for c in reference if c not in headers])
    print("Additional columns:",
          [c for c in headers if c not in reference])

    if len(headers) == len(reference):
        differences = [
            (i + 1, reference[i], headers[i])
            for i in range(len(reference))
            if reference[i] != headers[i]
        ]
        print("Different column positions:")
        for position, first, second in differences:
            print(f"  Position {position}: {first!r} vs {second!r}")

print("\nHeader inspection complete.")
