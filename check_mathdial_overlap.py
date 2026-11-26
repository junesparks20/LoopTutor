
import json
from pathlib import Path

data_dir = Path("data/mathdial")

def load_records(filename):
    with (data_dir / filename).open(
        "r", encoding="utf-8"
    ) as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]

train = load_records("train.jsonl")
test = load_records("test.jsonl")

train_by_id = {r["qid"]: r for r in train}
test_by_id = {r["qid"]: r for r in test}

overlap = set(train_by_id) & set(test_by_id)

identical = 0
different = 0

print("Overlapping question IDs:", len(overlap))

for qid in sorted(overlap):
    a = train_by_id[qid]
    b = test_by_id[qid]

    if a == b:
        identical += 1
    else:
        different += 1

print("Identical records:", identical)
print("Different records:", different)

print("\n=== FIRST 3 OVERLAPPING EXAMPLES ===")

for qid in sorted(overlap)[:3]:
    a = train_by_id[qid]
    b = test_by_id[qid]

    print(f"\nQuestion ID: {qid}")
    print("Same question:", a["question"] == b["question"])
    print("Same conversation:",
          a["conversation"] == b["conversation"])
    print("Train scenario:", a["scenario"])
    print("Test scenario:", b["scenario"])

print("\nCheck complete.")
