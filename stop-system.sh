#!/bin/bash
# SentinelAI Threat Hunter - System Stopper (Linux/Mac)
# This script stops all backend and frontend processes

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${RED}========================================${NC}"
echo -e "${RED}  SentinelAI - Stopping All Servers    ${NC}"
echo -e "${RED}========================================${NC}"
echo ""

# Kill uvicorn (backend)
echo -e "${YELLOW}Stopping Backend API...${NC}"
UVICORN_PIDS=$(pgrep -f "uvicorn.*app.main:app")
if [ -n "$UVICORN_PIDS" ]; then
    echo "$UVICORN_PIDS" | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✓ Backend stopped (PIDs: $UVICORN_PIDS)${NC}"
else
    echo -e "${GREEN}✓ No backend processes found${NC}"
fi

# Kill vite (frontend)
echo -e "${YELLOW}Stopping Frontend...${NC}"
VITE_PIDS=$(pgrep -f "vite")
if [ -n "$VITE_PIDS" ]; then
    echo "$VITE_PIDS" | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✓ Frontend stopped (PIDs: $VITE_PIDS)${NC}"
else
    echo -e "${GREEN}✓ No frontend processes found${NC}"
fi

# Kill any remaining node processes running on port 3000
NODE_PID=$(lsof -ti:3000 2>/dev/null)
if [ -n "$NODE_PID" ]; then
    kill -9 $NODE_PID 2>/dev/null
    echo -e "${GREEN}✓ Killed process on port 3000${NC}"
fi

# Kill any remaining python processes on port 8000
PYTHON_PID=$(lsof -ti:8000 2>/dev/null)
if [ -n "$PYTHON_PID" ]; then
    kill -9 $PYTHON_PID 2>/dev/null
    echo -e "${GREEN}✓ Killed process on port 8000${NC}"
fi

echo ""
echo -e "${GREEN}All servers stopped! ✓${NC}"
echo ""
