"""Evidence-grounded campaign planning engine for CampaignPilot AI."""

import csv, json, sqlite3
from pathlib import Path
from collections import defaultdict
from reporting_rules import get_report_status

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset"
OUTPUT_FIELDS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]
DBS = {
    "scopes": "case_scopes.sqlite",
    "ads": "ads.sqlite",
    "delivery": "delivery_report.sqlite",
    "outcomes": "outcome_reports.sqlite",
    "secondary": "secondary_reports.sqlite",
    "limits": "ad_limits.sqlite",
    "ab": "ab_tests.sqlite",
    "video": "video_segment_metrics.sqlite",
}


def table(key, name):
    with sqlite3.connect(DATA / DBS[key]) as c:
        c.row_factory = sqlite3.Row
        return [dict(x) for x in c.execute(f'SELECT * FROM "{name}"')]


def load_requests(filename="marketing_requests.csv"):
    with (DATA / filename).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def n(v):
    try:
        return float(v) if v not in (None, "") else None
    except (ValueError, TypeError):
        return None


def money(v):
    return round(float(v or 0), 2)


def build_plan(req, cache):
    cid, campaign, cutoff = req["case_id"], req["campaign_id"], req["as_of"][:10]
    budget = money(n(req.get("budget_usd")) or 0)
    scopes = [x for x in cache["scopes"] if x["case_id"] == cid]
    eligible = [x for x in scopes if int(x.get("eligible") or 0) == 1]
    scope_ids = {x["scope_id"] for x in scopes}
    ads = [
        x
        for x in cache["ads"]
        if x["campaign_id"] == campaign and x.get("ad_source") == "campaign"
    ]
    ad_ids = {x["ad_id"] for x in ads}
    deliveries = [
        x
        for x in cache["delivery"]
        if x["scope_id"] in scope_ids
        and x["ad_id"] in ad_ids
        and x.get("delivery_date")
        and x["delivery_date"][:10] <= cutoff
    ]
    dids = {x["delivery_id"] for x in deliveries}
    outcomes = [
        x
        for x in cache["outcomes"]
        if x["delivery_id"] in dids
        and x.get("reported_on")
        and x["reported_on"][:10] <= cutoff
    ]
    secondary = [
        x
        for x in cache["secondary"]
        if x["delivery_id"] in dids
        and x.get("reported_on")
        and x["reported_on"][:10] <= cutoff
    ]
    limits = [
        x
        for x in cache["limits"]
        if x["scope_id"] in scope_ids
        and x["ad_id"] in ad_ids
        and x.get("effective_on")
        and x["effective_on"][:10] <= cutoff
        and x.get("reported_on")
        and x["reported_on"][:10] <= cutoff
    ]
    limits_by = defaultdict(list)
    for x in limits:
        limits_by[(x["scope_id"], x["ad_id"])].append(x)
    by_delivery = defaultdict(list)
    for x in deliveries:
        by_delivery[x["delivery_id"]].append(x)
    outcome_by = defaultdict(list)
    for x in outcomes:
        outcome_by[x["delivery_id"]].append(x)
    secondary_by = defaultdict(list)
    for x in secondary:
        secondary_by[x["delivery_id"]].append(x)
    candidates = []
    metrics = []
    refs = []
    briefs = []
    for ad in ads:
        brand = (ad.get("brand") or "").strip().lower().replace(" ", "-")
        for bp in (DATA / "campaign_briefs").glob("*.md"):
            if bp.stem.lower().replace(" ", "-") == brand:
                briefs = [
                    {
                        "brand": ad.get("brand"),
                        "content": bp.read_text(encoding="utf-8"),
                    }
                ]
                break
        if briefs:
            break
    event = req.get("success_event")
    sec_name = req.get("secondary_metric")
    operator = req.get("secondary_operator") or "<="
    sec_limit = n(req.get("secondary_limit_pct"))
    for scope in eligible:
        for ad in ads:
            ds = [
                d
                for d in deliveries
                if d["scope_id"] == scope["scope_id"] and d["ad_id"] == ad["ad_id"]
            ]
            if not ds:
                continue
            spend = sum(n(d.get("spend_usd")) or 0 for d in ds)
            event_rows = []
            sec_rows = []
            for d in ds:
                event_rows += [
                    o for o in outcome_by[d["delivery_id"]] if o.get("event") == event
                ]
                sec_rows += [
                    s
                    for s in secondary_by[d["delivery_id"]]
                    if s.get("metric") == sec_name
                ]
            event_latest = []
            sec_latest = []
            for d in ds:
                er = [
                    o for o in outcome_by[d["delivery_id"]] if o.get("event") == event
                ]
                if er:
                    er.sort(key=lambda z: z.get("reported_on") or "")
                    event_latest.append((d, er[-1]))
                sr = [
                    s
                    for s in secondary_by[d["delivery_id"]]
                    if s.get("metric") == sec_name
                ]
                if sr:
                    sr.sort(key=lambda z: z.get("reported_on") or "")
                    sec_latest.append((d, sr[-1]))
            confirmed = [
                (d, o)
                for d, o in event_latest
                if get_report_status(o, cutoff, "count") == "confirmed"
            ]
            pending = any(
                get_report_status(o, cutoff, "count") == "pending"
                for _, o in event_latest
            )
            outcomes_count = (
                sum(n(o.get("count")) or 0 for _, o in confirmed) if confirmed else None
            )
            primary_status = (
                "confirmed" if confirmed else ("pending" if pending else "unavailable")
            )
            cpo = (
                (spend / outcomes_count)
                if outcomes_count and outcomes_count > 0
                else None
            )
            valid_sec = [
                s
                for _, s in sec_latest
                if get_report_status(s, cutoff, "numerator") == "confirmed"
                and n(s.get("denominator")) not in (None, 0)
            ]
            pending_sec = any(
                get_report_status(s, cutoff, "numerator") == "pending"
                for _, s in sec_latest
            )
            num = (
                sum(n(s.get("numerator")) or 0 for s in valid_sec)
                if valid_sec
                else None
            )
            den = (
                sum(n(s.get("denominator")) or 0 for s in valid_sec)
                if valid_sec
                else None
            )
            sec_value = (num / den * 100) if den else None
            sec_status = (
                "confirmed"
                if valid_sec
                else ("pending" if pending_sec else "unavailable")
            )
            sec_ok = (
                None
                if sec_value is None or sec_limit is None
                else (
                    sec_value <= sec_limit
                    if operator.strip() in ("<=", "≤")
                    else (
                        sec_value < sec_limit
                        if operator.strip() == "<"
                        else (
                            sec_value >= sec_limit
                            if operator.strip() == ">="
                            else (
                                sec_value > sec_limit
                                if operator.strip() == ">"
                                else None
                            )
                        )
                    )
                )
            )
            scope_cap = n(scope.get("max_spend_usd"))
            ad_caps = [
                n(x.get("max_spend_usd"))
                for x in limits_by[(scope["scope_id"], ad["ad_id"])]
                if n(x.get("max_spend_usd")) is not None
            ]
            ad_cap = min(ad_caps) if ad_caps else None
            capacity = min(
                [x for x in (scope_cap, ad_cap) if x is not None], default=budget
            )
            objective = req.get("objective") or "cost_per_outcome"
            primary_value = (
                cpo
                if objective == "cost_per_outcome"
                else outcomes_count if objective == "max_confirmed_outcomes" else None
            )
            primary_unit = (
                "USD"
                if objective == "cost_per_outcome"
                else (
                    "outcomes"
                    if objective == "max_confirmed_outcomes"
                    else "USD net value"
                )
            )
            eligible_metric = (
                primary_status == "confirmed"
                and primary_value is not None
                and primary_value > 0
                and sec_status == "confirmed"
                and sec_ok is True
            )
            candidates.append(
                {
                    "ad": ad,
                    "scope": scope,
                    "spend": spend,
                    "count": outcomes_count,
                    "cpo": cpo,
                    "primary_value": primary_value,
                    "primary_unit": primary_unit,
                    "primary_status": primary_status,
                    "sec_value": sec_value,
                    "sec_status": sec_status,
                    "sec_ok": sec_ok,
                    "capacity": max(0, capacity),
                    "fundable": eligible_metric,
                }
            )
            metrics.append(
                {
                    "ad_variant_id": ad["ad_id"],
                    "scope": {"scope_id": scope["scope_id"]},
                    "primary": {
                        "name": objective,
                        "value": (
                            round(primary_value, 4)
                            if primary_value is not None
                            else None
                        ),
                        "unit": primary_unit if primary_value is not None else None,
                        "status": primary_status,
                    },
                    "secondary": {
                        "name": sec_name,
                        "value": round(sec_value, 4) if sec_value is not None else None,
                        "unit": "percent",
                        "status": sec_status,
                        "operator": operator,
                        "limit": sec_limit,
                        "meets_limit": sec_ok,
                    },
                }
            )
            for d, o in event_latest:
                refs.append(
                    {
                        "source_id": o.get("report_id"),
                        "detail": f"{event} report for {ad['ad_id']} in {scope['scope_id']}",
                    }
                )
            for _, s in sec_latest:
                refs.append(
                    {
                        "source_id": s.get("report_id"),
                        "detail": f"{sec_name} evidence for {ad['ad_id']} in {scope['scope_id']}",
                    }
                )
    ab = [
        x
        for x in cache["ab"]
        if x["delivery_id"] in dids
        and x.get("reported_on")
        and x["reported_on"][:10] <= cutoff
    ]
    from llm_advisor import advise

    advisor = advise(req, briefs, ads, metrics, ab)
    if req.get("objective") == "net_value":
        unit_values = (advisor or {}).get("ad_unit_contribution_usd", {})
        for c in candidates:
            unit = n(unit_values.get(c["ad"]["ad_id"]))
            unit = unit if unit is not None else n(req.get("outcome_value_usd"))
            incentive = n(req.get("incentive_cost_usd")) or 0
            c["primary_value"] = (
                round((c["count"] or 0) * (unit - incentive) - c["spend"], 4)
                if unit is not None and c["count"] is not None
                else None
            )
            c["primary_unit"] = "USD net value"
            c["fundable"] = (
                c["primary_status"] == "confirmed"
                and c["primary_value"] is not None
                and c["sec_status"] == "confirmed"
                and c["sec_ok"] is True
                and c["primary_value"] > 0
            )
            for m in metrics:
                if (
                    m["ad_variant_id"] == c["ad"]["ad_id"]
                    and m["scope"]["scope_id"] == c["scope"]["scope_id"]
                ):
                    m["primary"]["value"] = c["primary_value"]
                    m["primary"]["unit"] = (
                        c["primary_unit"] if c["primary_value"] is not None else None
                    )
    objective = req.get("objective") or "cost_per_outcome"
    ranked = sorted(
        [c for c in candidates if c["fundable"] and c["capacity"] > 0],
        key=lambda c: (
            c["primary_value"]
            if objective == "cost_per_outcome"
            else -c["primary_value"]
        ),
    )
    allocations = []
    remaining = budget
    scope_remaining = {
        s["scope_id"]: max(
            0,
            (
                n(s.get("max_spend_usd"))
                if n(s.get("max_spend_usd")) is not None
                else budget
            ),
        )
        for s in eligible
    }
    for c in ranked:
        if remaining <= 0:
            break
        amount = money(
            min(
                remaining, c["capacity"], scope_remaining.get(c["scope"]["scope_id"], 0)
            )
        )
        if amount > 0:
            allocations.append(
                {
                    "ad_variant_id": c["ad"]["ad_id"],
                    "scope": {"scope_id": c["scope"]["scope_id"]},
                    "allocation_usd": amount,
                }
            )
            remaining = money(remaining - amount)
            scope_remaining[c["scope"]["scope_id"]] = money(
                scope_remaining.get(c["scope"]["scope_id"], 0) - amount
            )
    comps = []
    if ab:
        groups = defaultdict(list)
        delivery_map = {d["delivery_id"]: d for d in deliveries}
        for x in ab:
            groups[x.get("comparison_id")].append(x)
        for comp, rows in groups.items():
            arm_groups = defaultdict(list)
            for x in rows:
                arm_groups[x.get("arm_id")].append(x)
            arm_results = []
            for arm_id, arm_rows in arm_groups.items():
                arm_spend = 0
                arm_outcomes = 0
                arm_num = 0
                arm_den = 0
                arm_primary_status = []
                arm_secondary_status = []
                delivery_refs = []
                for ar in arm_rows:
                    d = delivery_map.get(ar["delivery_id"])
                    if not d:
                        continue
                    arm_spend += n(d.get("spend_usd")) or 0
                    delivery_refs.append(ar["delivery_id"])
                    er = [
                        o
                        for o in outcome_by[d["delivery_id"]]
                        if o.get("event") == event
                    ]
                    if er:
                        er.sort(key=lambda z: z.get("reported_on") or "")
                        latest = er[-1]
                        st = get_report_status(latest, cutoff, "count")
                        arm_primary_status.append(st)
                        if st == "confirmed":
                            arm_outcomes += n(latest.get("count")) or 0
                    sr = [
                        z
                        for z in secondary_by[d["delivery_id"]]
                        if z.get("metric") == sec_name
                    ]
                    if sr:
                        sr.sort(key=lambda z: z.get("reported_on") or "")
                        latest = sr[-1]
                        st = get_report_status(latest, cutoff, "numerator")
                        arm_secondary_status.append(st)
                        if st == "confirmed" and n(latest.get("denominator")) not in (
                            None,
                            0,
                        ):
                            arm_num += n(latest.get("numerator")) or 0
                            arm_den += n(latest.get("denominator")) or 0
                arm_results.append(
                    {
                        "arm_id": arm_id,
                        "delivery_ids": delivery_refs,
                        "spend_usd": round(arm_spend, 2),
                        "qualifying_outcomes": (
                            arm_outcomes if "confirmed" in arm_primary_status else None
                        ),
                        "cost_per_outcome": (
                            round(arm_spend / arm_outcomes, 4) if arm_outcomes else None
                        ),
                        "primary_status": (
                            "confirmed"
                            if "confirmed" in arm_primary_status
                            else (
                                "pending"
                                if "pending" in arm_primary_status
                                else "unavailable"
                            )
                        ),
                        "secondary_rate_pct": (
                            round(arm_num / arm_den * 100, 4) if arm_den else None
                        ),
                        "secondary_status": (
                            "confirmed"
                            if arm_den
                            else (
                                "pending"
                                if "pending" in arm_secondary_status
                                else "unavailable"
                            )
                        ),
                    }
                )
            findings = []
            for ar in arm_results:
                findings.append(
                    f"{ar['arm_id']}: spend ${ar['spend_usd']:.2f}, qualifying outcomes {ar['qualifying_outcomes']}, cost/outcome {ar['cost_per_outcome'] if ar['cost_per_outcome'] is not None else 'unavailable'}, {sec_name} {ar['secondary_rate_pct'] if ar['secondary_rate_pct'] is not None else 'unavailable'}% ({ar['secondary_status']})"
                )
            changed_text = " ".join(
                x.get("changed_element") or "" for x in rows
            ).lower()
            fixed_text = " ".join(x.get("held_fixed") or "" for x in rows).lower()
            varied = []
            if "video" in changed_text and "text only" in changed_text:
                varied = ["video attachment versus text only"]
            else:
                for term in (
                    "opening scene",
                    "headline",
                    "copy",
                    "call to action",
                    "cta",
                    "image",
                    "video",
                    "offer",
                    "language",
                    "placement",
                    "audience",
                ):
                    if term in changed_text and term not in varied:
                        varied.append("CTA" if term == "cta" else term)
            held = []
            for term, label in [
                ("copy", "copy"),
                ("cta", "CTA"),
                ("call to action", "CTA"),
                ("offer", "offer"),
                ("audience", "audience"),
                ("placement", "placement"),
                ("date", "delivery dates"),
                ("spend", "spend"),
            ]:
                if term in fixed_text and label not in held:
                    held.append(label)
            if not varied:
                varied = ["recorded creative change"]
            if not held:
                held = ["see recorded arm design"]
            comps.append(
                {
                    "status": "analyzed",
                    "comparison_id": comp,
                    "arms": sorted({x.get("arm_id") for x in rows if x.get("arm_id")}),
                    "varied": varied,
                    "held_fixed": held,
                    "arm_results": arm_results,
                    "finding": (
                        " | ".join(findings)
                        if findings
                        else "Comparison arms are recorded, but linked outcome evidence is not yet sufficient to quantify the result."
                    ),
                }
            )
    if not comps:
        comps.append(
            {
                "status": "proposed",
                "comparison_id": None,
                "arms": [
                    "current eligible creative",
                    "one controlled creative variant",
                ],
                "varied": ["one creative element only"],
                "held_fixed": [
                    "eligible audience",
                    "placement",
                    "offer",
                    "budget split",
                    "measurement window",
                ],
                "decision_rule": f"Adopt the variant only if it improves {req.get('objective')} while meeting {sec_name} {operator} {sec_limit if sec_limit is not None else 'the client limit'} after the reporting window settles.",
            }
        )
    creative = []
    video_rows = [
        x
        for x in cache.get("video", [])
        if x.get("delivery_id") in dids
        and x.get("reported_on")
        and x["reported_on"][:10] <= cutoff
    ]
    if video_rows and ranked:
        top_ad = ranked[0]["ad"]["ad_id"]
        top_delivery_ids = {
            d["delivery_id"] for d in deliveries if d["ad_id"] == top_ad
        }
        segments = [x for x in video_rows if x.get("delivery_id") in top_delivery_ids]
        if segments:
            best = max(segments, key=lambda x: n(x.get("cta_clicks")) or 0)
            start = (n(best.get("segment_start_ms")) or 0) / 1000
            end = (n(best.get("segment_end_ms")) or 0) / 1000
            creative.append(
                {
                    "ad_variant_id": top_ad,
                    "element": "video segment / opening test",
                    "reference": f"{int(start//60):02d}:{int(start%60):02d}–{int(end//60):02d}:{int(end%60):02d}",
                    "proposed_change": "Test moving this higher-CTA-engagement segment into the opening while holding the remaining creative and placement constant.",
                    "reason": f"This segment recorded {best.get('cta_clicks')} CTA clicks; this is an engagement signal, not proof of a qualifying-outcome lift.",
                    "source_id": best.get("segment_report_id"),
                }
            )
    model_creative = (advisor or {}).get("creative_recommendation") or {}
    valid_ad = next(
        (a for a in ads if a["ad_id"] == model_creative.get("ad_variant_id")), None
    )
    if valid_ad and model_creative.get("proposed_change") and not creative:
        creative.append(
            {
                "ad_variant_id": valid_ad["ad_id"],
                "element": model_creative.get("element") or "creative element",
                "reference": model_creative.get("reference")
                or (valid_ad.get("ad_copy") or "")[:180],
                "proposed_change": model_creative["proposed_change"],
                "reason": model_creative.get("reason")
                or "Model interpretation of the supplied creative and performance evidence.",
                "source_id": valid_ad["ad_id"],
            }
        )
    elif ranked and not creative:
        ad = ranked[0]["ad"]
        copy = (ad.get("ad_copy") or "").strip()
        if copy:
            creative.append(
                {
                    "ad_variant_id": ad["ad_id"],
                    "element": "ad copy / headline",
                    "reference": copy[:180],
                    "proposed_change": "Test one clearer benefit-led opening while retaining the current offer and call to action.",
                    "reason": "A controlled copy test can improve the primary outcome without changing the audience or placement.",
                    "source_id": ad["ad_id"],
                }
            )
    evidence = [
        {
            "source_id": cid,
            "detail": f"Request budget ${budget:.2f}, decision cutoff {cutoff}, and metric constraints.",
        }
    ]
    evidence += [
        {
            "source_id": f"campaign_brief:{bp.name}",
            "detail": "Client campaign objectives, qualifying outcome and operating constraints.",
        }
        for bp in (DATA / "campaign_briefs").glob("*.md")
        if any(
            (a.get("brand") or "").strip().lower().replace(" ", "-")
            == bp.stem.lower().replace(" ", "-")
            for a in ads
        )
    ]
    evidence += [
        {
            "source_id": a["ad_id"],
            "detail": f"Campaign creative catalog entry; CTA: {a.get('cta') or 'not supplied'}; media: {a.get('media_path') or 'not supplied'}",
        }
        for a in ads
    ]
    evidence += [
        {
            "source_id": d["delivery_id"],
            "detail": f"Delivery {d['delivery_date']} in {d['scope_id']}; spend ${n(d.get('spend_usd')) or 0:.2f}; ad {d['ad_id']}",
        }
        for d in deliveries[:80]
    ]
    evidence += [
        {
            "source_id": s["scope_id"],
            "detail": f"Eligible scope in {s.get('region') or s.get('country') or 'specified market'}; maximum spend {s.get('max_spend_usd')}",
        }
        for s in eligible
    ]
    evidence += refs[:80]
    evidence += [
        {
            "source_id": x.get("comparison_id"),
            "detail": f"Completed A/B arm {x.get('arm_id')} linked to delivery {x.get('delivery_id')}",
        }
        for x in ab
    ]
    for x in cache["video"] if "video" in cache else []:
        if (
            x.get("delivery_id") in dids
            and x.get("reported_on")
            and x["reported_on"][:10] <= cutoff
        ):
            evidence.append(
                {
                    "source_id": x.get("segment_report_id"),
                    "detail": f"Video engagement segment {x.get('segment_start_ms')}–{x.get('segment_end_ms')} ms",
                }
            )
    for l in limits:
        evidence.append(
            {
                "source_id": l.get("limit_id"),
                "detail": f"Ad/scope spend cap {l.get('max_spend_usd')} effective {l.get('effective_on')}",
            }
        )
    if not allocations:
        rationale = "No spend is recommended because the available cutoff evidence does not establish a qualifying primary result and a compliant secondary metric within an eligible scope. Keep the budget unallocated until settled evidence or an approved cap supports a decision."
    else:
        rationale = f"Fund only eligible ad/scope combinations with confirmed {event} outcomes and a confirmed pass on {sec_name}. ${remaining:.2f} remains unallocated because the evidence and applicable caps do not support additional spend."
    if advisor and advisor.get("decision_insight"):
        rationale += " " + str(advisor["decision_insight"])[:500]
    return {
        "case_id": cid,
        "allocations_json": json.dumps(allocations, separators=(",", ":")),
        "unallocated_budget_usd": f"{remaining:.2f}",
        "decision_metrics_json": json.dumps(metrics, separators=(",", ":")),
        "creative_recommendations_json": json.dumps(creative, separators=(",", ":")),
        "comparisons_json": json.dumps(comps, separators=(",", ":")),
        "evidence_refs_json": json.dumps(evidence, separators=(",", ":")),
        "rationale": rationale,
    }


def load_cache():
    return {
        "scopes": table("scopes", "case_scopes"),
        "ads": table("ads", "ads"),
        "delivery": table("delivery", "delivery_report"),
        "outcomes": table("outcomes", "outcome_reports"),
        "secondary": table("secondary", "secondary_reports"),
        "limits": table("limits", "ad_limits"),
        "ab": table("ab", "ab_tests"),
        "video": table("video", "video_segment_metrics"),
    }


def generate_all(requests=None, output_path=None):
    requests = requests or load_requests()
    cache = load_cache()
    usage = ROOT / "code" / "evaluation" / "llm_usage.jsonl"
    errors = ROOT / "code" / "evaluation" / "llm_errors.log"
    for log in (usage, errors):
        if log.exists():
            log.unlink()
    rows = []
    for index, request in enumerate(requests, 1):
        rows.append(build_plan(request, cache))
        if index % 25 == 0:
            print(f"Processed {index}/{len(requests)} requests")
    path = Path(output_path) if output_path else ROOT / "output.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows, path
