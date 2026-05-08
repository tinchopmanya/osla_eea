$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RepoRoot

$Python = Join-Path $RepoRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    py -m venv .venv
}

$env:PYTHONPATH = $RepoRoot

& $Python -m pip install --upgrade pip
& $Python -m pip install -r requirements.txt
& $Python -m pytest
