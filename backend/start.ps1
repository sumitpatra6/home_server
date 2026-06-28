# HomeStream — Start Server
# Run this from any location; it will cd to the backend folder automatically.

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

$uvicorn = Join-Path $scriptDir "..\\.venv\\Scripts\\uvicorn.exe"

if (-not (Test-Path $uvicorn)) {
    Write-Host "ERROR: uvicorn not found at $uvicorn" -ForegroundColor Red
    Write-Host "Run: d:\home_server\.venv\Scripts\pip install -r requirements.txt" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "  ==========================================" -ForegroundColor DarkCyan
Write-Host "    HomeStream — Home Media Server" -ForegroundColor Cyan
Write-Host "  ==========================================" -ForegroundColor DarkCyan
Write-Host ""
Write-Host "  Browse to: " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Green
Write-Host "  Press Ctrl+C to stop."
Write-Host ""

& $uvicorn main:app --host 0.0.0.0 --port 8000
