#!/usr/bin/env python
"""
Dashboard Updater - Updates Dashboard with live status
Runs every 60 seconds to keep status current
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = Path(os.getenv('VAULT_PATH', '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault'))
DASHBOARD = VAULT_PATH / 'Dashboard.md'

def get_service_status(pattern: str) -> bool:
    """Check if a service is running"""
    try:
        result = subprocess.run(
            ['pgrep', '-f', pattern],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except:
        return False

def count_files(folder: str) -> int:
    """Count files in a folder"""
    folder_path = VAULT_PATH / folder
    if not folder_path.exists():
        return 0
    return len(list(folder_path.glob('*.*')))

def get_emails_sent_count() -> int:
    """Count emails sent from logs"""
    log_file = VAULT_PATH.parent / 'logs' / 'orchestrator.log'
    if not log_file.exists():
        return 0
    
    try:
        content = log_file.read_text()
        # Count "Email sent to" occurrences
        return content.count('Email sent to arshahdev08@gmail.com')
    except:
        return 0

def get_emails_sent_log() -> str:
    """Get recent emails sent from logs"""
    log_file = VAULT_PATH.parent / 'logs' / 'orchestrator.log'
    if not log_file.exists():
        return '*No emails sent yet*'
    
    try:
        lines = log_file.read_text().split('\n')[-50:]
        emails = []
        for line in lines:
            if 'Email sent to arshahdev08@gmail.com' in line:
                if 'Message ID:' in line:
                    msg_id = line.split('Message ID: ')[-1].strip()
                    emails.append(f"- ✅ Sent (ID: {msg_id})")
        return '\n'.join(emails[-5:]) if emails else '*No emails sent yet*'
    except:
        return '*No emails sent yet*'

def get_tracking_summary() -> str:
    """Get email tracking summary"""
    try:
        sys.path.insert(0, str(VAULT_PATH.parent / 'src'))
        from email_tracker import EmailTracker
        tracker = EmailTracker(str(VAULT_PATH))
        summary = tracker.get_summary()
        
        lines = [
            f"- Pending: {summary['pending']}",
            f"- Processing: {summary['processing']}",
            f"- Draft: {summary['draft']}",
            f"- Published: {summary['published']}",
            f"- Done: {summary['done']}"
        ]
        return '\n'.join(lines)
    except:
        return '*Tracking not available*'

def get_recent_activity() -> str:
    """Get recent activity from logs"""
    activity = []
    
    # Check orchestrator log
    log_file = VAULT_PATH.parent / 'logs' / 'orchestrator.log'
    if log_file.exists():
        try:
            lines = log_file.read_text().split('\n')[-20:]
            for line in lines:
                if 'INFO' in line and ('Processing' in line or 'Created' in line or 'Detected' in line):
                    timestamp = line.split(' - ')[0] if ' - ' in line else ''
                    message = line.split('INFO - ')[-1] if 'INFO - ' in line else line
                    activity.append(f"- [{timestamp}] {message}")
        except:
            pass
    
    return '\n'.join(activity[-10:]) if activity else '*No recent activity*'

def get_currently_processing() -> str:
    """Get currently processing items"""
    processing = []

    # Check Content_Ideas folder
    ideas_folder = VAULT_PATH / 'Content_Ideas'
    if ideas_folder.exists():
        files = list(ideas_folder.glob('*.md'))
        if files:
            for f in files[:3]:
                processing.append(f"- 📄 {f.name}")

    # Check Drafts folder - WAITING FOR APPROVAL, not writing!
    drafts_folder = VAULT_PATH / 'Drafts'
    if drafts_folder.exists():
        files = list(drafts_folder.glob('*.md'))
        if files:
            for f in files[:3]:
                processing.append(f"- ⏳ {f.name} (Waiting for your approval)")

    # Check Approved folder
    approved_folder = VAULT_PATH / 'Approved'
    if approved_folder.exists():
        files = list(approved_folder.glob('*.md'))
        if files:
            for f in files[:3]:
                processing.append(f"- 📧 {f.name} (Sending email...)")

    return '\n'.join(processing) if processing else '*Nothing processing right now*'

def update_dashboard():
    """Update the Dashboard with current status"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Get service status
    gmail_running = get_service_status('gmail_email_processor.py')
    orchestrator_running = get_service_status('orchestrator.py')
    
    # Get file counts
    inbox_count = count_files('Inbox')
    ideas_count = count_files('Content_Ideas')
    drafts_count = count_files('Drafts')
    approved_count = count_files('Approved')
    published_count = count_files('Published')
    done_count = count_files('Done')
    
    # Get email stats
    emails_sent_count = get_emails_sent_count()
    emails_sent_log = get_emails_sent_log()
    tracking_summary = get_tracking_summary()
    
    # Determine status
    gmail_status = '🟢 RUNNING' if gmail_running else '🔴 STOPPED'
    orchestrator_status = '🟢 RUNNING' if orchestrator_running else '🔴 STOPPED'
    email_status = '🟢 READY' if orchestrator_running else '🔴 STOPPED'
    
    # Dynamic activity based on counts
    gmail_activity = 'Checking Gmail...' if gmail_running else 'Stopped'
    orchestrator_activity = 'Processing content...' if orchestrator_running and (ideas_count > 0 or drafts_count > 0) else 'Waiting for content'
    email_activity = 'Sending emails...' if approved_count > 0 else 'Waiting for approved content'
    
    # Dynamic descriptions based on counts
    inbox_desc = 'Emails waiting' if inbox_count > 0 else 'Empty'
    ideas_desc = 'Being processed' if ideas_count > 0 else 'Empty'
    drafts_desc = 'Waiting for your approval' if drafts_count > 0 else 'Empty'
    approved_desc = 'Ready to email' if approved_count > 0 else 'Empty'
    published_desc = 'Emailed & completed' if published_count > 0 else 'Empty'
    done_desc = 'Archived' if done_count > 0 else 'Empty'
    
    # Get activity
    recent_activity = get_recent_activity()
    currently_processing = get_currently_processing()
    
    # Create dashboard content
    dashboard = f"""# 🎯 SEO Content Writing Employee - LIVE Dashboard

## 🔴 LIVE STATUS - Real-Time

**Last Updated:** {timestamp}

| Component | Status | Current Activity |
|-----------|--------|------------------|
| **Gmail Watcher** | {gmail_status} | {gmail_activity} |
| **Orchestrator** | {orchestrator_status} | {orchestrator_activity} |
| **Email Sender** | {email_status} | {email_activity} |
| **System** | 🟢 ONLINE | Running 24/7 |

---

## 📧 EMAIL SENDING STATUS

### 📤 Email Queue

| Status | Count | Description |
|--------|-------|-------------|
| **In Inbox** | {inbox_count} | {inbox_desc} |
| **In Content Ideas** | {ideas_count} | {ideas_desc} |
| **In Drafts** | {drafts_count} | ⏳ {drafts_desc} |
| **In Approved** | {approved_count} | {approved_desc} |
| **Emails Sent Today** | {emails_sent_count} | ✅ Delivered |

### 📊 Recent Emails Sent

{emails_sent_log}

### 📊 Email Tracking by Status

{tracking_summary}

---

## 📁 FOLDER STATUS

| Folder | Files | Status |
|--------|-------|--------|
| **📥 Inbox/** | {inbox_count} | {inbox_desc} |
| **💡 Content_Ideas/** | {ideas_count} | {ideas_desc} |
| **✏️ Drafts/** | {drafts_count} | ⏳ {drafts_desc} |
| **⏳ Approved/** | {approved_count} | {approved_desc} |
| **✅ Published/** | {published_count} | {published_desc} |
| **📁 Done/** | {done_count} | {done_desc} |

---

## 📈 RECENT ACTIVITY

{recent_activity}

---

## 🎯 CURRENTLY PROCESSING

{currently_processing}

---

## 📧 QUICK TEST - Send Email Now!

**To:** developmentemail76@gmail.com  
**Subject:** Write an article about [your topic]

**Example:**
```
Subject: Write an article about AI SEO tools
Body: Please create content about AI SEO tools for 2026.
```

**What happens:**
1. ✅ Email detected (30 seconds)
2. ✅ Content created (1-2 minutes)
3. ✅ Email sent back to you! (automatic)

---

## 🔧 QUICK COMMANDS

### Check Status
```bash
./check_status.sh
```

### View Logs
```bash
# Gmail Watcher
tail -f logs/gmail_watcher.log

# Orchestrator & Email Sending
tail -f logs/orchestrator.log | grep -E "(Email|sent|Approved)"
```

### Check Service Status
```bash
pgrep -f gmail_email_processor.py && echo "✅ Gmail Running"
pgrep -f orchestrator.py && echo "✅ Orchestrator Running"
```

---

## 📞 SYSTEM INFO

- **Vault:** `/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault`
- **Email:** developmentemail76@gmail.com
- **Recipient:** arshahdev08@gmail.com
- **Check Interval:** 30 seconds
- **Email Sending:** ✅ AUTOMATIC
- **Status:** ONLINE 24/7

---

*Auto-refreshes every 60 seconds*  
*Dashboard Updater: Running*
"""
    
    # Write dashboard
    DASHBOARD.write_text(dashboard)
    print(f"✅ Markdown Dashboard updated at {timestamp}")

    # Also create HTML dashboard
    try:
        from html_dashboard import HTMLDashboardGenerator
        html_generator = HTMLDashboardGenerator(str(VAULT_PATH))
        html_generator.update()
        print(f"✅ HTML Dashboard updated at {timestamp}")
    except ImportError as e:
        print(f"⚠️  HTML Dashboard not available: {e}")
    except Exception as e:
        print(f"⚠️  HTML Dashboard error: {e}")

    # Also create a simple status file
    status_file = VAULT_PATH / '.status.json'
    status_data = {
        'timestamp': timestamp,
        'gmail_running': gmail_running,
        'orchestrator_running': orchestrator_running,
        'inbox_count': inbox_count,
        'ideas_count': ideas_count,
        'drafts_count': drafts_count,
        'approved_count': approved_count,
        'published_count': published_count,
        'emails_sent_count': emails_sent_count
    }

    import json
    status_file.write_text(json.dumps(status_data, indent=2))
    print(f"✅ Status JSON updated")

if __name__ == '__main__':
    update_dashboard()
