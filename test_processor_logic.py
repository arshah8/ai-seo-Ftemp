import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import logging

sys.path.insert(0, str(Path(__file__).parent / "src"))
from gmail_processor_tracked import GmailProcessor

class TestGmailProcessor(GmailProcessor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Override to pretend app.reorank@gmail.com is allowed
        self.allowed_emails.add("app.reorank@gmail.com")
        # Override my_email so it doesn't skip "sent by me" emails
        self.my_email = "something_else@gmail.com"

def main():
    load_dotenv()
    vault_path = os.getenv('VAULT_PATH', './SEO_Employee_Vault')
    processor = TestGmailProcessor(vault_path=vault_path, check_interval=30)
    
    print("\n--- Running check_for_emails() ---")
    emails = processor.check_for_emails()
    
    print("\n--- Processing Results ---")
    print(f"Number of emails that passed the filter: {len(emails)}")
    for email in emails:
        print(f"Passed Subject: {email['subject']}")

if __name__ == '__main__':
    main()
