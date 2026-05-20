$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$frontendPath = Join-Path $projectRoot "frontend"

Push-Location $frontendPath
npm install
Pop-Location

Write-Host "Frontend dependencies installed."
Write-Host "Next steps:"
Write-Host "1. Copy .env.example values into frontend/.env.local"
Write-Host "2. Run: npm run dev"
