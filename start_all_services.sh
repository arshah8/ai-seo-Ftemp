#!/bin/bash

# Start All SEO Content Writing Employee Services
# This script starts all services in background mode

set -e

echo "============================================================"
echo "SEO Content Writing Employee - Starting All Services"
echo "============================================================"
echo ""

cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate

# Create logs directory
mkdir -p logs

echo "📂 Working directory: $(pwd)"
echo "📝 Logs directory: $(pwd)/logs"
echo ""

# Function to start a service in background
start_service() {
    local name=$1
    local command=$2
    local log_file=$3
    
    echo "🚀 Starting $name..."
    
    # Check if already running
    if pgrep -f "$command" > /dev/null 2>&1; then
        echo "  ⚠️  $name is already running"
    else
        # Start in background
        eval "$command" > "$log_file" 2>&1 &
        PID=$!
        echo "  ✅ $name started (PID: $PID)"
        echo "  📄 Log: $log_file"
    fi
    echo ""
}

# Start Gmail Processor (Consolidated)
start_service "Gmail Processor" \
    "python src/gmail_processor_tracked.py" \
    "logs/gmail_processor.log"

# Start Orchestrator
start_service "Orchestrator" \
    "python src/orchestrator.py" \
    "logs/orchestrator.log"

# Start File System Watcher
start_service "File System Watcher" \
    "python src/filesystem_watcher.py" \
    "logs/filesystem_watcher.log"

# Wait a moment for services to initialize
echo "⏳ Waiting for services to initialize..."
sleep 5
echo ""

# Check if services are running
echo "📊 Service Status:"
echo "------------------------------------------------------------"

check_service() {
    local name=$1
    local pattern=$2
    
    if pgrep -f "$pattern" > /dev/null 2>&1; then
        PID=$(pgrep -f "$pattern")
        echo "  ✅ $name: Running (PID: $PID)"
    else
        echo "  ❌ $name: Not running"
    fi
}

check_service "Gmail Processor" "gmail_processor_tracked.py"
check_service "Orchestrator" "orchestrator.py"
check_service "File System Watcher" "filesystem_watcher.py"

echo ""
echo "============================================================"
echo "✅ All Services Started!"
echo "============================================================"
echo ""
echo "📧 To send content requests:"
echo "   Email: developmentemail76@gmail.com"
echo "   Subject: Write an article about [topic]"
echo ""
echo "📂 To check logs:"
echo "   tail -f logs/gmail_processor.log"
echo "   tail -f logs/orchestrator.log"
echo ""
echo "🛑 To stop services:"
echo "   pkill -f gmail_processor_tracked.py"
echo "   pkill -f orchestrator.py"
echo "   pkill -f filesystem_watcher.py"
echo ""
echo "📁 Obsidian Vault:"
echo "   /Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault"
echo ""
echo "============================================================"
