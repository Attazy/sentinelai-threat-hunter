# SentinelAI Threat Hunter - Restart System Script
# This script restarts both backend and frontend servers

Write-Host "================================================" -ForegroundColor Yellow
Write-Host "  SentinelAI Threat Hunter - System Restart   " -ForegroundColor Yellow
Write-Host "================================================" -ForegroundColor Yellow
Write-Host ""

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Stop existing processes
Write-Host "[1/2] Stopping existing processes..." -ForegroundColor Yellow
& (Join-Path $scriptDir "stop-system.ps1")

Write-Host ""
Write-Host "[2/2] Starting system..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

# Start system
& (Join-Path $scriptDir "start-system.ps1")
