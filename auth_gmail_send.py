"""
Re-authenticate Gmail with Send Permissions

This updates your Gmail token to include email sending capability.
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

print("=" * 60)
print("Gmail Re-authentication with Send Permissions")
print("=" * 60)
print()

# Check if credentials file exists
if not Path(credentials_path).exists():
    print("❌ Error: Gmail credentials file not found!")
    print(f"   Expected at: {credentials_path}")
    sys.exit(1)

print("✅ Gmail credentials file found")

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

# SCOPES - Now including SEND permission
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',  # Read emails
    'https://www.googleapis.com/auth/gmail.send'       # Send emails ⭐ NEW
]

def authenticate():
    """Authenticate with Gmail API with send permissions."""
    
    print("\n🔐 Starting Gmail authentication with SEND permissions...")
    print("   A browser window will open for you to log in")
    print("   You'll see a warning that the app is unverified - this is normal for personal apps")
    print("   Click 'Continue' or 'Advanced' → 'Go to ... (unsafe)'")
    
    try:
        # Delete old token if exists
        if token_path.exists():
            print("\n📁 Removing old token (readonly only)...")
            token_path.unlink()
            print("   Old token deleted")
        
        # Create flow from client secrets file
        flow = InstalledAppFlow.from_client_secrets_file(
            credentials_path, SCOPES
        )
        
        # Run local server to handle OAuth callback
        print("\n🌐 Opening browser for authentication...")
        creds = flow.run_local_server(port=0, prompt='consent')
        
        # Save credentials for future use
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
        
        print("\n✅ Authentication successful!")
        print(f"   Token saved to: {token_path}")
        print("   Permissions: Read + Send emails")
        print("\n📧 Testing connection...")
        
        # Test the connection
        service = build('gmail', 'v1', credentials=creds)
        
        # Get profile
        profile = service.users().getProfile().execute()
        print(f"✅ Connected to Gmail successfully!")
        print(f"   Account: {profile['emailAddress']}")
        
        # Get unread count
        unread = service.users().messages().list(
            userId='me', q='is:unread'
        ).execute()
        unread_count = len(unread.get('messages', []))
        print(f"   Unread messages: {unread_count}")
        
        print("\n🎉 Gmail integration is ready with SEND capability!")
        print("   You can now send emails via the email_send skill")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\n💡 Troubleshooting:")
        print("1. Make sure your credentials JSON file is valid")
        print("2. Check that Gmail API is enabled in Google Cloud Console")
        print("3. If you see 'App not verified', click Advanced → Go to ... (unsafe)")
        print("4. Try deleting token.json and running again")
        return False

if __name__ == '__main__':
    print("\n⚠️  This will update your Gmail permissions to include SENDING emails")
    print("   Your existing token (readonly) will be replaced")
    print()
    
    try:
        response = input("Continue? (y/n): ")
        if response.lower() != 'y':
            print("\nCancelled.")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\n\nCancelled.")
        sys.exit(0)
    
    # Run authentication
    success = authenticate()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Setup complete with SEND permissions!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Test email sending:")
        print("   python skills/email_send/skill.py --vault SEO_Employee_Vault \\")
        print("     --to your@email.com --subject 'Test' --body 'Hello!' --test")
        print()
        print("2. Send the completed content email:")
        print("   python skills/email_send/skill.py \\")
        print("     --vault SEO_Employee_Vault \\")
        print("     --to YOUR_EMAIL@gmail.com \\")
        print("     --subject 'Content Complete: Best AI SEO Tools 2026' \\")
        print("     --body-file 'Email_Outbound/CONTENT_COMPLETE_ai_seo_tools_guide.md'")
    else:
        print("\n" + "=" * 60)
        print("❌ Setup failed")
        print("=" * 60)
        sys.exit(1)
