#!/bin/bash

# Start All SEO Content Writing Employee Services
# This script starts all services in background mode

set -e

echo "============================================================"
echo "SEO Content Writing Employee - Starting All Services"
echo "============================================================"
echo ""

cd /Users/rao/Documents/reo-limited-backend/ai-seo-Ftemp
source venv/bin/activate

# Load env and avoid local proxy tunnel issues for API calls
set -a && source .env && set +a
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy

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
        # Start detached so it survives terminal close
        nohup bash -c "$command" > "$log_file" 2>&1 < /dev/null &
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
echo "   Email: app.reorank@gmail.com (inbox monitored)"
echo "   Subject must contain: Article Request"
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
echo "   /Users/rao/Documents/reo-limited-backend/ai-seo-Ftemp/SEO_Employee_Vault"
echo ""
echo "============================================================"
