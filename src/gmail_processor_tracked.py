import os
import re
import sys
import time
import logging
import json
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional, Set
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Standardize path for shared imports
sys.path.insert(0, str(Path(__file__).parent))
from email_tracker import EmailTracker

# Import email analyzer for smart processing
try:
    from email_analysis_skill import EmailAnalyzer
    logger.info('✅ Email Analyzer loaded')
except ImportError as e:
    logger.warning(f'Email Analyzer not available: {e}')
    EmailAnalyzer = None

try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError as e:
    logger.error(f"Google API libraries not installed: {e}")
    sys.exit(1)


class GmailProcessor:
    """Process Gmail emails with tracking"""

    # Single-word keywords for Gmail search (no spaces)
    CONTENT_KEYWORDS = [
        'content', 'article', 'blog', 'write', 'SEO', 'keyword',
        'guide', 'tutorial', 'post', 'create', 'generate',
        'collaboration', 'interview', 'backlink', 'writing', 'guest'
    ]

    # Keywords to EXCLUDE (filter out spam/irrelevant emails)
    EXCLUDE_KEYWORDS = [
        'unsubscribe', 'newsletter', 'promotion', 'sale', 'discount',
        'verify', 'verification', 'password', 'login', 'security alert',
        'notification', 'receipt', 'invoice', 'order', 'shipping',
        'calendar', 'meeting invite', 'zoom', 'teams', 'webinar',
        'job alert', 'resume', 'hiring', 'recruiter',
        'social', 'facebook', 'twitter', 'linkedin', 'instagram',
        'youtube', 'subscription', 'premium', 'upgrade',
        'debug', 'layout', 'cursor', 'ide', 'editor'  # Tech tool notifications
    ]
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        self.service = None
        self.inbox = self.vault_path / 'Inbox'
        self.content_ideas = self.vault_path / 'Content_Ideas'
        self.my_email = None

        # Initialize tracker - SHARED version
        self.tracker = EmailTracker(str(self.vault_path))
        logger.info(f'✅ Shared email tracker initialized: {len(self.tracker.tracking_data)} emails')

        # Initialize analyzer if available
        self.analyzer = EmailAnalyzer() if EmailAnalyzer else None
        if self.analyzer:
            logger.info('✅ Email Analyzer initialized - Smart processing enabled')

        # Ensure folders exist
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.content_ideas.mkdir(parents=True, exist_ok=True)

        self.allowed_emails = self._load_allowed_emails()
        self.required_subject = os.getenv("REQUIRED_EMAIL_SUBJECT", "Article Request").strip().strip('"\'')
        self.expected_inbox = os.getenv("GMAIL_INBOX_EMAIL", "app.reorank@gmail.com").strip().lower()

        # Authenticate
        self._authenticate()

    def _load_allowed_emails(self) -> Set[str]:
        raw = os.getenv("ALLOWED_EMAILS", "")
        raw = raw.strip().strip('"\'')
        return {e.strip().lower() for e in raw.split(",") if e.strip()}

    def _extract_email_address(self, from_header: str) -> str:
        match = re.search(r"<([^>]+)>", from_header)
        if match:
            return match.group(1).lower().strip()
        return from_header.lower().strip()

    def _is_allowlisted(self, from_header: str) -> bool:
        if not self.allowed_emails:
            return True
        return self._extract_email_address(from_header) in self.allowed_emails

    def _fetch_email_body(self, message_id: str) -> str:
        """Fetch full email body text."""
        if not self.service:
            return ""
        try:
            msg = self.service.users().messages().get(
                userId="me", id=message_id, format="full"
            ).execute()

            def decode_part(part):
                data = part.get("body", {}).get("data")
                if data:
                    return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
                return ""

            payload = msg.get("payload", {})
            if "parts" in payload:
                texts = []
                for part in payload["parts"]:
                    mime = part.get("mimeType", "")
                    if mime == "text/plain":
                        texts.append(decode_part(part))
                    elif mime == "multipart/alternative" and "parts" in part:
                        for sub in part["parts"]:
                            if sub.get("mimeType") == "text/plain":
                                texts.append(decode_part(sub))
                return "\n".join(t for t in texts if t)
            return decode_part(payload)
        except Exception as e:
            logger.warning("Could not fetch full body for %s: %s", message_id, e)
            return ""
    
    def _authenticate(self):
        """Authenticate with Gmail API"""
        try:
            token_path = Path('token.json')
            if not token_path.exists():
                logger.error('❌ Token not found. Run: python auth_gmail_send.py')
                return False
            
            creds = Credentials.from_authorized_user_file(token_path)
            self.service = build('gmail', 'v1', credentials=creds)
            
            profile = self.service.users().getProfile(userId='me').execute()
            self.my_email = profile["emailAddress"].lower()
            logger.info(f'✅ Connected to: {self.my_email}')
            if self.expected_inbox and self.my_email != self.expected_inbox:
                logger.warning(
                    'Inbox is %s but GMAIL_INBOX_EMAIL=%s — re-run auth_gmail_send.py on the correct account',
                    self.my_email,
                    self.expected_inbox,
                )
            return True
            
        except Exception as e:
            logger.error(f'❌ Authentication failed: {e}')
            return False
    
    def check_for_emails(self) -> list:
        """Check Gmail for UNREAD content-related emails only (exclude published)"""
        if not self.service:
            return []

        try:
            # Only fetch UNREAD emails from inbox (last 1 day)
            # HARDENED: Use -from:me and in:inbox to exclude sent/drafts more strictly
            query = f'is:unread in:inbox newer_than:1d -from:me'

            logger.debug(f'🔍 Checking UNREAD recent inbox emails (excluding sent)...')

            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=50
            ).execute()

            messages = results.get('messages', [])
            relevant_emails = []

            # Get published email IDs to exclude
            published_gmail_ids = self._get_published_gmail_ids()
            if published_gmail_ids:
                logger.debug(f'📚 Excluding {len(published_gmail_ids)} published email IDs')

            for message in messages:
                # CRITICAL: Check if already processed
                if self.tracker.is_processed(message['id']):
                    logger.debug(f'⏭️  Skipping already processed: {message["id"]}')
                    continue

                # EXCLUDE: Check if already published
                if message['id'] in published_gmail_ids:
                    logger.debug(f'⏭️  Skipping already published: {message["id"]}')
                    continue

                # Get message details
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()

                headers = {h['name']: h['value'] for h in msg['payload']['headers']}
                from_email = headers.get('From', '').lower()
                subject = headers.get('Subject', '').lower()
                snippet = msg.get('snippet', '').lower()
                full_text = f"{subject} {snippet}"

                # EXTRA HARDENED: Filter out sent emails by checking header
                if self.my_email and self.my_email in from_email:
                    logger.debug(f'⏭️  Excluding sent email (via header): {subject[:50]}')
                    continue

                if not self._is_allowlisted(headers.get("From", "")):
                    logger.info(f'⏭️  Blocked non-allowlisted sender: {from_email[:60]}')
                    continue

                if self.required_subject and self.required_subject.lower() not in subject:
                    logger.debug(
                        '⏭️  Skipping — subject must contain "%s": %s',
                        self.required_subject,
                        subject[:60],
                    )
                    continue

                # EXCLUDE: Check if email contains exclusion keywords
                is_excluded = any(exclude in full_text for exclude in self.EXCLUDE_KEYWORDS)
                if is_excluded:
                    logger.debug(f'⏭️  Excluded (irrelevant): {subject[:50]}')
                    continue

                # Allowlisted sender + required subject phrase (already checked above)
                is_relevant = self._is_allowlisted(headers.get("From", ""))

                if is_relevant:
                    body_text = self._fetch_email_body(message["id"])
                    # Extract thread info for reply detection
                    thread_id = msg.get('threadId')

                    # Get In-Reply-To header
                    in_reply_to = None
                    for header in msg['payload'].get('headers', []):
                        if header['name'] == 'In-Reply-To':
                            in_reply_to = header['value']
                            break

                    relevant_emails.append({
                        'id': message['id'],
                        'threadId': thread_id,
                        'inReplyTo': in_reply_to,
                        'subject': headers.get('Subject', 'No Subject'),
                        'from': headers.get('From', 'Unknown'),
                        'sender_email': self._extract_email_address(headers.get('From', '')),
                        'to': headers.get('To', 'Unknown'),
                        'date': headers.get('Date', 'Unknown'),
                        'snippet': msg.get('snippet', ''),
                        'body': body_text or msg.get('snippet', ''),
                    })

            if relevant_emails:
                logger.info(f'📧 Found {len(relevant_emails)} NEW UNREAD content-related emails')
            else:
                logger.debug('ℹ️ No new unread content-related emails found')

            return relevant_emails

        except HttpError as error:
            logger.error(f'❌ Gmail API error: {error}')
            return []
        except Exception as error:
            logger.error(f'❌ Error checking Gmail: {error}')
            return []

    def _get_published_gmail_ids(self) -> set:
        """Get Gmail IDs from published files to exclude"""
        published_ids = set()
        published_folder = self.vault_path / 'Published'
        
        if not published_folder.exists():
            return published_ids
        
        for file in published_folder.glob('*.md'):
            try:
                content = file.read_text()
                # Extract Gmail ID from frontmatter
                for line in content.split('\n')[:30]:
                    if 'gmail_id:' in line:
                        gmail_id = line.split(':')[1].strip()
                        published_ids.add(gmail_id)
                        break
            except:
                continue
        
        return published_ids
    
    def save_email_as_text(self, email: dict) -> Path:
        """Save email as plain text in Inbox"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = self._sanitize_filename(email['subject'])
        filename = f"EMAIL_{timestamp}_{safe_subject}.txt"
        filepath = self.inbox / filename
        
        email_text = f"""EMAIL RECEIVED
