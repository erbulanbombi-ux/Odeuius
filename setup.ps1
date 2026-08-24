$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = Get-Command py -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command python -ErrorAction SilentlyContinue
}
if (-not $python) {
    throw "Python 3.11 or newer is required."
}

& $python.Source -c "import sys; raise SystemExit('Python 3.11 or newer is required' if sys.version_info < (3, 11) else 0)"
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    & $python.Source -m venv .venv
}

& .venv\Scripts\python.exe -m pip install --upgrade pip
& .venv\Scripts\python.exe -m pip install --editable .
if (Test-Path "my-hermes-agent\requirements.txt") {
    & .venv\Scripts\python.exe -m pip install -r my-hermes-agent\requirements.txt
}

if (-not (Test-Path ".env")) {
    @"
# Required: an OpenAI-compatible API key.
ODEUIUS_API_KEY=
ODEUIUS_MODEL=gpt-4o-mini
# ODEUIUS_BASE_URL=https://api.openai.com/v1
"@ | Set-Content -Encoding utf8 .env
    Write-Host "Created .env. Add your API key before starting the agent."
}

Write-Host "Setup complete. Run: .venv\Scripts\python.exe run_agent.py"
