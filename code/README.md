# CampaignPilot AI — Solution Guide

## Architecture

- `main.py` / `agent.py`: evidence retrieval, cutoff filtering, reporting status, constraint checks, allocation and CSV generation.
- `llm_advisor.py`: Gemini semantic interpretation of request language, commercial terms and creative context. Provider token usage is recorded only when Gemini returns usage metadata.
- `evaluation/main.py`: output schema, row coverage, scope eligibility and budget reconciliation checks.
- `main.py` at repository root's `code/` folder is the CLI entry point; the FastAPI app in `code/server.py` is served as `uvicorn code.server:app` only when using the dashboard. For CLI generation run `python code/main.py`.

## Reproduce

1. Install Python 3.12 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt` (when extracted into the repository root; otherwise use the manifest at the staged package root).
4. Copy `.env.example` to `.env` and set `GEMINI_API_KEY` and `GEMINI_MODEL`.
5. Run `python code/main.py` from the repository root.
6. Run `python code/evaluation/main.py`.

The engine uses local evidence and constraints as the source of truth. Gemini interprets natural-language commercial terms and creative context; it cannot override the local eligibility, as-of, settlement, spend-cap or budget checks. If Gemini is unavailable, the system records the failure and conservatively leaves decisions that require semantic interpretation unsupported. Review `evaluation/llm_errors.log` and `evaluation/usage_report.md` after a full run.

## Dashboard

The complete development ZIP includes the React/Vite dashboard source. The submission `code.zip` focuses on the runnable agent and evaluator; the dashboard is run from the full project package using `frontend/README.md`.

## Limitations to review before submission

This is a working development package, not a guarantee of a winning score. A structural evaluator cannot prove causal A/B conclusions, correct creative interpretation, or strategy quality. Review all case-level findings and verify the generated output against the challenge's sample plans and full problem statement. The challenge's authentic coding-agent session export and transcript must be added separately; this project does not fabricate them.
