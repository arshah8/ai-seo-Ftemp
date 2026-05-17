import sys
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

token_path = Path('token.json')
creds = Credentials.from_authorized_user_file(token_path)
service = build('gmail', 'v1', credentials=creds)

results = service.users().messages().list(userId='me', q='is:unread in:inbox newer_than:1d', maxResults=10).execute()
messages = results.get('messages', [])
print(f"Found {len(messages)} unread messages")
for msg_stub in messages:
    msg = service.users().messages().get(userId='me', id=msg_stub['id'], format='metadata', metadataHeaders=['From', 'Subject']).execute()
    headers = {h['name']: h['value'] for h in msg['payload']['headers']}
    print(f"ID: {msg_stub['id']}, From: {headers.get('From')}, Subject: {headers.get('Subject')}")
