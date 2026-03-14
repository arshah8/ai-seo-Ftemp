#!/bin/bash

# Send Content Email to Gmail
# This script sends the completed content email to your Gmail

set -e

echo "============================================================"
echo "Sending Content Completion Email"
echo "============================================================"
echo ""

VAULT="SEO_Employee_Vault"
TO_EMAIL="arshadev08@gmail.com"
SUBJECT="✅ Content Complete: Best AI SEO Tools 2026 (Ready for Review)"
BODY_FILE="Email/Sent/CONTENT_COMPLETE_ai_seo_tools_guide.md"

cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate

echo "📧 Sending email to: $TO_EMAIL"
echo "   Subject: $SUBJECT"
echo "   Body: $BODY_FILE"
echo ""

# Check if token exists with send permissions
if [ ! -f "token.json" ]; then
    echo "❌ Gmail not authenticated with send permissions"
    echo ""
    echo "Please run this first:"
    echo "   python auth_gmail_send.py"
    echo ""
    echo "This will open a browser window for you to authorize send permissions."
    exit 1
fi

# Send the email
python skills/email_send/skill.py \
  --vault "$VAULT" \
  --to "$TO_EMAIL" \
  --subject "$SUBJECT" \
  --body-file "$BODY_FILE"

echo ""
echo "============================================================"
if [ $? -eq 0 ]; then
    echo "✅ Email sent successfully!"
    echo ""
    echo "Check your Gmail inbox at: arshadev08@gmail.com"
    echo "The email should arrive within 30 seconds."
else
    echo "❌ Failed to send email"
    echo ""
    echo "Troubleshooting:"
    echo "1. Make sure you ran: python auth_gmail_send.py"
    echo "2. Check that Gmail API is enabled in Google Cloud Console"
    echo "3. Try deleting token.json and re-authenticating"
fi
echo "============================================================"
