import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent / "src"))
from skills.email_send.skill import send_email

def main():
    load_dotenv()
    creds_path = os.getenv("GMAIL_CREDENTIALS_PATH")
    
    # 1. Send email without the keyword
    res1 = send_email(
        to="app.reorank@gmail.com",
        subject="Hello this is a test",
        body="This should be ignored by the system.",
        credentials_path=creds_path
    )
    print("Sent email 1:", res1)

    # 2. Send email with the keyword
    res2 = send_email(
        to="app.reorank@gmail.com",
        subject="New Article Request for 2026",
        body="Please write about SEO tools.",
        credentials_path=creds_path
    )
    print("Sent email 2:", res2)

if __name__ == "__main__":
    main()
