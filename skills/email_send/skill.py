"""
Email Sending Skill for SEO Content Writing Employee

Sends emails via Gmail API.
"""

import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import base64

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """Generate prompt for email sending confirmation."""
    
    return f"""You are about to send an email via Gmail API.

## Email Details

**To:** {params.get('to', 'Not specified')}
**Subject:** {params.get('subject', 'No subject')}
**From:** SEO Content Writing Employee

## Content

{params.get('body', 'No content')[:500]}...

## Instructions

1. Confirm you want to send this email
2. The email will be sent via Gmail API
3. A confirmation will be logged

To send, execute the skill with:
```python
execute('email_send', params)
```
"""


def send_email(to: str, subject: str, body: str, 
               from_email: str = None, 
               attachments: List[str] = None,
               credentials_path: str = None) -> Dict[str, Any]:
    """
    Send email via Gmail API.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body (HTML or plain text)
        from_email: Sender email (from credentials)
        attachments: List of file paths to attach
        credentials_path: Path to Gmail credentials JSON
        
    Returns:
        Result dictionary with message_id or error
    """
    try:
        # Import Google API libraries
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
        
        # Load credentials
        if not credentials_path:
            credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'gmail-credentials.json')
        
        token_path = Path(credentials_path).parent / 'token.json'
        
        if not Path(credentials_path).exists():
            return {
                'status': 'error',
                'error': 'Gmail credentials not found. Run: python auth_gmail.py'
            }
        
        if not Path(token_path).exists():
            return {
                'status': 'error',
                'error': 'Gmail not authenticated. Run: python auth_gmail.py'
            }
        
        # Load credentials
        creds = Credentials.from_authorized_user_file(token_path, [
            'https://www.googleapis.com/auth/gmail.send'
        ])
        
        # Check if token is valid
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
            else:
                return {
                    'status': 'error',
                    'error': 'Gmail authentication expired. Re-run: python auth_gmail.py'
                }
        
        # Create Gmail service
        service = build('gmail', 'v1', credentials=creds)
        
        # Create email message
        message = MIMEMultipart()
        message['to'] = to
        message['subject'] = subject
        
        # Set from address (will be filled by Gmail)
        if from_email:
            message['from'] = from_email
        
        # Add body
        message.attach(MIMEText(body, 'html', 'utf-8'))
        
        # Add attachments
        if attachments:
            for file_path in attachments:
                if Path(file_path).exists():
                    with open(file_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename="{Path(file_path).name}"'
                        )
                        message.attach(part)
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Send email
        sent_message = service.users().messages().send(
            userId='me',
            body={'raw': raw_message}
        ).execute()
        
        logger.info(f'Email sent to {to}, Message ID: {sent_message["id"]}')
        
        return {
            'status': 'success',
            'message_id': sent_message['id'],
            'to': to,
            'subject': subject,
            'timestamp': datetime.now().isoformat(),
            'thread_id': sent_message.get('threadId')
        }
        
    except HttpError as error:
        logger.error(f'Gmail API error: {error}')
        return {
            'status': 'error',
            'error': f'Gmail API error: {str(error)}'
        }
    except Exception as e:
        logger.error(f'Failed to send email: {e}')
        return {
            'status': 'error',
            'error': str(e)
        }


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """
    Execute the email sending skill.
    
    Args:
        params: Skill parameters
        vault_path: Path to vault
        
    Returns:
        Result dictionary
    """
    logger.info(f'Sending email to: {params.get("to")}')
    
    # Get parameters
    to_email = params.get('to', '')
    subject = params.get('subject', '')
    body = params.get('body', '')
    body_file = params.get('body_file', '')
    attachments = params.get('attachments', [])
    
    # Load body from file if specified
    if body_file and not body:
        body_path = vault_path / body_file
        if body_path.exists():
            body = body_path.read_text()
            # Convert markdown to simple HTML
            body = f"""
            <html>
            <body>
            <pre style="font-family: Arial, sans-serif; line-height: 1.6;">
{body}
            </pre>
            </body>
            </html>
            """
    
    if not to_email:
        return {
            'status': 'error',
            'error': 'Recipient email (to) is required'
        }
    
    if not subject:
        return {
            'status': 'error',
            'error': 'Email subject is required'
        }
    
    if not body:
        return {
            'status': 'error',
            'error': 'Email body is required'
        }
    
    # Send email
    result = send_email(
        to=to_email,
        subject=subject,
        body=body,
        attachments=attachments,
        credentials_path=os.getenv('GMAIL_CREDENTIALS_PATH')
    )
    
    # Log activity
    if result['status'] == 'success':
        log_email_activity(vault_path, result)
    
    return result


def log_email_activity(vault_path: Path, result: Dict[str, Any]):
    """Log email sending activity."""
    log_file = vault_path / 'Logs' / f'email_sent_{datetime.now().strftime("%Y-%m-%d")}.md'
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    log_entry = f"""## {result['timestamp']}
- **To:** {result['to']}
- **Subject:** {result['subject']}
- **Message ID:** {result['message_id']}
- **Status:** Sent successfully ✅

"""
    
    with open(log_file, 'a') as f:
        f.write(log_entry)


def main():
    """Command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Email Sending Skill')
    parser.add_argument('--vault', type=str, required=True, help='Vault path')
    parser.add_argument('--to', type=str, required=True, help='Recipient email')
    parser.add_argument('--subject', type=str, required=True, help='Email subject')
    parser.add_argument('--body', type=str, help='Email body text')
    parser.add_argument('--body-file', type=str, help='File containing email body')
    parser.add_argument('--attachments', type=str, nargs='*', help='Files to attach')
    parser.add_argument('--test', action='store_true', help='Test mode (don\'t send)')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    params = {
        'to': args.to,
        'subject': args.subject,
        'body': args.body,
        'body_file': args.body_file,
        'attachments': args.attachments or []
    }
    
    if args.test:
        print("🧪 TEST MODE - Email would be sent to:")
        print(f"   To: {args.to}")
        print(f"   Subject: {args.subject}")
        print(f"   Body length: {len(args.body or '')} characters")
        print(f"   Attachments: {len(args.attachments or [])} files")
        return
    
    # Execute
    result = execute(params, vault_path)
    
    if result['status'] == 'success':
        print(f"✅ Email sent successfully!")
        print(f"   To: {result['to']}")
        print(f"   Subject: {result['subject']}")
        print(f"   Message ID: {result['message_id']}")
        print(f"   Time: {result['timestamp']}")
    else:
        print(f"❌ Failed to send email: {result['error']}")


if __name__ == '__main__':
    main()
