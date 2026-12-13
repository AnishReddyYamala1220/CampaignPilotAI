import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"


def inspect(database, table):
    with sqlite3.connect(DATASET / database) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            f"""
            SELECT *
            FROM {table}
            WHERE settles_on IS NOT NULL
            ORDER BY settles_on, reported_on
            LIMIT 25
            """
        ).fetchall()

    print(f"\n--- {table.upper()} ---")
    print("Showing up to 25 reports with settlement dates")

    for row in rows:
        print(dict(row))


inspect("outcome_reports.sqlite", "outcome_reports")
inspect("secondary_reports.sqlite", "secondary_reports")

print("\nSETTLEMENT EXCEPTION DIAGNOSTICS COMPLETED")