============================================================
From: {email['from']}
To: {email['to']}
Subject: {email['subject']}
Date: {email['date']}
Gmail ID: {email['id']}
============================================================

CONTENT:
{email['snippet']}

============================================================
Processed by: SEO Content Writing Employee
Timestamp: {datetime.now().isoformat()}
============================================================
"""
        
        filepath.write_text(email_text)
        logger.info(f'✅ Saved to Inbox: {filename}')
        return filepath
    
    def create_content_file(self, email: dict) -> Optional[Path]:
        """Create markdown file in Content_Ideas - DIRECT PROCESSING (NO CONFIRMATION)"""
        gmail_id = email['id']
        thread_id = email.get('threadId')
        in_reply_to = email.get('inReplyTo')

        # CRITICAL: Double-check tracking before doing anything
        if self.tracker.is_processed(gmail_id):
            logger.warning(f'⚠️  Email ALREADY TRACKED: {gmail_id} - SKIPPING')
            return None

        # Save plain text
        self.save_email_as_text(email)

        # Create markdown
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = self._sanitize_filename(email['subject'])
        filename = f"GMAIL_{timestamp}_{safe_subject}.md"
        filepath = self.content_ideas / filename

        # Add reply indicator if this is a reply
        reply_note = ""
        if in_reply_to:
            reply_note = f"\n**Reply to:** {in_reply_to}\n"

        sender_email = email.get('sender_email') or self._extract_email_address(email['from'])
        body_content = email.get('body') or email.get('snippet', '')

        content = f"""---
