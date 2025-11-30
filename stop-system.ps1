# SentinelAI Threat Hunter - Stop System Script
# This script stops all backend and frontend processes

Write-Host "================================================" -ForegroundColor Red
Write-Host "  SentinelAI Threat Hunter - System Stopper   " -ForegroundColor Red
Write-Host "================================================" -ForegroundColor Red
Write-Host ""

Write-Host "Stopping all backend processes (uvicorn)..." -ForegroundColor Yellow
$uvicornProcesses = Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {
    $_.CommandLine -like "*uvicorn*" -or $_.MainWindowTitle -like "*BACKEND*"
}

if ($uvicornProcesses) {
    $uvicornProcesses | ForEach-Object {
        Write-Host "  Stopping PID: $($_.Id)" -ForegroundColor Gray
        Stop-Process -Id $_.Id -Force
    }
    Write-Host "Backend processes stopped!" -ForegroundColor Green
} else {
    Write-Host "No backend processes found" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Stopping all frontend processes (node/vite)..." -ForegroundColor Yellow
$nodeProcesses = Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object {
    $_.CommandLine -like "*vite*" -or $_.MainWindowTitle -like "*FRONTEND*"
}

if ($nodeProcesses) {
    $nodeProcesses | ForEach-Object {
        Write-Host "  Stopping PID: $($_.Id)" -ForegroundColor Gray
        Stop-Process -Id $_.Id -Force
    }
    Write-Host "Frontend processes stopped!" -ForegroundColor Green
} else {
    Write-Host "No frontend processes found" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Checking ports..." -ForegroundColor Yellow

# Kill any process using port 8000 (backend)
$port8000 = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($port8000) {
    $port8000 | ForEach-Object {
        $pid = $_.OwningProcess
        Write-Host "  Killing process on port 8000 (PID: $pid)" -ForegroundColor Gray
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
}

# Kill any process using port 3000 (frontend)
$port3000 = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue
if ($port3000) {
    $port3000 | ForEach-Object {
        $pid = $_.OwningProcess
        Write-Host "  Killing process on port 3000 (PID: $pid)" -ForegroundColor Gray
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "         ALL SYSTEMS STOPPED" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
