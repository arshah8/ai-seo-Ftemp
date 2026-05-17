import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import logging

sys.path.insert(0, str(Path(__file__).parent / "src"))
from gmail_processor_tracked import GmailProcessor

class MockGmailProcessor(GmailProcessor):
    def check_for_emails(self):
        print("Mock check_for_emails called")
        # Simulating fetching 2 emails from the allowlist
        emails = [
            {
                'id': 'mock1',
                'threadId': 't1',
                'inReplyTo': None,
                'subject': 'Just a regular email',
                'from': 'Rao Annas <raoanan321@gmail.com>',
                'sender_email': 'raoanan321@gmail.com',
                'to': 'app.reorank@gmail.com',
                'date': 'Today',
                'snippet': 'Hello',
                'body': 'Hello'
            },
            {
                'id': 'mock2',
                'threadId': 't2',
                'inReplyTo': None,
                'subject': 'Article Request for SEO Tools',
                'from': 'Rao Annas <raoanan321@gmail.com>',
                'sender_email': 'raoanan321@gmail.com',
                'to': 'app.reorank@gmail.com',
                'date': 'Today',
                'snippet': 'Write an article',
                'body': 'Write an article'
            }
        ]
        
        relevant_emails = []
        for msg in emails:
            subject = msg['subject'].lower()
            from_email = msg['from'].lower()
            
            if not self._is_allowlisted(msg['from']):
                print(f"Blocked non-allowlisted: {msg['from']}")
                continue
                
            if self.required_subject and self.required_subject.lower() not in subject:
                print(f"⏭️ Skipping — subject must contain '{self.required_subject}': {msg['subject']}")
                continue
                
            print(f"✅ Accepted email: {msg['subject']}")
            relevant_emails.append(msg)
            
        return relevant_emails

def main():
    load_dotenv()
    vault_path = os.getenv('VAULT_PATH', './SEO_Employee_Vault')
    processor = MockGmailProcessor(vault_path=vault_path, check_interval=30)
    print(f"REQUIRED_SUBJECT is: '{processor.required_subject}'")
    processor.check_for_emails()

if __name__ == '__main__':
    main()
