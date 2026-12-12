# CampaignPilot AI — Multi-Provider Edition

CampaignPilot AI is a local marketing campaign decision workspace. The React dashboard talks to a FastAPI backend, which reads the supplied CSV/SQLite campaign evidence and keeps numerical constraints in the Python engine.

## AI provider routing (no paid calls by default)

The Copilot uses the provider order in `.env`:

`groq,openrouter,gemini,ollama`

Only providers with keys are attempted. When one returns a quota/rate-limit/server error, the router tries the next configured provider. If none works, the app returns a clearly-labelled local evidence summary. The router does not silently select a paid model: OpenRouter defaults to its `openrouter/free` route and can be changed in `.env`.

- **Groq:** OpenAI-compatible endpoint; default model `openai/gpt-oss-120b`. Check current model availability and free-tier limits in your Groq console.
- **OpenRouter:** defaults to `openrouter/free`. Free models have shared, changeable limits and may be unavailable at times. Do not assume unlimited use.
- **Gemini:** optional fallback; existing key/model can remain in `.env`.
- **Ollama:** optional local model, runs on your PC and uses no hosted API key. For 16 GB RAM without NVIDIA GPU, start with `qwen2.5:3b`; larger models may be slower or exceed available memory.
- **Local evidence fallback:** works without any provider. It summarizes matched cases and the deterministic engine plan; it is not an LLM and is labelled accordingly.

## Windows 11 setup

1. Extract the ZIP.
2. In PowerShell, enter the extracted folder.
3. Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force`.
4. Run ` .\setup_windows.ps1` (without the leading space).
5. Copy `.env.example` to `.env` if setup has not already done so.
6. Add one or more provider keys to `.env`:

```env
GROQ_API_KEY=your_groq_key
GROQ_MODEL=openai/gpt-oss-120b
OPENROUTER_API_KEY=your_openrouter_key
OPENROUTER_MODEL=openrouter/free
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.8-flash
CAMPAIGNPILOT_PROVIDER_ORDER=groq,openrouter,gemini,ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434/api
OLLAMA_MODEL=qwen2.5:3b
CAMPAIGNPILOT_SESSION_SECRET=replace-with-a-long-random-local-secret
```

7. Start backend in terminal 1: ` .\start_backend.ps1`
8. Start frontend in terminal 2: ` .\start_frontend.ps1`
9. Open http://127.0.0.1:5173.

Provider keys are optional and remain in your local `.env`; never upload `.env` to GitHub or share it. Groq and OpenRouter free tiers have quotas; automatic fallback improves availability but cannot guarantee unlimited free hosted inference.

## Optional Ollama local AI

Install Ollama for Windows from https://ollama.com/download/windows, then in PowerShell run:

```powershell
ollama pull qwen2.5:3b
```

Keep Ollama running. It will be tried after the hosted providers. The 3B model is a conservative starting point for a 16 GB RAM computer without a discrete NVIDIA GPU; CPU inference may be slower.

## API

- `GET /api/health`
- `GET /api/copilot/providers` (requires login; reports configured providers and model names, never keys)
- `POST /api/copilot/chat` (requires login; grounded retrieval + provider fallback)
- `POST /api/agent/run`

## Important limits

No hosted free API guarantees continuous unlimited service. Provider quotas, model availability and terms change. The local Python engine can still calculate evidence-based plans when hosted LLMs are unavailable, but general natural-language reasoning may be reduced in local-fallback mode.

The included challenge dataset is for local development. Verify all generated output and challenge submission requirements before submitting. Do not treat generated recommendations as automatic authorization to spend advertising budget.
