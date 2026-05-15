# DriftGuardAI Backend Startup Script
# This script activates the virtual environment and starts the server

Write-Host "Starting DriftGuardAI Backend Server..." -ForegroundColor Green
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Check if activation was successful
if ($LASTEXITCODE -eq 0) {
    Write-Host "Virtual environment activated successfully!" -ForegroundColor Green
} else {
    Write-Host "Failed to activate virtual environment. Make sure it exists." -ForegroundColor Red
    Write-Host "Run: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Starting Uvicorn server on http://0.0.0.0:5000..." -ForegroundColor Yellow
Write-Host ""

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
