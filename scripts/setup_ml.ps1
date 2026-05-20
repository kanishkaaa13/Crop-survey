$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPath = Join-Path $projectRoot ".venv"
$backendPath = Join-Path $projectRoot "backend"

if (-not (Test-Path $venvPath)) {
    py -3.11 -m venv $venvPath
}

& "$venvPath\Scripts\python.exe" -m pip install --upgrade pip
& "$venvPath\Scripts\pip.exe" install -r "$backendPath\requirements.txt"
& "$venvPath\Scripts\pip.exe" install -r "$backendPath\requirements-ml.txt"

Set-Location $projectRoot
& "$venvPath\Scripts\python.exe" -m ai_models.yield_prediction.train_yield_model

Write-Host "ML dependencies installed and default yield model trained."
