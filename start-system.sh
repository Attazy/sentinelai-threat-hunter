#!/bin/bash
# SentinelAI Threat Hunter - System Launcher (Linux/Mac)
# This script starts both backend and frontend automatically

echo "========================================"
echo "  SentinelAI Threat Hunter - Launcher  "
echo "========================================"
echo ""

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${YELLOW}[1/4] Checking Python virtual environment...${NC}"
VENV_PYTHON="$SCRIPT_DIR/../.venv/bin/python"
if [ ! -f "$VENV_PYTHON" ]; then
    echo -e "${RED}ERROR: Virtual environment not found!${NC}"
    echo -e "${RED}Run: python3 -m venv ../.venv && source ../.venv/bin/activate && pip install -r backend/requirements.txt${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python virtual environment found${NC}"

echo ""
echo -e "${YELLOW}[2/4] Checking Node.js...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}ERROR: Node.js not found!${NC}"
    echo -e "${RED}Install Node.js: https://nodejs.org${NC}"
    exit 1
fi
NODE_VERSION=$(node --version)
echo -e "${GREEN}✓ Node.js $NODE_VERSION detected${NC}"

echo ""
echo -e "${YELLOW}[3/4] Starting Backend Server...${NC}"
cd "$SCRIPT_DIR/backend"
gnome-terminal --title="SentinelAI Backend" -- bash -c "
    echo -e '${CYAN}Starting Backend API Server...${NC}'
    source $SCRIPT_DIR/../.venv/bin/activate
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    exec bash
" 2>/dev/null || \
xterm -title "SentinelAI Backend" -e "bash -c '
    echo -e \"${CYAN}Starting Backend API Server...${NC}\"
    source $SCRIPT_DIR/../.venv/bin/activate
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    exec bash
'" 2>/dev/null || \
konsole --title "SentinelAI Backend" -e bash -c "
    echo -e '${CYAN}Starting Backend API Server...${NC}'
    source $SCRIPT_DIR/../.venv/bin/activate
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    exec bash
" 2>/dev/null || \
echo -e "${YELLOW}⚠ Could not open terminal. Starting backend in background...${NC}" && \
(cd "$SCRIPT_DIR/backend" && source "$SCRIPT_DIR/../.venv/bin/activate" && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/sentinelai-backend.log 2>&1 &)

echo -e "${GREEN}✓ Backend server starting on http://localhost:8000${NC}"

sleep 3

echo ""
echo -e "${YELLOW}[4/4] Starting Frontend Server...${NC}"
cd "$SCRIPT_DIR/frontend"
gnome-terminal --title="SentinelAI Frontend" -- bash -c "
    echo -e '${CYAN}Starting Frontend Development Server...${NC}'
    npm run dev
    exec bash
" 2>/dev/null || \
xterm -title "SentinelAI Frontend" -e "bash -c '
    echo -e \"${CYAN}Starting Frontend Development Server...${NC}\"
    npm run dev
    exec bash
'" 2>/dev/null || \
konsole --title "SentinelAI Frontend" -e bash -c "
    echo -e '${CYAN}Starting Frontend Development Server...${NC}'
    npm run dev
    exec bash
" 2>/dev/null || \
echo -e "${YELLOW}⚠ Could not open terminal. Starting frontend in background...${NC}" && \
(cd "$SCRIPT_DIR/frontend" && npm run dev > /tmp/sentinelai-frontend.log 2>&1 &)

echo -e "${GREEN}✓ Frontend server starting on http://localhost:3000${NC}"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  System Started Successfully! 🚀      ${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${CYAN}Backend API:  http://localhost:8000${NC}"
echo -e "${CYAN}Frontend UI:  http://localhost:3000${NC}"
echo -e "${CYAN}API Docs:     http://localhost:8000/docs${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C in each terminal to stop servers${NC}"
echo ""

# Wait for servers to initialize
echo -e "${YELLOW}Waiting 10 seconds for servers to initialize...${NC}"
sleep 10

# Check server health
echo ""
echo -e "${YELLOW}Checking server health...${NC}"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend API is responsive${NC}"
else
    echo -e "${YELLOW}⚠ Backend might still be starting...${NC}"
fi

if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Frontend UI is responsive${NC}"
else
    echo -e "${YELLOW}⚠ Frontend might still be starting...${NC}"
fi

echo ""
echo -e "${GREEN}System is ready! Open http://localhost:3000 in your browser${NC}"
echo ""

# Try to open browser
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:3000 2>/dev/null &
elif command -v open &> /dev/null; then
    open http://localhost:3000 2>/dev/null &
fi
