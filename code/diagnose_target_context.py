import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"


def show_scopes():
    ids = (
        "scope_1379",
        "scope_704",
        "scope_705",
        "scope_725",
        "scope_938",
        "scope_939",
        "scope_980",
    )

    with sqlite3.connect(DATASET / "case_scopes.sqlite") as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            "SELECT * FROM case_scopes WHERE scope_id IN "
            "(?,?,?,?,?,?,?) ORDER BY scope_id",
            ids,
        ).fetchall()

    print("\n--- SCOPE DETAILS ---")
    for row in rows:
        print(dict(row))


def show_deliveries():
    with sqlite3.connect(DATASET / "delivery_report.sqlite") as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            "SELECT * FROM delivery_report WHERE delivery_id IN (?,?)",
            ("delivery_2372", "delivery_2373"),
        ).fetchall()

    print("\n--- HISTORICAL DELIVERIES ---")
    for row in rows:
        print(dict(row))


def show_sample_output():
    path = DATASET / "sample_output.csv"
    print("\n--- SAMPLE OUTPUT FOR case_36 ---")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["case_id"] == "case_36":
                print(row)
                return

    print("case_36 not found in sample_output.csv")


show_scopes()
show_deliveries()
show_sample_output()

print("\nDIAGNOSTICS COMPLETED")
