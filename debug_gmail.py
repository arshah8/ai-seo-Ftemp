#!/usr/bin/env python
"""
Debug Gmail Connection
Check what emails are in developmentemail76@gmail.com
"""

import sys
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    
    token_path = Path('token.json')
    if not token_path.exists():
        print("❌ Token not found. Run: python auth_gmail_send.py")
        sys.exit(1)
    
    creds = Credentials.from_authorized_user_file(token_path)
    service = build('gmail', 'v1', credentials=creds)
    
    # Get profile - explicitly pass userId='me'
    profile = service.users().getProfile(userId='me').execute()
    print(f"✅ Connected to: {profile['emailAddress']}")
    print(f"   Total messages: {profile['messagesTotal']}")
    print(f"   Unread: {profile.get('messagesUnread', 'N/A')}")
    print()
    
    # Get today's emails
    print("📧 Last 10 emails in inbox:")
    results = service.users().messages().list(userId='me', maxResults=10).execute()
    messages = results.get('messages', [])
    
    if not messages:
        print("   No emails found!")
        print()
        print("💡 This means:")
        print("   1. No emails received today, OR")
        print("   2. Gmail API not returning data, OR")
        print("   3. Wrong account authenticated")
    else:
        for i, msg in enumerate(messages[:5], 1):
            message = service.users().messages().get(
                userId='me', 
                id=msg['id'], 
                format='metadata',
                metadataHeaders=['From', 'To', 'Subject', 'Date']
            ).execute()
            headers = {h['name']: h['value'] for h in message['payload']['headers']}
            print(f"   {i}. Subject: {headers.get('Subject', 'No Subject')}")
            print(f"      From: {headers.get('From', '?')[:50]}")
            print(f"      To: {headers.get('To', '?')[:50]}")
            print()
    
except Exception as e:
    print(f"❌ Error: {e}")
    print()
    print("💡 Try:")
    print("   1. Delete token.json")
    print("   2. Run: python auth_gmail_send.py")
    print("   3. Run this script again")
    import traceback
    traceback.print_exc()
