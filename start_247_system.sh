#!/bin/bash

# SEO Content Writing Employee - 24/7 Online System
# This script runs ALL services continuously in background

set -e

echo "============================================================"
echo "SEO Content Writing Employee - Starting 24/7 System"
echo "============================================================"
echo ""

cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate

# Create logs directory
mkdir -p logs

# Function to start service in background
start_service() {
    local name=$1
    local command=$2
    local log_file=$3
    
    echo "🚀 Starting $name..."
    
    # Kill if already running
    pkill -f "$command" 2>/dev/null || true
    sleep 1
    
    # Start with nohup (won't die when terminal closes)
    nohup bash -c "$command" > "$log_file" 2>&1 &
    PID=$!
    echo "  ✅ $name started (PID: $PID)"
    echo "  📄 Log: $log_file"
    echo ""
}

# Start Gmail Watcher (checks email every 30 seconds)
start_service "Gmail Watcher" \
    "python src/gmail_email_processor.py" \
    "logs/gmail_watcher.log"

# Start Orchestrator (processes content ideas)
start_service "Orchestrator" \
    "python src/orchestrator.py" \
    "logs/orchestrator.log"

# Start File Watcher (monitors Inbox folder)
start_service "File Watcher" \
    "python src/filesystem_watcher.py" \
    "logs/file_watcher.log"

# Wait for services to initialize
echo "⏳ Initializing services..."
sleep 5

# Check status
echo "📊 Service Status:"
echo "------------------------------------------------------------"

check_service() {
    local name=$1
    local pattern=$2
    
    if pgrep -f "$pattern" > /dev/null 2>&1; then
        PID=$(pgrep -f "$pattern" | head -1)
        echo "  ✅ $name: Running (PID: $PID)"
        return 0
    else
        echo "  ❌ $name: Not running"
        return 1
    fi
}

check_service "Gmail Watcher" "gmail_email_processor.py"
check_service "Orchestrator" "orchestrator.py"
check_service "File Watcher" "filesystem_watcher.py"

echo ""
echo "============================================================"
echo "✅ ALL SERVICES RUNNING 24/7!"
echo "============================================================"
echo ""
echo "📧 SEND EMAIL NOW TO TEST:"
echo "   To: developmentemail76@gmail.com"
echo "   Subject: Write an article about [topic]"
echo "   Example: Write an article about AI SEO tools"
echo ""
echo "📂 CHECK OBISIDIAN:"
echo "   Folder: Content_Ideas/"
echo "   Path: /Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault"
echo ""
echo "📊 VIEW LOGS (real-time):"
echo "   tail -f logs/gmail_watcher.log"
echo "   tail -f logs/orchestrator.log"
echo ""
echo "🛑 STOP ALL SERVICES:"
echo "   pkill -f gmail_email_processor.py"
echo "   pkill -f orchestrator.py"
echo "   pkill -f filesystem_watcher.py"
echo ""
echo "🔄 RESTART SERVICES:"
echo "   ./start_247_system.sh"
echo ""
echo "============================================================"
echo ""
echo "💡 SYSTEM IS NOW ONLINE 24/7!"
echo "   - Services will continue running even if you close terminal"
echo "   - Emails will be detected within 30 seconds"
echo "   - Content will be created automatically"
echo ""
echo "🎯 TRY IT NOW:"
echo "   1. Send email to developmentemail76@gmail.com"
echo "   2. Wait 1-2 minutes"
echo "   3. Check Content_Ideas/ folder in Obsidian"
echo "   4. Watch the magic happen!"
echo ""
echo "============================================================"
