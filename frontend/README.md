# CampaignPilot AI Dashboard

From the repository root:

```powershell
python -m pip install -r requirements.txt
npm --prefix frontend install
python -m uvicorn code.server:app --reload --host 127.0.0.1 --port 8000
```

In a second PowerShell terminal:

```powershell
npm --prefix frontend run dev
```

Open `http://127.0.0.1:5173`. Create a local account on the signup screen. The dashboard talks to the local FastAPI service and the supplied challenge dataset.

For a production static build, run `npm --prefix frontend run build`. The FastAPI app serves `frontend/dist` when it exists.

This is a local competition workspace, not a hardened public SaaS deployment. Use HTTPS, a production identity provider, secure cookie sessions, rate limiting, CSRF protections and a managed database before exposing it publicly.


## AI Marketing Copilot

After signing in, open **AI Copilot** in the left navigation. Type a natural-language marketing question and press Enter or Send. The frontend calls `POST /api/copilot/chat`; the FastAPI backend retrieves matching local campaign evidence and uses the Gemini model configured in the root `.env`. Restart the backend after changing `.env`.

Example: `Analyze Starbucks case_01 and explain the budget decision.`

The assistant is scoped to the supplied campaign dataset. It does not execute external advertising actions or approve spend.