type: content_request
source: gmail
from: {email['from']}
sender_email: {sender_email}
recipient_email: {sender_email}
subject: {email['subject']}
received: {email['date']}
created: {datetime.now().isoformat()}
priority: high
status: ready_for_processing
gmail_id: {email['id']}
thread_id: {thread_id or 'N/A'}
send_email_on_complete: true
{reply_note}
---

# Email Content Request

**From:** {email['from']}
**Subject:** {email['subject']}
**Received:** {email['date']}
**Gmail ID:** {email['id']}
**Thread ID:** {thread_id or 'N/A'}
{reply_note}
## Email Content

{body_content}

## Suggested Actions

- [ ] Review email request
- [ ] Check if this is a reply to previous request
- [ ] Process with appropriate skill
- [ ] Send completion email when done

---

*Created from Gmail - {self.my_email}*
*Gmail ID: {email['id']}*
*Status: READY FOR PROCESSING (No confirmation needed)*
"""

        filepath.write_text(content)
        logger.info(f'✅ Created Content_Ideas file: {filename}')

        # CRITICAL: Add to tracking
        self.tracker.add_email(
            gmail_id=gmail_id,
            subject=email['subject'],
            from_email=email['from'],
            date=email['date'],
            content_file=str(filepath)
        )

        return filepath
    
    def _sanitize_filename(self, name: str, max_length: int = 50) -> str:
        """Sanitize string for filename"""
        invalid_chars = '<>:"/\\|？*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        if len(name) > max_length:
            name = name[:max_length]
        return name.strip()
    
    def run(self):
        """Main processing loop"""
        logger.info('=' * 60)
        logger.info('Gmail Email Processor with Shared Tracking - Starting')
        logger.info('=' * 60)
        logger.info(f'Tracking file: {self.tracker.tracking_file}')
        logger.info(f'Already tracked: {len(self.tracker.tracking_data)} emails')
        logger.info(f'Checking every {self.check_interval} seconds...')
        logger.info('')
        
        if not self.service:
            logger.error('❌ Not authenticated. Exiting.')
            return
        
        while True:
            try:
                emails = self.check_for_emails()
                
                for email in emails:
                    self.create_content_file(email)
                
                if not emails:
                    logger.debug('⏳ No new emails - waiting...')
                
            except KeyboardInterrupt:
                logger.info('\n⏹️  Stopped by user')
                break
            except Exception as e:
                logger.error(f'❌ Error in loop: {e}')
            
            time.sleep(self.check_interval)


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', './SEO_Employee_Vault')
    
    processor = GmailProcessor(
        vault_path=vault_path,
        check_interval=30
    )
    
    try:
        processor.run()
    except KeyboardInterrupt:
        logger.info('Processor stopped by user')
    except Exception as e:
        logger.error(f'Processor crashed: {e}')


if __name__ == '__main__':
    main()
