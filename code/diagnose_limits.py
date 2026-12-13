import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"


def inspect(database, query, params=()):
    path = DATASET / database

    with sqlite3.connect(path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(query, params).fetchall()

    print(f"\nDATABASE: {database}")
    print("RECORDS:", len(rows))

    for row in rows:
        print(dict(row))


print("=" * 60)
print("CAMPAIGNPILOT AI - TARGET LIMIT DIAGNOSTICS")
print("=" * 60)

inspect(
    "case_scopes.sqlite",
    """
    SELECT *
    FROM case_scopes
    WHERE case_id = ?
    """,
    ("case_36",),
)

inspect(
    "ad_limits.sqlite",
    """
    SELECT *
    FROM ad_limits
    WHERE scope_id = ?
       OR ad_id IN (?, ?)
    ORDER BY effective_on, reported_on
    """,
    ("scope_1379", "ad_09", "ad_11"),
)

inspect(
    "outcome_reports.sqlite",
    """
    SELECT *
    FROM outcome_reports
    WHERE delivery_id IN (?, ?)
    """,
    ("delivery_2372", "delivery_2373"),
)

inspect(
    "secondary_reports.sqlite",
    """
    SELECT *
    FROM secondary_reports
    WHERE delivery_id IN (?, ?)
    """,
    ("delivery_2372", "delivery_2373"),
)

print("\nDIAGNOSTICS COMPLETED")
