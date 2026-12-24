import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from database.database_manager import DatabaseManager

database = DatabaseManager(ROOT / "data" / "cybercrate.db")

record_id = database.add_assessment(
    "CyberCrate Database Test",
    "System",
    "Testing local SQLite database functionality."
)

records = database.list_assessments()

print("===== DATABASE TEST =====")
print(f"Database: {database.database_path}")
print(f"Created record ID: {record_id}")
print(f"Total records: {len(records)}")

for record in records:
    print(
        f"ID: {record['id']} | "
        f"Title: {record['title']} | "
        f"Status: {record['status']}"
    )

print("Database test: PASSED")
