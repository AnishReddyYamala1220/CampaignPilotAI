
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"

def inspect_csv(path):
    print(f"\nCSV: {path.name}")
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        print("Columns:", reader.fieldnames)
        print("Rows:", len(rows))
        if rows:
            print("First record:", rows[0])

def inspect_database(path):
    print(f"\nDATABASE: {path.name}")
    connection = sqlite3.connect(path)
    cursor = connection.cursor()

    tables = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    for (table,) in tables:
        columns = cursor.execute(
            f'PRAGMA table_info("{table}")'
        ).fetchall()

        count = cursor.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        ).fetchone()[0]

        print(f"\nTable: {table}")
        print("Rows:", count)
        print("Columns:", [column[1] for column in columns])

    connection.close()

def main():
    print("=" * 65)
    print("CAMPAIGNPILOT AI - DATA AUDIT")
    print("=" * 65)

    required_csv = [
        "marketing_requests.csv",
        "sample_marketing_requests.csv",
        "sample_output.csv",
        "output.csv"
    ]

    for name in required_csv:
        path = DATASET / name
        if path.exists():
            inspect_csv(path)
        else:
            print(f"\nMISSING CSV: {name}")

    for path in sorted(DATASET.glob("*.sqlite")):
        inspect_database(path)

    briefs = list((DATASET / "campaign_briefs").glob("*.md"))
    media = [
        path for path in (DATASET / "media").rglob("*")
        if path.is_file()
    ]

    print("\nCAMPAIGN BRIEFS:", len(briefs))
    print("MEDIA FILES:", len(media))

    print("\nDATA AUDIT COMPLETED")

if __name__ == "__main__":
    main()
