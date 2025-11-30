# SentinelAI Threat Hunter - Auto Start Script
# This script automatically starts both backend and frontend servers

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  SentinelAI Threat Hunter - System Launcher  " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Refresh environment variables to get Node.js and npm in PATH
Write-Host "[1/5] Refreshing environment variables..." -ForegroundColor Yellow
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Check if Python virtual environment exists
$venvPath = Join-Path $scriptDir "..\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPath)) {
    Write-Host "[ERROR] Virtual environment not found at: $venvPath" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first!" -ForegroundColor Red
    exit 1
}

Write-Host "[2/5] Starting Backend Server..." -ForegroundColor Yellow
$backendDir = Join-Path $scriptDir "backend"

# Start backend in new PowerShell window
$backendScript = @"
Write-Host '================================================' -ForegroundColor Green
Write-Host '         BACKEND SERVER - FastAPI + ML         ' -ForegroundColor Green
Write-Host '================================================' -ForegroundColor Green
Write-Host ''
Write-Host 'API Running on: http://localhost:8000' -ForegroundColor Cyan
Write-Host 'API Docs: http://localhost:8000/docs' -ForegroundColor Cyan
Write-Host ''
Write-Host 'Press Ctrl+C to stop the server' -ForegroundColor Yellow
Write-Host ''
cd '$backendDir'
& '$venvPath' -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

Write-Host "   Backend server starting..." -ForegroundColor Green
Write-Host "   URL: http://localhost:8000" -ForegroundColor Cyan
Start-Sleep -Seconds 3

Write-Host "[3/5] Waiting for backend to be ready..." -ForegroundColor Yellow
$maxRetries = 10
$retryCount = 0
$backendReady = $false

while ($retryCount -lt $maxRetries -and -not $backendReady) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/" -TimeoutSec 2 -ErrorAction SilentlyContinue
        $backendReady = $true
        Write-Host "   Backend is ready!" -ForegroundColor Green
    } catch {
        $retryCount++
        Write-Host "   Waiting... ($retryCount/$maxRetries)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $backendReady) {
    Write-Host "[WARNING] Backend may not be fully ready yet, but continuing..." -ForegroundColor Yellow
}

Write-Host "[4/5] Starting Frontend Server..." -ForegroundColor Yellow
$frontendDir = Join-Path $scriptDir "frontend"

# Start frontend in new PowerShell window
$frontendScript = @"
Write-Host '================================================' -ForegroundColor Magenta
Write-Host '       FRONTEND SERVER - React + Vite         ' -ForegroundColor Magenta
Write-Host '================================================' -ForegroundColor Magenta
Write-Host ''
Write-Host 'Dashboard URL: http://localhost:3000' -ForegroundColor Cyan
Write-Host ''
Write-Host 'Press Ctrl+C to stop the server' -ForegroundColor Yellow
Write-Host ''
`$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
cd '$frontendDir'
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host "   Frontend server starting..." -ForegroundColor Green
Write-Host "   URL: http://localhost:3000" -ForegroundColor Cyan
Start-Sleep -Seconds 3

Write-Host "[5/5] System Launch Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "         SYSTEM STATUS: RUNNING" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend API:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs:     http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Dashboard:    http://localhost:3000" -ForegroundColor Yellow
Write-Host ""
Write-Host "Two PowerShell windows have been opened:" -ForegroundColor White
Write-Host "  1. Backend Server (FastAPI + ML Engine)" -ForegroundColor Gray
Write-Host "  2. Frontend Server (React Dashboard)" -ForegroundColor Gray
Write-Host ""
Write-Host "Opening dashboard in 3 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Try to open browser
try {
    Start-Process "http://localhost:3000"
    Write-Host "Dashboard opened in browser!" -ForegroundColor Green
} catch {
    Write-Host "Please open http://localhost:3000 manually in your browser" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "To stop the system, close both PowerShell windows or press Ctrl+C in each" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to close this launcher window..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
