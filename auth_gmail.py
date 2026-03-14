"""
Gmail Authentication Helper

Run this script once to authenticate with Gmail API and generate the token file.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get credentials path
credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'gmail-credentials.json')
token_path = Path(credentials_path).parent / 'token.json'

# Check if credentials file exists
if not Path(credentials_path).exists():
    print("❌ Error: Gmail credentials file not found!")
    print(f"   Expected at: {credentials_path}")
    print("\n📋 Setup Instructions:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project or select existing")
    print("3. Enable Gmail API")
    print("4. Create OAuth 2.0 credentials (Desktop app)")
    print("5. Download the JSON file")
    print(f"6. Save as: {credentials_path}")
    sys.exit(1)

print("✅ Gmail credentials file found")
print(f"   Location: {credentials_path}")

# Try to import required libraries
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    print("✅ Google API libraries installed")
except ImportError as e:
    print("❌ Error: Google API libraries not installed!")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

# SCOPES - what permissions we need
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def authenticate():
    """Authenticate with Gmail API and save token."""
    
    print("\n🔐 Starting Gmail authentication...")
    print("   A browser window will open for you to log in")
    print("   Grant the requested permissions")
    
    try:
        # Create flow from client secrets file
        flow = InstalledAppFlow.from_client_secrets_file(
            credentials_path, SCOPES
        )
        
        # Run local server to handle OAuth callback
        creds = flow.run_local_server(port=0)
        
        # Save credentials for future use
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
        
        print("\n✅ Authentication successful!")
        print(f"   Token saved to: {token_path}")
        print("\n📧 Testing connection...")
        
        # Test the connection
        service = build('gmail', 'v1', credentials=creds)
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        
        print(f"✅ Connected to Gmail successfully!")
        print(f"   Found {len(labels)} labels")
        
        # Get unread count
        unread = service.users().messages().list(
            userId='me', q='is:unread'
        ).execute()
        unread_count = len(unread.get('messages', []))
        print(f"   Unread messages: {unread_count}")
        
        print("\n🎉 Gmail integration is ready!")
        print("   You can now run: python src/gmail_watcher.py")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\n💡 Troubleshooting:")
        print("1. Make sure your credentials JSON file is valid")
        print("2. Check that Gmail API is enabled in Google Cloud Console")
        print("3. Try deleting token.json and running again")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("SEO Content Writing Employee - Gmail Authentication")
    print("=" * 60)
    
    # Check if already authenticated
    if token_path.exists():
        print("\n⚠️  Token file already exists")
        print(f"   Location: {token_path}")
        print("\nOptions:")
        print("1. Delete token.json and run again to re-authenticate")
        print("2. Continue with existing token (press Ctrl+C to cancel)")
        
        try:
            input("\nPress Enter to continue or Ctrl+C to cancel...")
        except KeyboardInterrupt:
            print("\n\nCancelled.")
            sys.exit(0)
    
    # Run authentication
    success = authenticate()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Setup complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Open Obsidian with the SEO_Employee_Vault")
        print("2. Run the watchers:")
        print("   python src/filesystem_watcher.py")
        print("   python src/gmail_watcher.py")
        print("   python src/orchestrator.py")
    else:
        print("\n" + "=" * 60)
        print("❌ Setup failed")
        print("=" * 60)
        sys.exit(1)
