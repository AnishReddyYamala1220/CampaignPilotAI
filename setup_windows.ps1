$ErrorActionPreference = 'Stop'
if (-not (Test-Path '.venv')) { py -3.12 -m venv .venv }
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
if (-not (Test-Path '.env')) { Copy-Item '.env.example' '.env'; Write-Host 'Created .env. Add one or more optional provider keys (Groq, OpenRouter, Gemini); Ollama can run locally.' -ForegroundColor Yellow }
npm --prefix frontend install
Write-Host 'Setup complete. Start the backend and frontend using the commands in README.md.' -ForegroundColor Green
