
import json
from pathlib import Path
from collections import Counter
import re

data_dir = Path("data/mathdial")

def load_jsonl(filename):
    with (data_dir / filename).open(
        "r", encoding="utf-8"
    ) as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]

train = load_jsonl("train.jsonl")
test = load_jsonl("test.jsonl")

print("=== DATASET SUMMARY ===")
print("Training records:", len(train))
print("Test records:", len(test))

train_ids = {r["qid"] for r in train}
test_ids = {r["qid"] for r in test}

print("Duplicate question IDs across files:",
      len(train_ids & test_ids))

print("\n=== ANNOTATION VALUES ===")
for field in [
    "scenario",
    "self-correctness",
    "self-typical-confusion",
    "self-typical-interactions",
]:
    print(f"\n{field}:")
    print(Counter(str(r.get(field)) for r in train))

print("\n=== TEACHER STRATEGY LABELS ===")
labels = Counter()

for record in train:
    conversation = record.get("conversation", "")
    for label in re.findall(
        r"Teacher:\s*\(([^)]+)\)", conversation
    ):
        labels[label.strip().lower()] += 1

for label, count in labels.most_common():
    print(f"{label}: {count}")

print("\n=== CONVERSATION LENGTH ===")
lengths = [
    len(r.get("conversation", "").split("|EOM|"))
    for r in train
]
print("Shortest:", min(lengths))
print("Longest:", max(lengths))
print("Average turns:", round(sum(lengths) / len(lengths), 2))

print("\n=== EXAMPLE MISCONCEPTIONS ===")
for record in train[:5]:
    print("-", record["teacher_described_confusion"])

print("\nInspection complete.")
