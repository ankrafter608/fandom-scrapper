#!/usr/bin/env bash

# Fandom Perfection Launcher v2.0 (Linux/Nix/Arch)
# Colors for terminal
RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}==================================================${NC}"
echo -e "${CYAN}      FANDOM PERFECTION IS STARTING (Linux)      ${NC}"
echo -e "${CYAN}==================================================${NC}"

# 1. Cleanup processes on ports
echo -e "${YELLOW}[!] Cleaning up existing processes...${NC}"
fuser -k 1337/tcp 2>/dev/null
fuser -k 3000/tcp 2>/dev/null
fuser -k 3001/tcp 2>/dev/null

# 2. Deep clean Next.js cache
echo -e "${YELLOW}[!] Cleaning Next.js cache...${NC}"
rm -rf frontend/.next

# 3. Check for Python environment
if [ ! -d "backend/venv" ]; then
    echo -e "${RED}[!] Virtual environment not found. Please run:${NC}"
    echo "cd backend && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt"
    exit 1
fi

# 4. Launch Backend
echo -e "${GREEN}[1/2] Launching Backend...${NC}"
cd backend
./venv/bin/python3 server.py > /dev/null 2>&1 &
BACKEND_PID=$!
cd ..

# 5. Launch Browser after delay
(sleep 8 && xdg-open http://localhost:3000) &

# 6. Launch Frontend
echo -e "${GREEN}[2/2] Launching Frontend...${NC}"
echo -e "${CYAN}[INFO] Press Ctrl+C to stop both servers.${NC}"
cd frontend
npm run dev

# Cleanup on exit
kill $BACKEND_PID 2>/dev/null
