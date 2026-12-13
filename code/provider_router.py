"""Multi-provider chat router with free-tier fallbacks and a local evidence-only fallback."""

import os, json, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
USAGE = ROOT / "code" / "evaluation" / "llm_usage.jsonl"


class ProviderError(Exception):
    pass


def _log(provider, model, usage=None, feature="copilot_chat"):
    USAGE.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "provider": provider,
        "model": model,
        "feature": feature,
        "input_tokens": (usage or {}).get("prompt_tokens")
        or (usage or {}).get("prompt_token_count"),
        "output_tokens": (usage or {}).get("completion_tokens")
        or (usage or {}).get("candidates_token_count"),
        "total_tokens": (usage or {}).get("total_tokens")
        or (usage or {}).get("total_token_count"),
    }
    with USAGE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def _openai_compatible(base_url, key, model, messages, provider):
    payload = json.dumps(
        {"model": model, "messages": messages, "temperature": 0.2, "max_tokens": 1200}
    ).encode()
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=payload,
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5173",
            "X-Title": "CampaignPilot AI",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=75) as res:
            data = json.loads(res.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:1000]
        raise ProviderError(f"{provider} HTTP {e.code}: {detail}")
    except Exception as e:
        raise ProviderError(f"{provider}: {e}")
    answer = ((data.get("choices") or [{}])[0].get("message") or {}).get("content")
    if isinstance(answer, list):
        answer = "\n".join(x.get("text", "") for x in answer if isinstance(x, dict))
    if not answer:
        raise ProviderError(f"{provider} returned an empty response")
    _log(provider, data.get("model", model), data.get("usage"))
    return answer.strip(), data.get("model", model), provider


def _gemini(messages):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise ProviderError("Gemini key not configured")
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)
        model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        prompt = "\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in messages)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )
        answer = (response.text or "").strip()
        if not answer:
            raise ProviderError("Gemini returned an empty response")
        usage = getattr(response, "usage_metadata", None)
        _log(
            "Google Gemini",
            model,
            {
                "prompt_token_count": getattr(usage, "prompt_token_count", None),
                "candidates_token_count": getattr(
                    usage, "candidates_token_count", None
                ),
                "total_token_count": getattr(usage, "total_token_count", None),
            },
        )
        return answer, model, "Google Gemini"
    except ProviderError:
        raise
    except Exception as e:
        raise ProviderError(f"Gemini: {e}")


def _ollama(messages):
    base = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/api").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    payload = json.dumps(
        {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.2},
        }
    ).encode()
    req = urllib.request.Request(
        base + "/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as res:
            data = json.loads(res.read().decode())
    except Exception as e:
        raise ProviderError(f"Ollama: {e}")
    answer = (data.get("message") or {}).get("content", "").strip()
    if not answer:
        raise ProviderError("Ollama returned an empty response")
    _log(
        "Ollama (local)",
        model,
        {
            "prompt_tokens": data.get("prompt_eval_count"),
            "completion_tokens": data.get("eval_count"),
        },
    )
    return answer, model, "Ollama (local)"


def chat(messages, deterministic_fallback, feature="copilot_chat"):
    """Try configured providers in order; never silently use a paid model."""
    order = [
        x.strip().lower()
        for x in os.getenv(
            "CAMPAIGNPILOT_PROVIDER_ORDER", "groq,openrouter,gemini,ollama"
        ).split(",")
        if x.strip()
    ]
    errors = []
    for provider in order:
        try:
            if provider == "groq":
                key = os.getenv("GROQ_API_KEY", "").strip()
                if not key:
                    continue
                return _openai_compatible(
                    "https://api.groq.com/openai/v1",
                    key,
                    os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                    messages,
                    "Groq",
                )
            if provider == "openrouter":
                key = os.getenv("OPENROUTER_API_KEY", "").strip()
                if not key:
                    continue
                return _openai_compatible(
                    "https://openrouter.ai/api/v1",
                    key,
                    os.getenv("OPENROUTER_MODEL", "openrouter/free"),
                    messages,
                    "OpenRouter free router",
                )
            if provider == "gemini":
                if not os.getenv("GEMINI_API_KEY", "").strip():
                    continue
                return _gemini(messages)
            if provider == "ollama":
                return _ollama(messages)
        except Exception as e:
            errors.append(f"{provider}: {e}")
    _log("Local evidence fallback", "deterministic-context-v1", None, feature)
    suffix = (
        "\n\nAI providers are currently unavailable or not configured. This response was generated by the local evidence fallback; it does not claim additional LLM reasoning."
        if errors
        else "\n\nThis response was generated by the local evidence fallback; configure a provider for natural-language reasoning."
    )
    return (
        deterministic_fallback + suffix,
        "deterministic-context-v1",
        "Local evidence fallback",
    )


def provider_status():
    return {
        "provider_order": os.getenv(
            "CAMPAIGNPILOT_PROVIDER_ORDER", "groq,openrouter,gemini,ollama"
        ).split(","),
        "configured": {
            "groq": bool(os.getenv("GROQ_API_KEY")),
            "openrouter": bool(os.getenv("OPENROUTER_API_KEY")),
            "gemini": bool(os.getenv("GEMINI_API_KEY")),
            "ollama": True,
        },
        "models": {
            "groq": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            "openrouter": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
            "gemini": os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            "ollama": os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        },
    }
