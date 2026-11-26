
from pathlib import Path

DATA_DIR = Path("data/assistment2017")

print("=== ASSISTMENTS 2017 FILE INSPECTION ===")
print("Folder:", DATA_DIR.resolve())

if not DATA_DIR.exists():
    print("ERROR: Folder not found!")
else:
    files = [p for p in DATA_DIR.rglob("*") if p.is_file()]

    if not files:
        print("No files found in this folder.")

    for file_path in files:
        print("\n" + "-" * 55)
        print("Filename:", file_path.name)
        print("Extension:", file_path.suffix or "(no extension)")
        print("Size (MB):", round(file_path.stat().st_size / (1024 * 1024), 2))

        if file_path.suffix.lower() in [".csv", ".txt", ".tsv"]:
            try:
                with file_path.open(
                    "r", encoding="utf-8-sig", errors="replace"
                ) as file:
                    for i in range(5):
                        line = file.readline()
                        if not line:
                            break
                        print(line.rstrip()[:500])
            except OSError as error:
                print("Could not read file:", error)

        elif file_path.suffix.lower() in [".zip", ".gz", ".parquet", ".xlsx"]:
            print("Compressed or structured file; contents not opened yet.")

        else:
            print("File listed; format requires separate inspection.")

print("\nInspection complete.")
