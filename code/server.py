"""CampaignPilot AI FastAPI backend for the dashboard."""

import os, sys, json, hmac, hashlib, base64, sqlite3, time, csv
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import load_requests, load_cache, build_plan, generate_all, DATA

load_dotenv(ROOT / ".env")
APP_DB = ROOT / "campaignpilot_app.sqlite"
SECRET = os.getenv(
    "CAMPAIGNPILOT_SESSION_SECRET", "local-campaignpilot-change-this-secret"
)
app = FastAPI(title="CampaignPilot AI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://YOUR-FRONTEND.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Credentials(BaseModel):
    name: Optional[str] = None
    email: str
    password: str = Field(min_length=8, max_length=128)


class RunRequest(BaseModel):
    case_id: Optional[str] = None
    all_cases: bool = False


class CopilotRequest(BaseModel):
    message: str = Field(min_length=2, max_length=4000)
    history: list[dict] = Field(default_factory=list)


def connect():
    c = sqlite3.connect(APP_DB)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with connect() as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,created_at TEXT NOT NULL)"
        )
        c.execute(
            "CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,summary TEXT)"
        )
        c.commit()


def hash_password(password):
    salt = os.urandom(16)
    return base64.urlsafe_b64encode(
        salt + hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    ).decode()


def check_password(password, stored):
    try:
        raw = base64.urlsafe_b64decode(stored)
        return hmac.compare_digest(
            hashlib.pbkdf2_hmac("sha256", password.encode(), raw[:16], 310000), raw[16:]
        )
    except Exception:
        return False


def token_for(uid, email):
    p = (
        base64.urlsafe_b64encode(
            json.dumps(
                {"uid": uid, "email": email, "exp": int(time.time()) + 604800}
            ).encode()
        )
        .decode()
        .rstrip("=")
    )
    s = (
        base64.urlsafe_b64encode(
            hmac.new(SECRET.encode(), p.encode(), hashlib.sha256).digest()
        )
        .decode()
        .rstrip("=")
    )
    return p + "." + s


def user_from(auth):
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(401, "Please sign in to continue.")
    try:
        p, s = auth[7:].split(".", 1)
        want = (
            base64.urlsafe_b64encode(
                hmac.new(SECRET.encode(), p.encode(), hashlib.sha256).digest()
            )
            .decode()
            .rstrip("=")
        )
        if not hmac.compare_digest(s, want):
            raise ValueError()
        data = json.loads(base64.urlsafe_b64decode(p + "=" * ((4 - len(p) % 4) % 4)))
        if data["exp"] < time.time():
            raise ValueError()
        with connect() as c:
            r = c.execute(
                "SELECT id,name,email,created_at FROM users WHERE id=?", (data["uid"],)
            ).fetchone()
        if not r:
            raise ValueError()
        return dict(r)
    except Exception:
        raise HTTPException(401, "Session expired. Please sign in again.")


