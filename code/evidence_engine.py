
import csv
import json
import re
import sqlite3
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"
OUTPUT_DIR = ROOT / "code" / "evidence_previews"

DATABASES = {
    "ab_tests": "ab_tests.sqlite",
    "ad_limits": "ad_limits.sqlite",
    "ads": "ads.sqlite",
    "case_scopes": "case_scopes.sqlite",
    "delivery_report": "delivery_report.sqlite",
    "outcome_reports": "outcome_reports.sqlite",
    "secondary_reports": "secondary_reports.sqlite",
    "video_segment_metrics": "video_segment_metrics.sqlite",
}


def read_table(database_name, table_name):
    path = DATASET / DATABASES[database_name]

    with sqlite3.connect(path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            f'SELECT * FROM "{table_name}"'
        ).fetchall()

    return [dict(row) for row in rows]



def read_requests():
    requests = []

    for filename in [
        "marketing_requests.csv",
        "sample_marketing_requests.csv"
    ]:
        path = DATASET / filename

        with path.open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            requests.extend(csv.DictReader(file))

    return requests



def date_is_valid(value, cutoff):
    return bool(value) and str(value)[:10] <= cutoff


def normalize(value):
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def find_campaign_briefs(ads):
    brands = {
        ad.get("brand")
        for ad in ads
        if ad.get("brand")
    }

    briefs = []

    brief_dir = DATASET / "campaign_briefs"

    for brand in sorted(brands):
        target = normalize(brand)

        for path in brief_dir.glob("*.md"):
            if normalize(path.stem) == target:
                briefs.append({
                    "brand": brand,
                    "file": path.name,
                    "content": path.read_text(
                        encoding="utf-8"
                    )
                })
                break

    return briefs


def build_case_evidence(request):
    case_id = request["case_id"]
    campaign_id = request["campaign_id"]
    cutoff = request["as_of"][:10]

    scopes_all = read_table("case_scopes", "case_scopes")
    scopes = [
        row for row in scopes_all
        if row["case_id"] == case_id
    ]

    scope_ids = {row["scope_id"] for row in scopes}

    ads_all = read_table("ads", "ads")
    ads = [
        row for row in ads_all
        if row["campaign_id"] == campaign_id
        and row["ad_source"] == "campaign"
    ]

    ad_ids = {row["ad_id"] for row in ads}

    deliveries_all = read_table(
        "delivery_report", "delivery_report"
    )

    deliveries = [
        row for row in deliveries_all
        if row["scope_id"] in scope_ids
        and row["ad_id"] in ad_ids
        and date_is_valid(row["delivery_date"], cutoff)
    ]

    delivery_ids = {row["delivery_id"] for row in deliveries}

    outcomes_all = read_table(
        "outcome_reports", "outcome_reports"
    )

    outcomes = [
        row for row in outcomes_all
        if row["delivery_id"] in delivery_ids
        and date_is_valid(row["reported_on"], cutoff)
    ]

    for row in outcomes:
        row["evidence_status"] = (
            "confirmed"
            if date_is_valid(row.get("settles_on"), cutoff)
            else "pending"
        )

    secondary_all = read_table(
        "secondary_reports", "secondary_reports"
    )

    secondary = [
        row for row in secondary_all
        if row["delivery_id"] in delivery_ids
        and date_is_valid(row["reported_on"], cutoff)
    ]

    for row in secondary:
        row["evidence_status"] = (
            "confirmed"
            if date_is_valid(row.get("settles_on"), cutoff)
            else "pending"
        )

    limits_all = read_table("ad_limits", "ad_limits")

    limits = [
        row for row in limits_all
        if row["scope_id"] in scope_ids
        and row["ad_id"] in ad_ids
        and date_is_valid(row["effective_on"], cutoff)
        and date_is_valid(row["reported_on"], cutoff)
    ]

    ab_all = read_table("ab_tests", "ab_tests")

    comparisons = [
        row for row in ab_all
        if row["delivery_id"] in delivery_ids
        and date_is_valid(row["reported_on"], cutoff)
    ]

    video_all = read_table(
        "video_segment_metrics", "video_segment_metrics"
    )

    video_segments = [
        row for row in video_all
        if row["delivery_id"] in delivery_ids
        and date_is_valid(row["reported_on"], cutoff)
    ]

    media_files = []

    for ad in ads:
        media_path = ad.get("media_path")

        if media_path:
            candidate = DATASET / media_path

            media_files.append({
                "ad_id": ad["ad_id"],
                "media_path": media_path,
                "exists": candidate.is_file()
            })

    return {
        "request": request,
        "cutoff_date": cutoff,
        "campaign_briefs": find_campaign_briefs(ads),
        "eligible_scopes": scopes,
        "ads": ads,
        "deliveries": deliveries,
        "outcome_reports": outcomes,
        "secondary_reports": secondary,
        "ad_limits": limits,
        "ab_tests": comparisons,
        "video_segments": video_segments,
        "media_files": media_files,
        "retrieval_summary": {
            "scopes": len(scopes),
            "ads": len(ads),
            "deliveries": len(deliveries),
            "outcomes": len(outcomes),
            "secondary_reports": len(secondary),
            "ad_limits": len(limits),
            "ab_test_deliveries": len(comparisons),
            "video_segments": len(video_segments),
            "briefs": len(find_campaign_briefs(ads))
        }
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    requests = read_requests()
    request_map = {
        row["case_id"]: row for row in requests
    }

    test_cases = ["case_36", "case_01"]

    for case_id in test_cases:
        request = request_map.get(case_id)

        if not request:
            print(f"Request not found: {case_id}")
            continue

        evidence = build_case_evidence(request)

        output_path = OUTPUT_DIR / f"{case_id}.json"

        output_path.write_text(
            json.dumps(
                evidence,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        print(f"\nCASE: {case_id}")
        print(json.dumps(
            evidence["retrieval_summary"],
            indent=2
        ))
        print("Saved:", output_path)

    print("\nEVIDENCE RETRIEVAL COMPLETED")


if __name__ == "__main__":
    main()
