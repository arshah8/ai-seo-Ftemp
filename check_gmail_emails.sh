#!/bin/bash

# Manual Email Processor
# This checks Gmail and processes any content-related emails

set -e

echo "============================================================"
echo "Gmail Email Processor - Manual Check"
echo "============================================================"
echo ""

cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate

echo "📧 Checking Gmail for content-related emails..."
echo ""

python << 'PYTHON_SCRIPT'
import os
from pathlib import Path
from datetime import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Load credentials
token_path = Path('token.json')
if not token_path.exists():
    print("❌ Gmail not authenticated. Run: python auth_gmail_send.py")
    exit(1)

creds = Credentials.from_authorized_user_file(token_path, [
    'https://www.googleapis.com/auth/gmail.readonly'
])

service = build('gmail', 'v1', credentials=creds)

# Get profile
profile = service.users().getProfile().execute()
print(f"✅ Connected to: {profile['emailAddress']}")
print(f"   Total emails in inbox: {profile['messagesTotal']}")
print(f"   Unread emails: {profile['messagesUnread']}")
print("")

# Search for recent emails (last 24 hours)
print("🔍 Searching for recent emails...")
results = service.users().messages().list(
    userId='me',
    q='newer_than:2d',
    maxResults=20
).execute()

messages = results.get('messages', [])

print(f"   Found {len(messages)} emails today")
print("")

# Content-related keywords
CONTENT_KEYWORDS = [
    'content', 'article', 'blog', 'write', 'SEO', 'keyword',
    'guide', 'tutorial', 'post', 'create', 'generate'
]

content_emails = []

for message in messages:
    msg = service.users().messages().get(
        userId='me',
        id=message['id'],
        format='metadata',
        metadataHeaders=['From', 'To', 'Subject', 'Date']
    ).execute()
    
    headers = {h['name']: h['value'] for h in msg['payload']['headers']}
    subject = headers.get('Subject', '').lower()
    
    # Check if email is content-related
    is_content = any(keyword in subject for keyword in CONTENT_KEYWORDS)
    
    if is_content or 'content' in msg.get('snippet', '').lower():
        content_emails.append({
            'id': message['id'],
            'subject': headers.get('Subject', 'No Subject'),
            'from': headers.get('From', 'Unknown'),
            'to': headers.get('To', 'Unknown'),
            'date': headers.get('Date', 'Unknown'),
            'snippet': msg.get('snippet', '')
        })

if content_emails:
    print(f"📧 Found {len(content_emails)} content-related emails:")
    print("")
    
    for i, email in enumerate(content_emails[:5], 1):
        print(f"{i}. Subject: {email['subject']}")
        print(f"   From: {email['from']}")
        print(f"   To: {email['to']}")
        print(f"   Date: {email['date']}")
        print(f"   Preview: {email['snippet'][:100]}...")
        print("")
else:
    print("📭 No content-related emails found")
    print("")
    print("💡 Tip: Send an email with subject like:")
    print("   - 'Write an article about SEO'")
    print("   - 'Content request: AI tools guide'")
    print("   - 'Keyword research for local business'")

print("")
print("============================================================")
print("To process these emails automatically:")
print("   python src/gmail_watcher.py")
print("")
print("Or manually create files in Content_Ideas/ folder")
print("============================================================")

PYTHON_SCRIPT
