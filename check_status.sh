#!/bin/bash

# Quick Status Check - Shows what's happening right now

echo "============================================================"
echo "SEO Content Writing Employee - Status Check"
echo "============================================================"
echo ""

cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate

echo "🔴 LIVE SERVICE STATUS:"
echo "------------------------------------------------------------"

# Check Gmail Watcher
if pgrep -f "gmail_email_processor.py" > /dev/null 2>&1; then
    PID=$(pgrep -f "gmail_email_processor.py" | head -1)
    echo "✅ Gmail Watcher:    RUNNING (PID: $PID)"
else
    echo "❌ Gmail Watcher:    STOPPED"
fi

# Check Orchestrator
if pgrep -f "orchestrator.py" > /dev/null 2>&1; then
    PID=$(pgrep -f "orchestrator.py" | head -1)
    echo "✅ Orchestrator:     RUNNING (PID: $PID)"
else
    echo "❌ Orchestrator:     STOPPED"
fi

# Check Dashboard Updater
if pgrep -f "update_dashboard.py" > /dev/null 2>&1; then
    PID=$(pgrep -f "update_dashboard.py" | head -1)
    echo "✅ Dashboard Update: RUNNING (PID: $PID)"
else
    echo "❌ Dashboard Update: STOPPED"
fi

echo ""
echo "📊 CURRENT WORK QUEUE:"
echo "------------------------------------------------------------"

# Count files
INBOX_COUNT=$(ls -1 SEO_Employee_Vault/Inbox/*.txt 2>/dev/null | wc -l | tr -d ' ')
IDEAS_COUNT=$(ls -1 SEO_Employee_Vault/Content_Ideas/*.md 2>/dev/null | wc -l | tr -d ' ')
DRAFTS_COUNT=$(ls -1 SEO_Employee_Vault/Drafts/*.md 2>/dev/null | wc -l | tr -d ' ')
DONE_COUNT=$(ls -1 SEO_Employee_Vault/Done/*.md 2>/dev/null | wc -l | tr -d ' ')

echo "📥 Inbox:           $INBOX_COUNT emails"
echo "💡 Content Ideas:   $IDEAS_COUNT files"
echo "✏️  Drafts:          $DRAFTS_COUNT articles"
echo "✅ Completed:       $DONE_COUNT tasks"

echo ""
echo "📈 RECENT ACTIVITY (Last 5):"
echo "------------------------------------------------------------"
tail -5 logs/orchestrator.log 2>/dev/null | grep "INFO" | tail -5 | sed 's/.*INFO - /  /'

echo ""
echo "🎯 CURRENTLY PROCESSING:"
echo "------------------------------------------------------------"
ls -1 SEO_Employee_Vault/Content_Ideas/*.md 2>/dev/null | head -3 | sed 's/.*\///' | while read file; do
    echo "  📄 $file"
done

if [ $(ls -1 SEO_Employee_Vault/Content_Ideas/*.md 2>/dev/null | wc -l | tr -d ' ') -eq 0 ]; then
    echo "  *Nothing processing right now*"
fi

echo ""
echo "============================================================"
echo "💡 QUICK ACTIONS:"
echo "============================================================"
echo ""
echo "📧 Send test email:"
echo "   To: developmentemail76@gmail.com"
echo "   Subject: Write an article about test"
echo ""
echo "📊 View live dashboard:"
echo "   cat SEO_Employee_Vault/Dashboard.md"
echo ""
echo "📊 Watch logs (real-time):"
echo "   tail -f logs/gmail_watcher.log"
echo "   tail -f logs/orchestrator.log"
echo ""
echo "🔄 Restart all services:"
echo "   ./start_247_system.sh"
echo ""
echo "============================================================"
echo ""
echo "Dashboard auto-updates every 60 seconds!"
echo "Last update: $(stat -f %Sm SEO_Employee_Vault/Dashboard.md 2>/dev/null || stat -c %y SEO_Employee_Vault/Dashboard.md 2>/dev/null | cut -d'.' -f1)"
