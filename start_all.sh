#!/bin/bash

# Start SEO Content Writing Employee - All Watchers
# This script starts all watchers and the orchestrator

set -e

echo "============================================================"
echo "SEO Content Writing Employee - Starting All Services"
echo "============================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Paths
VAULT_PATH="/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault"
PROJECT_PATH="/Users/arshah/Documents/GitHub/ai-seo-fte"

cd "$PROJECT_PATH"
source venv/bin/activate

echo -e "${BLUE}Checking prerequisites...${NC}"
echo ""

# Check qwen Code
if ! command -v qwen &> /dev/null; then
    echo -e "${RED}✗ qwen Code not found${NC}"
    echo "   Install with: npm install -g @anthropic/qwen-code"
    exit 1
fi
echo -e "${GREEN}✓ qwen Code: $(qwen --version)${NC}"

# Check Gmail token
if [ ! -f "token.json" ]; then
    echo -e "${YELLOW}⚠ Gmail not authenticated${NC}"
    echo "   Run: python auth_gmail.py"
    echo ""
fi

# Check vault
if [ ! -d "$VAULT_PATH" ]; then
    echo -e "${RED}✗ Vault not found${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Vault exists${NC}"

echo ""
echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}Starting Services${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# Function to start a service in background
start_service() {
    local name=$1
    local command=$2
    local log_file=$3
    
    echo -e "${YELLOW}Starting $name...${NC}"
    eval "$command" > "$log_file" 2>&1 &
    local pid=$!
    echo -e "${GREEN}✓ $name started (PID: $pid)${NC}"
    echo "   Log: $log_file"
    echo ""
}

# Start Gmail Watcher
start_service "Gmail Watcher" \
    "python src/gmail_watcher.py" \
    "logs/gmail_watcher.log"

# Wait a bit for Gmail to initialize
sleep 3

# Start Orchestrator
start_service "Orchestrator" \
    "python src/orchestrator.py" \
    "logs/orchestrator.log"

# Create logs directory if it doesn't exist
mkdir -p logs

echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}All Services Started!${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo "Running services:"
echo "  - Gmail Watcher (checking every 5 minutes)"
echo "  - Orchestrator (processing content ideas)"
echo ""
echo "To monitor logs:"
echo "  tail -f logs/orchestrator.log"
echo "  tail -f logs/gmail_watcher.log"
echo ""
echo "To stop services:"
echo "  pkill -f gmail_watcher.py"
echo "  pkill -f orchestrator.py"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. Send yourself a test email with subject:"
echo "   'Keyword research for AI SEO tools 2026'"
echo ""
echo "2. Check Obsidian vault for results:"
echo "   $VAULT_PATH"
echo ""
echo "3. Monitor the Dashboard.md for activity"
echo ""
echo "============================================================"
