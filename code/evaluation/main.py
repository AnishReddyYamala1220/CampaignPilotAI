"""Validate generated output against the challenge contract and supplied source data."""

import csv, json, sqlite3, sys, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dataset"
OUTPUT = ROOT / "output.csv"
FIELDS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


def read_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def evaluate(input_path=OUTPUT, sample=False):
    requests = read_csv(
        DATA / ("sample_marketing_requests.csv" if sample else "marketing_requests.csv")
    )
    request_map = {r["case_id"]: r for r in requests}
    if not input_path.exists():
        raise SystemExit(f"{input_path.name} is missing. Run the agent first.")
    with input_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        rows = list(reader)
    if header != FIELDS:
        raise SystemExit(f"Output header mismatch: {header}")
    con = sqlite3.connect(DATA / "case_scopes.sqlite")
    scope_map = {}
    for row in con.execute(
        "SELECT scope_id,case_id,eligible,max_spend_usd FROM case_scopes"
    ):
        scope_map[row[0]] = row[1:]
    con.close()
    con = sqlite3.connect(DATA / "ads.sqlite")
    ad_map = {
        r[0]: (r[1], r[2])
        for r in con.execute("SELECT ad_id,campaign_id,ad_source FROM ads")
    }
    con.close()
    verdicts = []
    seen = set()
    errors = []
    for row in rows:
        cid = row.get("case_id")
        req = request_map.get(cid)
        issues = []
        if not req:
            issues.append("unknown case_id")
        if cid in seen:
            issues.append("duplicate case_id")
        seen.add(cid)
        parsed = {}
        for key in FIELDS:
            if key.endswith("_json"):
                try:
                    parsed[key] = json.loads(row.get(key) or "")
                    if not isinstance(parsed[key], list):
                        issues.append(f"{key} must be a JSON array")
                    elif any(not isinstance(x, dict) for x in parsed[key]):
                        issues.append(f"{key} entries must be objects")
                except Exception:
                    issues.append(f"{key} invalid JSON")
        try:
            unallocated = float(row["unallocated_budget_usd"])
        except Exception:
            unallocated = -1
            issues.append("invalid unallocated budget")
        if req:
            budget = float(req["budget_usd"])
            allocs = (
                parsed.get("allocations_json", [])
                if isinstance(parsed.get("allocations_json"), list)
                else []
            )
            total = 0
            scope_totals = {}
            ad_scope_totals = {}
            for a in allocs:
                amount = float(a.get("allocation_usd") or 0)
                total += amount
                sid = (a.get("scope") or {}).get("scope_id")
                scope = scope_map.get(sid)
                if not scope or scope[0] != cid or int(scope[1] or 0) != 1:
                    issues.append(f"ineligible or cross-case scope {sid}")
                if amount < 0:
                    issues.append("negative allocation")
                scope_totals[sid] = scope_totals.get(sid, 0) + amount
                aid = a.get("ad_variant_id")
                ad = ad_map.get(aid)
                if not ad or ad[0] != req["campaign_id"] or ad[1] != "campaign":
                    issues.append(f"invalid campaign ad {aid}")
                ad_scope_totals[(sid, aid)] = (
                    ad_scope_totals.get((sid, aid), 0) + amount
                )
            for sid, amount in scope_totals.items():
                if (
                    sid in scope_map
                    and scope_map[sid][2] is not None
                    and amount > float(scope_map[sid][2]) + 0.01
                ):
                    issues.append(f"scope cap exceeded {sid}")
            if abs(total + unallocated - budget) > 0.02:
                issues.append("budget does not reconcile")
            if unallocated < -0.001 or total > budget + 0.01:
                issues.append("budget overspend")
        verdicts.append((cid, "PASS" if not issues else "FAIL", issues))
    missing = set(request_map) - seen
    for cid in sorted(missing):
        verdicts.append((cid, "FAIL", ["missing output row"]))
    report = (
        ROOT
        / "code"
        / "evaluation"
        / ("sample_evaluation.md" if sample else "evaluation.md")
    )
    report.parent.mkdir(exist_ok=True)
    with report.open("w", encoding="utf-8") as f:
        f.write("# CampaignPilot AI — Evaluation\n\n")
        f.write(
            f'- Requests expected: {len(requests)}\n- Output rows: {len(rows)}\n- Unique output case IDs: {len(seen)}\n- Missing case IDs: {len(missing)}\n- Failed rows: {sum(v=="FAIL" for _,v,_ in verdicts)}\n\n'
        )
        f.write(
            "This evaluator checks output schema, JSON-array structure, case coverage, eligible scope membership, non-negative allocations, and budget reconciliation. It does not certify that campaign strategy, metric interpretation, creative observations, A/B causal claims, or LLM reasoning are substantively correct; those require expert review against source evidence.\n\n"
        )
        f.write("| Case | Verdict | Findings |\n|---|---|---|\n")
        for cid, v, issues in verdicts:
            f.write(
                f'| {cid} | {v} | {"; ".join(issues) if issues else "Structural checks passed"} |\n'
            )
    usage = ROOT / "code" / "evaluation" / "llm_usage.jsonl"
    records = []
    if usage.exists():
        for line in usage.read_text(encoding="utf-8").splitlines():
            try:
                records.append(json.loads(line))
            except Exception:
                pass
    known = [r for r in records if isinstance(r.get("total_tokens"), int)]
    total = sum(r["total_tokens"] for r in known)
    inp = sum(r.get("input_tokens") or 0 for r in known)
    out = sum(r.get("output_tokens") or 0 for r in known)
    report = ROOT / "code" / "evaluation" / "usage_report.md"
    with report.open("w", encoding="utf-8") as f:
        f.write("# Model usage report\n\n")
        f.write(
            "This report is generated from captured provider usage metadata. It does not estimate or invent missing token counts or costs.\n\n"
        )
        f.write(
            f'- Provider: Google Gemini\n- Model: {records[-1].get("model","not recorded") if records else "not recorded"}\n- Recorded model calls: {len(records)}\n- Calls with token metadata: {len(known)}\n- Input tokens: {inp}\n- Output tokens: {out}\n- Total tokens: {total}\n- Estimated cost: Not calculated (no verified price schedule is configured).\n'
        )
        if len(records) < len(requests):
            f.write(
                f"\n**Coverage note:** {len(records)} Gemini calls were recorded for {len(requests)} scored requests. Review missing calls/errors before submission.\n"
            )
    print(
        f'Rows={len(rows)} | Missing={len(missing)} | Failed={sum(v=="FAIL" for _,v,_ in verdicts)}'
    )
    return 1 if missing or any(v == "FAIL" for _, v, _ in verdicts) else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--input", type=Path)
    args = parser.parse_args()
    sys.exit(
        evaluate(
            args.input or (ROOT / "output.sample.csv" if args.sample else OUTPUT),
            args.sample,
        )
    )
