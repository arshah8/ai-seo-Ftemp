import sys
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

token_path = Path('token.json')
creds = Credentials.from_authorized_user_file(token_path)
service = build('gmail', 'v1', credentials=creds)

results = service.users().messages().list(userId='me', q='newer_than:2d', maxResults=10).execute()
messages = results.get('messages', [])
print(f"Found {len(messages)} messages with newer_than:2d")
for msg in messages:
    print(msg['id'])
