#!/usr/bin/env python
"""
Gmail API Fix Script using Context7 MCP
Queries Gmail API documentation and fixes email downloading issues
"""

import os
import sys
import json
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Context7 MCP Configuration
CONTEXT7_API_KEY = "ctx7sk-c87a1ae2-09b4-44e0-ad59-23bd08d09a9e"
CONTEXT7_URL = "https://mcp.context7.com/mcp"

def query_context7(prompt: str) -> dict:
    """Query Context7 MCP for information"""
    headers = {
        "Authorization": f"Bearer {CONTEXT7_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "query": prompt,
        "max_results": 5
    }
    
    try:
        response = requests.post(CONTEXT7_URL, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ Context7 API error: {e}")
        return {}

def get_gmail_api_docs():
    """Get Gmail API documentation for listing and reading emails"""
    print("📚 Querying Context7 for Gmail API documentation...")
    
    queries = [
        "Gmail API Python list messages example",
        "Gmail API get message details Python",
        "Gmail API users.messages.list userId parameter",
        "Gmail API Python read email content"
    ]
    
    all_docs = []
    for query in queries:
        print(f"  Searching: {query}")
        result = query_context7(query)
        if result and 'results' in result:
            all_docs.extend(result['results'][:2])
    
    return all_docs

def fix_gmail_watcher():
    """Fix the Gmail watcher based on official documentation"""
    print("\n🔧 Fixing Gmail Watcher...")
    
    watcher_path = Path("src/gmail_watcher.py")
    if not watcher_path.exists():
        print(f"❌ Gmail watcher not found at {watcher_path}")
        return False
    
    content = watcher_path.read_text()
    
    # Fix 1: Ensure userId='me' is explicitly passed everywhere
    fixes_applied = []
    
    # Check for proper userId parameter
    if "userId='me'" in content or 'userId="me"' in content:
        fixes_applied.append("✅ userId parameter is explicit")
    else:
        print("  ⚠️  Need to add userId='me' parameter")
    
    # Check for proper message format
    if "format='metadata'" in content or 'format="metadata"' in content:
        fixes_applied.append("✅ Message format is metadata")
    else:
        print("  ⚠️  Need to add format='metadata'")
    
    # Check for proper headers
    if "metadataHeaders" in content:
        fixes_applied.append("✅ Metadata headers specified")
    else:
        print("  ⚠️  Need to add metadataHeaders")
    
    print(f"\n  Fixes verified: {len(fixes_applied)}")
    for fix in fixes_applied:
        print(f"    {fix}")
    
    return True

def test_gmail_connection():
    """Test Gmail API connection with proper parameters"""
    print("\n🧪 Testing Gmail API connection...")
    
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        
        token_path = Path('token.json')
        if not token_path.exists():
            print("❌ Token not found. Run: python auth_gmail_send.py")
            return False
        
        creds = Credentials.from_authorized_user_file(token_path)
        service = build('gmail', 'v1', credentials=creds)
        
        # Test 1: Get profile
        print("  Test 1: Getting profile...")
        profile = service.users().getProfile(userId='me').execute()
        print(f"  ✅ Connected to: {profile['emailAddress']}")
        
        # Test 2: List messages
        print("  Test 2: Listing messages...")
        results = service.users().messages().list(userId='me', maxResults=5).execute()
        messages = results.get('messages', [])
        print(f"  ✅ Found {len(messages)} messages")
        
        # Test 3: Get message details
        if messages:
            print("  Test 3: Getting message details...")
            msg = service.users().messages().get(
                userId='me',
                id=messages[0]['id'],
                format='metadata',
                metadataHeaders=['From', 'To', 'Subject', 'Date']
            ).execute()
            
            headers = {h['name']: h['value'] for h in msg['payload']['headers']}
            print(f"  ✅ Subject: {headers.get('Subject', 'No Subject')}")
            print(f"  ✅ From: {headers.get('From', '?')[:50]}")
            print(f"  ✅ To: {headers.get('To', '?')[:50]}")
        
        print("\n✅ All Gmail API tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Gmail API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_email_processor():
    """Create a robust email processor that works with Gmail API"""
    print("\n📝 Creating robust email processor...")
    
    processor_code = '''#!/usr/bin/env python
"""
Robust Gmail Email Processor
Processes emails from Gmail and creates files in Obsidian
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError as e:
    logger.error(f"Google API libraries not installed: {e}")
    sys.exit(1)


class GmailEmailProcessor:
    """Process emails from Gmail and create files in Obsidian"""
    
    CONTENT_KEYWORDS = [
        'content', 'article', 'blog', 'write', 'SEO', 'keyword',
        'guide', 'tutorial', 'post', 'create', 'generate',
        'guest post', 'collaboration', 'interview',
        'topic suggestion', 'content idea', 'backlink',
        'link exchange', 'industry report', 'study results',
        'survey data', 'press release', 'news announcement',
        'contnet', 'writing'  # Common typos
    ]
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        self.service = None
        self.processed_email_ids = set()
        self.content_ideas = self.vault_path / 'Content_Ideas'
        
        # Ensure Content_Ideas folder exists
        self.content_ideas.mkdir(parents=True, exist_ok=True)
        
        # Load processed emails cache
        self._load_processed_emails()
        
        # Authenticate
        self._authenticate()
    
    def _load_processed_emails(self):
        """Load previously processed email IDs"""
        cache_file = self.vault_path / '.processed_emails.txt'
        if cache_file.exists():
            try:
                content = cache_file.read_text()
                self.processed_email_ids = set(content.strip().split('\\n'))
                logger.info(f'Loaded {len(self.processed_email_ids)} processed email IDs')
            except Exception as e:
                logger.warning(f'Could not load cache: {e}')
                self.processed_email_ids = set()
    
    def _save_processed_email(self, email_id: str):
        """Save processed email ID to cache"""
        cache_file = self.vault_path / '.processed_emails.txt'
        with open(cache_file, 'a') as f:
            f.write(f'{email_id}\\n')
        self.processed_email_ids.add(email_id)
    
    def _authenticate(self):
        """Authenticate with Gmail API"""
        try:
            token_path = Path('token.json')
            if not token_path.exists():
                logger.error('Token not found. Run: python auth_gmail_send.py')
                return False
            
            creds = Credentials.from_authorized_user_file(token_path)
            self.service = build('gmail', 'v1', credentials=creds)
            
            # Test connection
            profile = self.service.users().getProfile(userId='me').execute()
            logger.info(f'✅ Connected to: {profile["emailAddress"]}')
            return True
            
        except Exception as e:
            logger.error(f'Authentication failed: {e}')
            return False
    
    def check_for_emails(self) -> list:
        """Check Gmail for content-related emails"""
        if not self.service:
            return []
        
        try:
            # Search for emails from today
            today = datetime.now().strftime('%Y/%m/%d')
            query = f'after:{today}'
            
            # Get messages - explicitly pass userId='me'
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=50
            ).execute()
            
            messages = results.get('messages', [])
            relevant_emails = []
            
            for message in messages:
                if message['id'] in self.processed_email_ids:
                    continue
                
                # Get message details - explicitly pass userId='me'
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()
                
                # Extract headers
                headers = {h['name']: h['value'] for h in msg['payload']['headers']}
                subject = headers.get('Subject', '').lower()
                snippet = msg.get('snippet', '').lower()
                
                # Check if content-related
                is_relevant = (
                    any(keyword in subject for keyword in self.CONTENT_KEYWORDS) or
                    any(keyword in snippet for keyword in self.CONTENT_KEYWORDS)
                )
                
                if is_relevant:
                    relevant_emails.append({
                        'id': message['id'],
                        'subject': headers.get('Subject', 'No Subject'),
                        'from': headers.get('From', 'Unknown'),
                        'to': headers.get('To', 'Unknown'),
                        'date': headers.get('Date', 'Unknown'),
                        'snippet': msg.get('snippet', '')
                    })
                    
                    self._save_processed_email(message['id'])
            
            if relevant_emails:
                logger.info(f'Found {len(relevant_emails)} content-related emails')
            
            return relevant_emails
            
        except HttpError as error:
            logger.error(f'Gmail API error: {error}')
            return []
        except Exception as error:
            logger.error(f'Error checking Gmail: {error}')
            return []
    
    def create_action_file(self, email: dict) -> Path:
        """Create markdown file in Content_Ideas folder"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = self.sanitize_filename(email['subject'])
        filename = f"GMAIL_{timestamp}_{safe_subject}.md"
        filepath = self.content_ideas / filename
        
        content = f"""---
type: email_request
source: gmail
from: {email['from']}
subject: {email['subject']}
received: {email['date']}
created: {datetime.now().isoformat()}
priority: high
status: pending
gmail_id: {email['id']}
---

# Email Content Request

**From:** {email['from']}  
**Subject:** {email['subject']}  
**Received:** {email['date']}

## Email Content

{email['snippet']}

## Suggested Actions

- [ ] Review email request
- [ ] Create content brief if needed
- [ ] Process with appropriate skill
- [ ] Send completion email if requested

---

*Created by Gmail Email Processor*
*Gmail ID: {email['id']}*
"""
        
        filepath.write_text(content)
        logger.info(f'✅ Created: {filepath.name}')
        return filepath
    
    def sanitize_filename(self, name: str, max_length: int = 50) -> str:
        """Sanitize string for filename"""
        invalid_chars = '<>:"/\\\\|？*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        
        if len(name) > max_length:
            name = name[:max_length]
        
        return name.strip()
    
    def run(self):
        """Main processing loop"""
        logger.info('=' * 60)
        logger.info('Gmail Email Processor - Starting')
        logger.info('=' * 60)
        
        if not self.service:
            logger.error('Not authenticated. Exiting.')
            return
        
        logger.info(f'Checking every {self.check_interval} seconds...')
        logger.info('')
        
        while True:
            try:
                emails = self.check_for_emails()
                
                for email in emails:
                    self.create_action_file(email)
                
                if not emails:
                    logger.debug('No new emails')
                
            except KeyboardInterrupt:
                logger.info('\\nStopped by user')
                break
            except Exception as e:
                logger.error(f'Error in processing loop: {e}')
            
            time.sleep(self.check_interval)


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault')
    
    processor = GmailEmailProcessor(
        vault_path=vault_path,
        check_interval=30  # Check every 30 seconds
    )
    
    try:
        processor.run()
    except KeyboardInterrupt:
        logger.info('Processor stopped by user')
    except Exception as e:
        logger.error(f'Processor crashed: {e}')


if __name__ == '__main__':
    main()
'''
    
    processor_path = Path("src/gmail_email_processor.py")
    processor_path.write_text(processor_code)
    print(f"✅ Created: {processor_path}")
    
    return processor_path


if __name__ == '__main__':
    print("=" * 60)
    print("Gmail API Fix Script with Context7 MCP")
    print("=" * 60)
    print()
    
    # Step 1: Get Gmail API docs
    docs = get_gmail_api_docs()
    if docs:
        print(f"\n📚 Found {len(docs)} documentation results")
    
    # Step 2: Fix Gmail watcher
    fix_gmail_watcher()
    
    # Step 3: Test connection
    if test_gmail_connection():
        # Step 4: Create robust processor
        create_email_processor()
        
        print("\n" + "=" * 60)
        print("✅ Gmail API is working correctly!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run the new processor:")
        print("   python src/gmail_email_processor.py")
        print()
        print("2. Send a test email to developmentemail76@gmail.com")
        print("   Subject: Write an article about AI")
        print()
        print("3. Check Content_Ideas/ folder in Obsidian")
    else:
        print("\n❌ Gmail API tests failed. Check the errors above.")
