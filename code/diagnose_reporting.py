import csv
import sqlite3
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"


def inspect_reports(database, table):
    with sqlite3.connect(DATASET / database) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(f"SELECT * FROM {table}").fetchall()

    print(f"\n--- {table.upper()} ---")
    print("Total records:", len(rows))

    settlement = Counter(
        "missing" if row["settles_on"] is None else "present" for row in rows
    )
    print("Settlement dates:", dict(settlement))

    print("\nRecent records:")
    for row in rows:
        if row["delivery_id"] in (
            "delivery_01",
            "delivery_02",
            "delivery_03",
            "delivery_04",
            "delivery_2372",
            "delivery_2373",
        ):
            print(dict(row))


def inspect_sample():
    print("\n--- SAMPLE OUTPUT: case_01 ---")
    with (DATASET / "sample_output.csv").open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        for row in csv.DictReader(f):
            if row["case_id"] == "case_01":
                for key, value in row.items():
                    print(f"{key}: {value}")
                return

    print("case_01 not found")


inspect_reports("outcome_reports.sqlite", "outcome_reports")
inspect_reports("secondary_reports.sqlite", "secondary_reports")
inspect_sample()

print("\nREPORTING DIAGNOSTICS COMPLETED")
