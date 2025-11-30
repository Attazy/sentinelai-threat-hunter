#!/bin/bash

echo "🛡️  SentinelAI Threat Hunter - Setup Script"
echo "========================================="
echo ""

# Check Python
echo "Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Python found: $PYTHON_VERSION"
else
    echo "❌ Python not found. Please install Python 3.11+"
    exit 1
fi

# Check Node.js
echo ""
echo "Checking Node.js..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo "✅ Node.js found: $NODE_VERSION"
else
    echo "❌ Node.js not found. Please install Node.js 18+"
    exit 1
fi

# Setup Backend
echo ""
echo "📦 Setting up Backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "✅ Backend setup complete!"

cd ..

# Setup Frontend
echo ""
echo "📦 Setting up Frontend..."
cd frontend

echo "Installing Node dependencies..."
npm install

echo "✅ Frontend setup complete!"

cd ..

# Create .env file
if [ ! -f "backend/.env" ]; then
    echo ""
    echo "📝 Creating .env file..."
    cp backend/.env.example backend/.env
    echo "✅ .env file created from template"
    echo "💡 Edit backend/.env to configure your settings"
fi

echo ""
echo "✨ Setup Complete!"
echo ""
echo "To start the application:"
echo "  1. Backend:  cd backend && python3 -m app.main"
echo "  2. Frontend: cd frontend && npm run dev"
echo "  3. Agent:    cd agents/linux && sudo python3 agent.py"
echo ""
echo "Or use Docker: cd docker && docker-compose up -d"
echo ""
echo "🌐 Dashboard will be at: http://localhost:3000"
echo "📚 API Docs will be at: http://localhost:8000/api/docs"
echo ""
