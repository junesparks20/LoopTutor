
import json
from pathlib import Path

DATA_DIR = Path("data/mathdial")

for filename in ["train.jsonl", "test.jsonl"]:
    file_path = DATA_DIR / filename

    print("\n" + "=" * 60)
    print("FILE:", filename)
    print("=" * 60)

    if not file_path.exists():
        print("File not found:", file_path.resolve())
        continue

    records = []

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                print(f"Invalid JSON on line {line_number}: {error}")
                break

    print("Total records:", len(records))

    if not records:
        continue

    print("\nField names and data types:")
    for key, value in records[0].items():
        print(f"{key}: {type(value).__name__}")

    print("\nFirst record:")
    print(json.dumps(
        records[0],
        indent=2,
        ensure_ascii=False
    )[:4000])

    all_fields = set()
    for record in records:
        all_fields.update(record.keys())

    print("\nAll fields found:")
    print(sorted(all_fields))
