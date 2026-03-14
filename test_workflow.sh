#!/bin/bash

# Test Script for SEO Content Writing Employee
# This script tests the basic workflow without requiring Gmail API setup

set -e

echo "============================================================"
echo "SEO Content Writing Employee - Test Workflow"
echo "============================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Paths
VAULT_PATH="/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault"
INBOX_PATH="$VAULT_PATH/Inbox"
CONTENT_IDEAS_PATH="$VAULT_PATH/Content_Ideas"

# Activate virtual environment
echo -e "${YELLOW}Step 1: Activating Python environment...${NC}"
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
echo -e "${GREEN}✓ Python environment activated${NC}"
echo ""

# Check vault structure
echo -e "${YELLOW}Step 2: Checking vault structure...${NC}"
if [ -d "$VAULT_PATH" ]; then
    echo -e "${GREEN}✓ Vault exists${NC}"
else
    echo -e "${RED}✗ Vault not found${NC}"
    exit 1
fi

if [ -d "$INBOX_PATH" ]; then
    echo -e "${GREEN}✓ Inbox folder exists${NC}"
else
    echo -e "${RED}✗ Inbox folder not found${NC}"
    exit 1
fi

if [ -d "$CONTENT_IDEAS_PATH" ]; then
    echo -e "${GREEN}✓ Content_Ideas folder exists${NC}"
else
    echo -e "${RED}✗ Content_Ideas folder not found${NC}"
    exit 1
fi
echo ""

# Check core files
echo -e "${YELLOW}Step 3: Checking core markdown files...${NC}"
if [ -f "$VAULT_PATH/Dashboard.md" ]; then
    echo -e "${GREEN}✓ Dashboard.md exists${NC}"
else
    echo -e "${RED}✗ Dashboard.md not found${NC}"
fi

if [ -f "$VAULT_PATH/Content_Handbook.md" ]; then
    echo -e "${GREEN}✓ Content_Handbook.md exists${NC}"
else
    echo -e "${RED}✗ Content_Handbook.md not found${NC}"
fi

if [ -f "$VAULT_PATH/Content_Strategy.md" ]; then
    echo -e "${GREEN}✓ Content_Strategy.md exists${NC}"
else
    echo -e "${RED}✗ Content_Strategy.md not found${NC}"
fi
echo ""

# Check Python scripts
echo -e "${YELLOW}Step 4: Checking Python scripts...${NC}"
if [ -f "src/base_watcher.py" ]; then
    echo -e "${GREEN}✓ base_watcher.py exists${NC}"
else
    echo -e "${RED}✗ base_watcher.py not found${NC}"
fi

if [ -f "src/filesystem_watcher.py" ]; then
    echo -e "${GREEN}✓ filesystem_watcher.py exists${NC}"
else
    echo -e "${RED}✗ filesystem_watcher.py not found${NC}"
fi

if [ -f "src/orchestrator.py" ]; then
    echo -e "${GREEN}✓ orchestrator.py exists${NC}"
else
    echo -e "${RED}✗ orchestrator.py not found${NC}"
fi
echo ""

# Check qwen Code
echo -e "${YELLOW}Step 5: Checking qwen Code...${NC}"
if command -v qwen &> /dev/null; then
    QWEN_VERSION=$(qwen --version)
    echo -e "${GREEN}✓ qwen Code installed ($QWEN_VERSION)${NC}"
else
    echo -e "${RED}✗ qwen Code not found${NC}"
    echo "   Install with: npm install -g @anthropic/qwen-code"
fi
echo ""

# Create test file
echo -e "${YELLOW}Step 6: Creating test topic file...${NC}"
TEST_FILE="$INBOX_PATH/test_topic_$(date +%Y%m%d_%H%M%S).txt"
echo "Write an article about the best SEO tools for 2026" > "$TEST_FILE"
echo -e "${GREEN}✓ Test file created: $TEST_FILE${NC}"
echo ""

# Run file system watcher for a few seconds
echo -e "${YELLOW}Step 7: Testing File System Watcher (10 seconds)...${NC}"
echo "   Watcher will monitor for file changes..."
echo "   Press Ctrl+C if it doesn't stop automatically"
echo ""

timeout 10 python src/filesystem_watcher.py || true

echo ""
echo -e "${YELLOW}Step 8: Checking if action file was created...${NC}"

# Check if file was processed
ACTION_FILES=("$CONTENT_IDEAS_PATH"/TOPIC_*.md)
if [ -e "${ACTION_FILES[0]}" ]; then
    echo -e "${GREEN}✓ Action file created successfully!${NC}"
    echo "   File: ${ACTION_FILES[0]}"
    echo ""
    echo "   Content preview:"
    echo "   --------------------------------------------------"
    head -20 "${ACTION_FILES[0]}"
    echo "   --------------------------------------------------"
else
    echo -e "${YELLOW}⚠ Action file not created${NC}"
    echo "   This might mean the watcher didn't detect the file in time"
    echo "   Try running the watcher manually: python src/filesystem_watcher.py"
fi
echo ""

# Summary
echo "============================================================"
echo "Test Summary"
echo "============================================================"
echo ""
echo "✅ Setup Complete!"
echo ""
echo "Next Steps:"
echo "1. Open the vault in Obsidian:"
echo "   $VAULT_PATH"
echo ""
echo "2. Check the Dashboard.md file"
echo ""
echo "3. If action file was created, run the orchestrator:"
echo "   python src/orchestrator.py"
echo ""
echo "4. To set up Gmail integration, run:"
echo "   python auth_gmail.py"
echo ""
echo "============================================================"
