#!/bin/bash
# SentinelAI Threat Hunter - System Restarter (Linux/Mac)

# Colors
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}  SentinelAI - Restarting System       ${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Stop existing processes
echo -e "${YELLOW}Stopping existing processes...${NC}"
bash "$SCRIPT_DIR/stop-system.sh"

sleep 2

# Start fresh
echo ""
echo -e "${YELLOW}Starting fresh instances...${NC}"
bash "$SCRIPT_DIR/start-system.sh"
