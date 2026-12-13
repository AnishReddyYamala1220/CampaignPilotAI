"""Sample-pack smoke tests for the evidence-grounded planning engine."""

import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import load_requests, load_cache, build_plan


def main():
    requests = load_requests("sample_marketing_requests.csv")
    cache = load_cache()
    scope_by = {x["scope_id"]: x for x in cache["scopes"]}
    ads_by = {x["ad_id"]: x for x in cache["ads"]}
    assert len(requests) == 37, f"expected 37 sample requests, got {len(requests)}"
    for req in requests:
        plan = build_plan(req, cache)
        budget = float(req["budget_usd"])
        allocs = json.loads(plan["allocations_json"])
        unalloc = float(plan["unallocated_budget_usd"])
        assert (
            abs(sum(float(a["allocation_usd"]) for a in allocs) + unalloc - budget)
            < 0.02
        ), req["case_id"]
        for a in allocs:
            scope = scope_by[a["scope"]["scope_id"]]
            ad = ads_by[a["ad_variant_id"]]
            assert (
                scope["case_id"] == req["case_id"] and int(scope["eligible"]) == 1
            ), req["case_id"]
            assert (
                ad["campaign_id"] == req["campaign_id"]
                and ad["ad_source"] == "campaign"
            ), req["case_id"]
        for field in (
            "decision_metrics_json",
            "creative_recommendations_json",
            "comparisons_json",
            "evidence_refs_json",
        ):
            assert isinstance(json.loads(plan[field]), list), (req["case_id"], field)
    print(
        f"PASS: {len(requests)} sample plans; schema, budget reconciliation and campaign/scope eligibility."
    )


if __name__ == "__main__":
    main()
