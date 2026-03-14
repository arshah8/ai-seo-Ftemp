#!/usr/bin/env python
"""
Email Tracking System
Tracks emails by Gmail ID to prevent duplicates and track status
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Optional

class EmailTracker:
    """Track emails by Gmail ID through the workflow"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        # Standardize on .email_tracking.json as the single source of truth
        self.tracking_file = self.vault_path / '.email_tracking.json'
        self.tracking_data = self._load()
    
    def _load(self) -> dict:
        """Load tracking data from file"""
        if self.tracking_file.exists():
            try:
                content = self.tracking_file.read_text()
                if not content.strip():
                    return {}
                return json.loads(content)
            except Exception as e:
                # Log error but return empty dict to prevent crash
                print(f"Error loading email tracking: {e}")
                return {}
        return {}
    
    def _save(self):
        """Save tracking data to file"""
        try:
            self.tracking_file.write_text(json.dumps(self.tracking_data, indent=2))
        except Exception as e:
            print(f"Error saving email tracking: {e}")
    
    def is_processed(self, gmail_id: str) -> bool:
        """Check if email was already processed"""
        # Ensure we check the current data
        return gmail_id in self.tracking_data
    
    def add_email(self, gmail_id: str, subject: str, from_email: str, date: str, content_file: Optional[str] = None):
        """Add new email to tracking"""
        if gmail_id not in self.tracking_data:
            self.tracking_data[gmail_id] = {
                'gmail_id': gmail_id,
                'subject': subject,
                'from': from_email,
                'received': date,
                'status': 'pending',
                'content_file': content_file,
                'email_sent': False,
                'email_sent_at': None,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            self._save()
            return True
        return False
    
    def update_status(self, gmail_id: str, status: str, content_file: str = None):
        """Update email status"""
        if gmail_id in self.tracking_data:
            self.tracking_data[gmail_id]['status'] = status
            if content_file:
                self.tracking_data[gmail_id]['content_file'] = content_file
            self.tracking_data[gmail_id]['updated_at'] = datetime.now().isoformat()
            self._save()
    
    def mark_email_sent(self, gmail_id: str):
        """Mark email as sent"""
        if gmail_id in self.tracking_data:
            self.tracking_data[gmail_id]['email_sent'] = True
            self.tracking_data[gmail_id]['email_sent_at'] = datetime.now().isoformat()
            self.tracking_data[gmail_id]['updated_at'] = datetime.now().isoformat()
            self._save()
    
    def get_status(self, gmail_id: str) -> Optional[str]:
        """Get current status of email"""
        if gmail_id in self.tracking_data:
            return self.tracking_data[gmail_id]['status']
        return None
    
    def get_all_by_status(self, status: str) -> list:
        """Get all emails with specific status"""
        return [
            {**data, 'id': gid} 
            for gid, data in self.tracking_data.items() 
            if data.get('status') == status
        ]
    
    def get_summary(self) -> dict:
        """Get summary of all emails by status"""
        summary = {
            'pending': 0,
            'processing': 0,
            'draft': 0,
            'approved': 0,
            'published': 0,
            'done': 0,
            'total': len(self.tracking_data)
        }
        
        for data in self.tracking_data.values():
            status = data.get('status', 'unknown')
            if status in summary:
                summary[status] += 1
        
        return summary


if __name__ == '__main__':
    # Test the tracker
    import sys
    vault_path = sys.argv[1] if len(sys.argv) > 1 else '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault'
    
    tracker = EmailTracker(vault_path)
    summary = tracker.get_summary()
    
    print("📧 Email Tracking Summary")
    print("=" * 40)
    print(f"Total Emails Tracked: {summary['total']}")
    print(f"Pending: {summary['pending']}")
    print(f"Processing: {summary['processing']}")
    print(f"Draft: {summary['draft']}")
    print(f"Approved: {summary['approved']}")
    print(f"Published: {summary['published']}")
    print(f"Done: {summary['done']}")
