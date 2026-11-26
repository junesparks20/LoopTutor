
import sqlite3
from pathlib import Path

db_path = Path("database/looptutor.db")

connection = sqlite3.connect(db_path)
connection.row_factory = sqlite3.Row

cursor = connection.cursor()

cursor.execute("""
    SELECT
        interaction_id,
        student_id,
        skill_id,
        strategy,
        strategy_reason,
        validation_passed,
        fallback_used,
        response_latency,
        llm_response
    FROM interactions
    WHERE student_id = ?
    ORDER BY interaction_id DESC
    LIMIT 1
""", ("demo_student",))

row = cursor.fetchone()

if row:
    for key in row.keys():
        print(f"{key}: {row[key]}")
else:
    print("No interaction found.")

connection.close()
