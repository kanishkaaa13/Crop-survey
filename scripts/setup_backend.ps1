$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $projectRoot "backend"
$venvPath = Join-Path $projectRoot ".venv"

if (-not (Test-Path $venvPath)) {
    py -3.11 -m venv $venvPath
}

& "$venvPath\Scripts\python.exe" -m pip install --upgrade pip
& "$venvPath\Scripts\pip.exe" install -r "$backendPath\requirements.txt"

Copy-Item "$projectRoot\.env.example" "$backendPath\.env" -Force

Write-Host "Backend environment is ready."
Write-Host "Next steps:"
Write-Host "1. Update backend/.env with your PostgreSQL, Redis, and secret values."
Write-Host "2. Run: .\.venv\Scripts\python.exe -m alembic upgrade head"
Write-Host "3. Run: .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend"
