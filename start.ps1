# AI Data Analyst Platform - PowerShell Start Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " AI Data Analyst Platform" -ForegroundColor Green
Write-Host " http://localhost:8501" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Run: python -m venv .venv" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

if (-not $env:VIRTUAL_ENV) {
    & .\.venv\Scripts\Activate.ps1
}

Write-Host "Starting on http://localhost:8501 ..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop" -ForegroundColor Cyan
Write-Host ""

streamlit run app.py --server.port 8501 --server.headless true
