
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"

def read_csv(filename):
    with (DATASET / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))

def read_db(filename, query, params=()):
    with sqlite3.connect(DATASET / filename) as con:
        con.row_factory = sqlite3.Row
        return [
            dict(row)
            for row in con.execute(query, params).fetchall()
        ]

requests = read_csv("sample_marketing_requests.csv")
outputs = read_csv("sample_output.csv")

output_ids = {row["case_id"] for row in outputs}

print("=" * 75)
print("CAMPAIGNPILOT AI - 37 CASE EVIDENCE COVERAGE VALIDATION")
print("=" * 75)
print("Sample requests:", len(requests))
print("Sample outputs:", len(outputs))
print("Requests without sample output:", len({
    row["case_id"] for row in requests
} - output_ids))

summary = []

for request in requests:
    case_id = request["case_id"]
    campaign_id = request["campaign_id"]
    cutoff = request["as_of"]

    scopes = read_db(
        "case_scopes.sqlite",
        "SELECT * FROM case_scopes WHERE case_id = ?",
        (case_id,)
    )

    eligible_scopes = [
        s for s in scopes if s["eligible"] == 1
    ]

    scope_ids = {s["scope_id"] for s in scopes}

    all_ads = read_db(
        "ads.sqlite",
        "SELECT * FROM ads WHERE campaign_id = ?",
        (campaign_id,)
    )

    ads = [
        a for a in all_ads
        if a["ad_source"] == "campaign"
    ]

    ad_ids = {a["ad_id"] for a in ads}

    deliveries = read_db(
        "delivery_report.sqlite",
        "SELECT * FROM delivery_report"
    )

    deliveries = [
        d for d in deliveries
        if d["scope_id"] in scope_ids
        and d["ad_id"] in ad_ids
        and d["delivery_date"] <= cutoff
    ]

    delivery_ids = {d["delivery_id"] for d in deliveries}

    outcomes = read_db(
        "outcome_reports.sqlite",
        "SELECT * FROM outcome_reports"
    )

    outcomes = [
        r for r in outcomes
        if r["delivery_id"] in delivery_ids
        and r["reported_on"] <= cutoff
    ]

    secondary = read_db(
        "secondary_reports.sqlite",
        "SELECT * FROM secondary_reports"
    )

    secondary = [
        r for r in secondary
        if r["delivery_id"] in delivery_ids
        and r["reported_on"] <= cutoff
    ]

    limits = read_db(
        "ad_limits.sqlite",
        "SELECT * FROM ad_limits"
    )

    limits = [
        r for r in limits
        if r["scope_id"] in scope_ids
        and r["ad_id"] in ad_ids
        and r["effective_on"] <= cutoff
        and r["reported_on"] <= cutoff
    ]

    comparisons = read_db(
        "ab_tests.sqlite",
        "SELECT * FROM ab_tests"
    )

    comparisons = [
        r for r in comparisons
        if r["delivery_id"] in delivery_ids
        and r["reported_on"] <= cutoff
    ]

    video = read_db(
        "video_segment_metrics.sqlite",
        "SELECT * FROM video_segment_metrics"
    )

    video = [
        r for r in video
        if r["delivery_id"] in delivery_ids
        and r["reported_on"] <= cutoff
    ]

    summary.append({
        "case_id": case_id,
        "scopes": len(scopes),
        "eligible": len(eligible_scopes),
        "ads": len(ads),
        "deliveries": len(deliveries),
        "outcomes": len(outcomes),
        "secondary": len(secondary),
        "limits": len(limits),
        "ab_test_arms": len(comparisons),
        "video_segments": len(video),
        "has_sample_output": case_id in output_ids
    })

print("\nCASE-BY-CASE RESULTS")
print("-" * 75)

for row in summary:
    print(
        f"{row['case_id']:8} | "
        f"scopes={row['scopes']:2} "
        f"eligible={row['eligible']:2} "
        f"ads={row['ads']:2} "
        f"deliveries={row['deliveries']:3} "
        f"outcomes={row['outcomes']:3} "
        f"secondary={row['secondary']:3} "
        f"limits={row['limits']:2} "
        f"AB={row['ab_test_arms']:2} "
        f"video={row['video_segments']:2} "
        f"sample={row['has_sample_output']}"
    )

print("\nTOTAL EVIDENCE RECORDS")
print("-" * 75)

for field in (
    "scopes", "eligible", "ads", "deliveries",
    "outcomes", "secondary", "limits",
    "ab_test_arms", "video_segments"
):
    print(f"{field:18}: {sum(r[field] for r in summary)}")

print("\nVALIDATION COMPLETED")
