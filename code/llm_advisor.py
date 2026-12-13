"""Optional semantic advisor using the same multi-provider fallback chain as Copilot."""

import json, re
from provider_router import chat


def advise(request, briefs, ads, metrics, comparisons):
    payload = {
        "task": "Interpret this marketing decision request and supplied evidence. Return one JSON object only.",
        "constraints": [
            "Never invent facts, measurements, media observations or dates.",
            "Use only supplied request, brief, ad catalog, metric records and comparison records.",
            "The local engine independently enforces eligibility, cutoff, settlement, spend caps and budget.",
            "Extract only explicitly stated ad-specific signed contribution per qualifying unit, mapped by exact ad ID.",
            "If no ad-specific unit value is stated, use an empty map.",
            "Do not treat click-through or CTA engagement as a qualifying outcome.",
            "Do not claim an A/B causal effect unless the supplied design isolates the changed element.",
        ],
        "schema": {
            "ad_unit_contribution_usd": {"ad_id": "number"},
            "objective_interpretation": "string",
            "creative_recommendation": {
                "ad_variant_id": "string or null",
                "element": "string",
                "proposed_change": "string",
                "reference": "string or null",
                "reason": "string",
            },
            "decision_insight": "string",
            "uncertainties": ["string"],
        },
        "request": request,
        "campaign_briefs": briefs,
        "ads": ads,
        "available_metrics": metrics,
        "comparison_records": comparisons,
    }
    messages = [
        {
            "role": "system",
            "content": "Return valid JSON only. Never add markdown fences.",
        },
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ]
    try:
        answer, _, _ = chat(messages, "{}", feature="agent_advisor")
        match = re.search(r"\{.*\}", answer, re.S)
        result = json.loads(match.group(0) if match else answer)
        return result if isinstance(result, dict) else None
    except Exception:
        return None
