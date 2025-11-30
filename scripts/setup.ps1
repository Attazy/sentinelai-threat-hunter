# Setup Script for SentinelAI
# Run this script to setup the project quickly

Write-Host "🛡️  SentinelAI Threat Hunter - Setup Script" -ForegroundColor Cyan
Write-Host "=========================================`n" -ForegroundColor Cyan

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "`nChecking Node.js..." -ForegroundColor Yellow
$nodeVersion = node --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Node.js found: $nodeVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# Setup Backend
Write-Host "`n📦 Setting up Backend..." -ForegroundColor Yellow
Set-Location backend

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv venv
}

Write-Host "Activating virtual environment..." -ForegroundColor Cyan
.\venv\Scripts\Activate.ps1

Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

Write-Host "✅ Backend setup complete!" -ForegroundColor Green

Set-Location ..

# Setup Frontend
Write-Host "`n📦 Setting up Frontend..." -ForegroundColor Yellow
Set-Location frontend

Write-Host "Installing Node dependencies..." -ForegroundColor Cyan
npm install

Write-Host "✅ Frontend setup complete!" -ForegroundColor Green

Set-Location ..

# Create .env file
if (-not (Test-Path "backend/.env")) {
    Write-Host "`n📝 Creating .env file..." -ForegroundColor Yellow
    Copy-Item "backend/.env.example" "backend/.env"
    Write-Host "✅ .env file created from template" -ForegroundColor Green
    Write-Host "💡 Edit backend/.env to configure your settings" -ForegroundColor Cyan
}

Write-Host "`n✨ Setup Complete!" -ForegroundColor Green
Write-Host "`nTo start the application:" -ForegroundColor Cyan
Write-Host "  1. Backend:  cd backend; python -m app.main" -ForegroundColor White
Write-Host "  2. Frontend: cd frontend; npm run dev" -ForegroundColor White
Write-Host "  3. Agent:    cd agents/windows; python agent.py" -ForegroundColor White
Write-Host "`nOr use Docker: cd docker; docker-compose up -d" -ForegroundColor Yellow
Write-Host "`n🌐 Dashboard will be at: http://localhost:3000" -ForegroundColor Cyan
Write-Host "📚 API Docs will be at: http://localhost:8000/api/docs`n" -ForegroundColor Cyan