def read_cell(r, k):
    try:
        return json.loads(r.get(k) or "[]")
    except:
        return []


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "dataset_ready": (DATA / "marketing_requests.csv").exists(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/auth/signup")
def signup(b: Credentials):
    email = b.email.strip().lower()
    if "@" not in email:
        raise HTTPException(400, "Enter a valid email address.")
    if not b.name or len(b.name.strip()) < 2:
        raise HTTPException(400, "Enter your name.")
    try:
        with connect() as c:
            cur = c.execute(
                "INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)",
                (
                    b.name.strip(),
                    email,
                    hash_password(b.password),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            c.commit()
            uid = cur.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(409, "An account with this email already exists.")
    return {
        "token": token_for(uid, email),
        "user": {"id": uid, "name": b.name.strip(), "email": email},
    }


@app.post("/api/auth/login")
def login(b: Credentials):
    with connect() as c:
        u = c.execute(
            "SELECT * FROM users WHERE email=?", (b.email.strip().lower(),)
        ).fetchone()
    if not u or not check_password(b.password, u["password_hash"]):
        raise HTTPException(401, "Incorrect email or password.")
    return {
        "token": token_for(u["id"], u["email"]),
        "user": {"id": u["id"], "name": u["name"], "email": u["email"]},
    }


@app.get("/api/auth/me")
def me(authorization: Optional[str] = Header(None)):
    return {"user": user_from(authorization)}


@app.get("/api/dashboard")
def dashboard(authorization: Optional[str] = Header(None)):
    u = user_from(authorization)
    req = load_requests()
    cache = load_cache()
    out = ROOT / "output.csv"
    generated = alloc = unalloc = 0
    if out.exists():
        with out.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
            generated = len(rows)
            for r in rows:
                try:
                    unalloc += float(r["unallocated_budget_usd"] or 0)
                    alloc += sum(
                        float(x.get("allocation_usd") or 0)
                        for x in json.loads(r["allocations_json"] or "[]")
                    )
                except:
                    pass
    return {
        "user": u,
        "stats": {
            "campaigns": len({r["campaign_id"] for r in req}),
            "requests": len(req),
            "generated_cases": generated,
            "budget_under_review": round(
                sum(float(r.get("budget_usd") or 0) for r in req), 2
            ),
            "allocated_budget": round(alloc, 2),
            "unallocated_budget": round(unalloc, 2),
            "evidence_sources": sum(len(v) for v in cache.values()),
        },
        "campaigns": sorted({r["campaign_id"] for r in req}),
    }


@app.get("/api/cases")
def cases(
    q: str = "", campaign_id: str = "", authorization: Optional[str] = Header(None)
):
    user_from(authorization)
    req = load_requests()
    output = {}
    p = ROOT / "output.csv"
    if p.exists():
        with p.open(encoding="utf-8-sig", newline="") as f:
            output = {r["case_id"]: r for r in csv.DictReader(f)}
    result = []
    for r in req:
        if (
            q
            and q.lower()
            not in (
                r["case_id"] + " " + r["campaign_id"] + " " + r.get("question", "")
            ).lower()
        ):
            continue
        if campaign_id and r["campaign_id"] != campaign_id:
            continue
        o = output.get(r["case_id"])
        a = read_cell(o, "allocations_json") if o else []
        result.append(
            {
                "case_id": r["case_id"],
                "campaign_id": r["campaign_id"],
                "question": r.get("question", ""),
                "as_of": r["as_of"],
                "budget_usd": float(r.get("budget_usd") or 0),
                "objective": r.get("objective"),
                "status": "generated" if o else "not_run",
                "allocated_usd": round(
                    sum(float(x.get("allocation_usd") or 0) for x in a), 2
                ),
                "unallocated_usd": float(o["unallocated_budget_usd"]) if o else None,
            }
        )
    return {"cases": result, "total": len(result)}


@app.get("/api/cases/{case_id}")
def case_detail(case_id: str, authorization: Optional[str] = Header(None)):
    user_from(authorization)
    req = next((r for r in load_requests() if r["case_id"] == case_id), None)
    if not req:
        raise HTTPException(404, "Case not found.")
    cache = load_cache()
    plan = build_plan(req, cache)
    return {
        "request": req,
        "plan": {
            k: (json.loads(v) if k.endswith("_json") else v) for k, v in plan.items()
        },
        "evidence": {
            "scopes": [x for x in cache["scopes"] if x["case_id"] == case_id],
            "ads": [
                x
                for x in cache["ads"]
                if x["campaign_id"] == req["campaign_id"]
                and x.get("ad_source") == "campaign"
            ],
        },
    }


@app.post("/api/agent/run")
def run_agent(b: RunRequest, authorization: Optional[str] = Header(None)):
    user_from(authorization)
    requests = load_requests()
    if b.case_id:
        req = next((r for r in requests if r["case_id"] == b.case_id), None)
        if not req:
            raise HTTPException(404, "Case not found.")
        rows = [build_plan(req, load_cache())]
        p = ROOT / "output.csv"
        existing = {}
        if p.exists():
            with p.open(encoding="utf-8-sig", newline="") as f:
                existing = {r["case_id"]: r for r in csv.DictReader(f)}
        existing[req["case_id"]] = rows[0]
        from agent import OUTPUT_FIELDS

        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(existing.values())
    else:
        rows, p = generate_all(requests)
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.executemany(
            "INSERT INTO runs(case_id,status,created_at,summary) VALUES(?,?,?,?)",
            [
                (r["case_id"], "completed", now, "Evidence-grounded plan generated")
                for r in rows
            ],
        )
        c.commit()
    return {
        "status": "completed",
        "cases_processed": len(rows),
        "output_file": p.name,
        "message": f"Generated {len(rows)} campaign plans. Run the evaluator and review evidence before submission.",
    }


@app.get("/api/copilot/providers")
def copilot_providers(authorization: Optional[str] = Header(None)):
    user_from(authorization)
    from provider_router import provider_status

    return provider_status()


@app.post("/api/copilot/chat")
def copilot_chat(b: CopilotRequest, authorization: Optional[str] = Header(None)):
    user_from(authorization)
    try:
        import re
        from provider_router import chat as provider_chat

        requests = load_requests()
        sample_requests = load_requests("sample_marketing_requests.csv")
        all_requests = requests + sample_requests
        cache = load_cache()
        query = b.message.lower()
        tokens = [t for t in re.findall(r"[a-z0-9_]+", query) if len(t) > 2]
        ads = cache["ads"]
        campaign_brands = {}
        for ad in ads:
            campaign_brands.setdefault(ad.get("campaign_id"), set()).add(
                (ad.get("brand") or "").lower()
            )
        ranked = []
        for req in all_requests:
            hay = (
                " ".join(
                    [
                        req.get("case_id", ""),
                        req.get("campaign_id", ""),
                        req.get("question", ""),
                    ]
                )
                + " "
                + " ".join(campaign_brands.get(req.get("campaign_id"), set()))
            )
            score = sum(
                2 if t in req.get("case_id", "").lower() else 1
                for t in tokens
                if t in hay.lower()
            )
            if score:
                ranked.append((score, req))
        ranked.sort(key=lambda x: (-x[0], x[1].get("case_id", "")))
        exact_case = re.search(r"\bcase[_-]\d+\b", query)
        exact_match = next(
            (
                r
                for r in all_requests
                if exact_case
                and r.get("case_id", "").lower()
                == exact_case.group(0).replace("-", "_").lower()
            ),
            None,
        )
        selected = [exact_match] if exact_match else [r for _, r in ranked[:4]]
        context_cases = []
        source_ids = set()
        for req in selected:
            plan = build_plan(req, cache)
            camp_ads = [
                a
                for a in ads
                if a.get("campaign_id") == req.get("campaign_id")
                and a.get("ad_source") == "campaign"
            ]
            brand = (camp_ads[0].get("brand") if camp_ads else "") or ""
            brief_path = next(
                (
                    x
                    for x in (DATA / "campaign_briefs").glob("*.md")
                    if x.stem.lower().replace("-", " ")
                    == brand.lower().replace("-", " ")
                ),
                None,
            )
            brief = brief_path.read_text(encoding="utf-8")[:7000] if brief_path else ""
            source_ids.add(req["case_id"])
            plan_data = {
                k: (json.loads(v) if k.endswith("_json") else v)
                for k, v in plan.items()
            }
            for x in plan_data.get("evidence_refs_json", []):
                if x.get("source_id"):
                    source_ids.add(x["source_id"])
            context_cases.append(
                {
                    "request": req,
                    "current_engine_plan": plan_data,
                    "campaign_brief": brief,
                    "campaign_ads": [
                        {
                            "ad_id": a.get("ad_id"),
                            "brand": a.get("brand"),
                            "ad_copy": a.get("ad_copy"),
                            "cta": a.get("cta"),
                            "media_path": a.get("media_path"),
                        }
                        for a in camp_ads[:12]
                    ],
                }
            )
        system = "You are CampaignPilot AI, a specialised marketing campaign decision copilot. Answer using only supplied CampaignPilot challenge data. Never invent performance values, spend limits, dates, outcomes, ad contents, or evidence. Respect as_of cutoffs and distinguish confirmed, pending, and unavailable data. Treat engine plans as preliminary recommendations, not ground truth. Explain evidence gaps. Do not claim to execute a run or change budgets."
        payload = {
            "system_instructions": system,
            "user_question": b.message,
            "dataset_summary": {
                "scored_requests": len(requests),
                "sample_requests": len(sample_requests),
                "campaigns": len({r.get("campaign_id") for r in requests}),
            },
            "relevant_campaign_context": context_cases,
            "conversation_history": b.history[-8:],
        }
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ]
        if b.history:
            history = []
            for h in b.history[-8:]:
                role = h.get("role")
                content = h.get("content") or h.get("text")
                if role in ("user", "assistant") and isinstance(content, str):
                    history.append({"role": role, "content": content[:4000]})
            messages = messages[:1] + history + messages[1:]
        if context_cases:
            lines = ["## Local campaign evidence summary"]
            for item in context_cases:
                r = item["request"]
                p = item["current_engine_plan"]
                alloc = p.get("allocations_json", [])
                lines += [
                    f"### {r['case_id']} — {r.get('campaign_id')} (as of {r.get('as_of')})",
                    f"Question: {r.get('question')}",
                    f"Budget: ${float(r.get('budget_usd') or 0):,.2f}",
                    f"Preliminary local plan: {len(alloc)} allocation(s), ${float(p.get('unallocated_budget_usd') or 0):,.2f} unallocated.",
                    f"Rationale: {p.get('rationale','No rationale available.')}",
                    f"Evidence references: {', '.join(x for x in sorted(source_ids) if x)[:700]}",
                ]
            fallback = "\n".join(lines)
        else:
            fallback = "I could not match your question to a specific case in the local 500-request dataset. Please include a case ID (for example, case_01), campaign name, or campaign ID so I can retrieve the correct records."
        answer, model, provider = provider_chat(messages, fallback)
        return {
            "answer": answer,
            "cases": [r["case_id"] for r in selected],
            "sources": sorted(source_ids)[:40],
            "model": model,
            "provider": provider,
        }
    except Exception as exc:
        raise HTTPException(502, f"Copilot request failed: {type(exc).__name__}: {exc}")


@app.get("/api/runs")
def runs(authorization: Optional[str] = Header(None)):
    user_from(authorization)
    with connect() as c:
        r = [dict(x) for x in c.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 30")]
    return {"runs": r}


@app.get("/api/output/download")
def download(authorization: Optional[str] = Header(None)):
    user_from(authorization)
    p = ROOT / "output.csv"
    if not p.exists():
        raise HTTPException(404, "Run the agent first.")
    return FileResponse(p, filename="output.csv", media_type="text/csv")


@app.get("/api/briefs")
def briefs(authorization: Optional[str] = Header(None)):
    user_from(authorization)
    return {
        "briefs": [
            {"name": p.stem, "content": p.read_text(encoding="utf-8")}
            for p in sorted((DATA / "campaign_briefs").glob("*.md"))
        ]
    }


@app.get("/api/media")
def media_assets(authorization: Optional[str] = Header(None)):
    user_from(authorization)
    items = []
    media_root = DATA / "media"
    for p in sorted(media_root.rglob("*")):
        if p.is_file() and p.suffix.lower() in (
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".mp4",
            ".mov",
        ):
            rel = p.relative_to(media_root).as_posix()
            items.append(
                {
                    "name": p.name,
                    "campaign": p.parent.name,
                    "type": (
                        "video" if p.suffix.lower() in (".mp4", ".mov") else "image"
                    ),
                    "url": "/media/" + rel,
                    "size_bytes": p.stat().st_size,
                }
            )
    return {"assets": items, "total": len(items)}


@app.get("/api/analytics")
def analytics(authorization: Optional[str] = Header(None)):
    user_from(authorization)
    req = load_requests()
    budgets = {}
    for r in req:
        budgets[r["campaign_id"]] = budgets.get(r["campaign_id"], 0) + float(
            r.get("budget_usd") or 0
        )
    return {
        "campaign_budgets": [
            {"campaign": k, "budget": round(v, 2)}
            for k, v in sorted(budgets.items(), key=lambda x: -x[1])
        ],
        "monthly_cases": len(req),
    }


FRONT = ROOT / "frontend" / "dist"
if (DATA / "media").exists():
    app.mount("/media", StaticFiles(directory=DATA / "media"), name="media")
if FRONT.exists():
    app.mount("/", StaticFiles(directory=FRONT, html=True), name="frontend")
