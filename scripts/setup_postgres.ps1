param(
    [string]$DatabaseName = "agrovision",
    [string]$PostgresBin = "C:\Program Files\PostgreSQL\16\bin"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $PostgresBin)) {
    Write-Error "PostgreSQL bin folder not found at '$PostgresBin'. Update -PostgresBin to your install path."
}

$psql = Join-Path $PostgresBin "psql.exe"
$createdb = Join-Path $PostgresBin "createdb.exe"

Write-Host "Creating database '$DatabaseName' if it does not exist..."
& $createdb -U postgres $DatabaseName 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Database may already exist. Continuing."
}

$sql = @"
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;
"@

Write-Host "Enabling PostGIS and pgvector extensions..."
& $psql -U postgres -d $DatabaseName -c $sql

Write-Host "PostgreSQL setup complete for database '$DatabaseName'."
