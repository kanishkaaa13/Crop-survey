$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$backendPath = Join-Path $projectRoot "backend"

if (-not (Test-Path $venvPython)) {
    Write-Error "Virtual environment not found. Run .\scripts\setup_ml.ps1 first."
}

Set-Location $projectRoot
& $venvPython -m celery -A app.workers.celery_app:celery_app worker `
    --workdir $backendPath `
    --pool solo `
    --concurrency 1 `
    --loglevel INFO `
    --queues agrovision.default,agrovision.analysis,agrovision.photogrammetry,agrovision.ml
