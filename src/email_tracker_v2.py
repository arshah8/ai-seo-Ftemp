#!/usr/bin/env python
"""
Email Tracking System v2
Tracks emails by Gmail ID AND Thread ID to handle replies properly
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

class EmailTracker:
    """Track emails by Gmail ID and Thread ID through the workflow"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.tracking_file = self.vault_path / '.email_tracking.json'
        self.threads_file = self.vault_path / '.email_threads.json'
        self.tracking_data = self._load_tracking()
        self.threads_data = self._load_threads()
    
    def _load_tracking(self) -> dict:
        """Load tracking data from file"""
        if self.tracking_file.exists():
            try:
                return json.loads(self.tracking_file.read_text())
            except:
                return {}
        return {}
    
    def _load_threads(self) -> dict:
        """Load thread tracking data"""
        if self.threads_file.exists():
            try:
                return json.loads(self.threads_file.read_text())
            except:
                return {}
        return {}
    
    def _save_tracking(self):
        """Save tracking data to file"""
        self.tracking_file.write_text(json.dumps(self.tracking_data, indent=2))
    
    def _save_threads(self):
        """Save thread data to file"""
        self.threads_file.write_text(json.dumps(self.threads_data, indent=2))
    
    def is_processed(self, gmail_id: str) -> bool:
        """Check if email was already processed"""
        return gmail_id in self.tracking_data
    
    def is_reply(self, thread_id: str, in_reply_to: str = None) -> bool:
        """Check if this is a reply to existing thread"""
        # Check if thread exists
        if thread_id and thread_id in self.threads_data:
            return True
        
        # Check if replying to specific message
        if in_reply_to and in_reply_to in self.tracking_data:
            return True
        
        return False
    
    def add_email(self, gmail_id: str, subject: str, from_email: str, 
                  date: str, filepath: str, thread_id: str = None, 
                  in_reply_to: str = None):
        """Add new email to tracking - handles replies"""
        
        # Check if this is a reply
        if thread_id and self.is_reply(thread_id, in_reply_to):
            return self._add_reply(gmail_id, thread_id, in_reply_to, subject, date)
        
        # New thread
        if gmail_id not in self.tracking_data:
            self.tracking_data[gmail_id] = {
                'gmail_id': gmail_id,
                'thread_id': thread_id,
                'subject': subject,
                'from': from_email,
                'received': date,
                'status': 'pending',
                'content_file': filepath,
                'email_sent': False,
                'email_sent_at': None,
                'is_reply': False,
                'replies': [],
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            # Track thread
            if thread_id:
                self.threads_data[thread_id] = {
                    'thread_id': thread_id,
                    'messages': [gmail_id],
                    'status': 'pending',
                    'content_file': filepath,
                    'last_activity': datetime.now().isoformat()
                }
            
            self._save_tracking()
            self._save_threads()
            return True
        return False
    
    def _add_reply(self, gmail_id: str, thread_id: str, in_reply_to: str, 
                   subject: str, date: str) -> bool:
        """Add reply to existing thread"""
        
        # Find original message
        original_id = in_reply_to if in_reply_to in self.tracking_data else None
        if not original_id and thread_id in self.threads_data:
            # Get first message in thread
            messages = self.threads_data[thread_id].get('messages', [])
            if messages:
                original_id = messages[0]
        
        if not original_id:
            return False
        
        # Add to tracking as reply
        self.tracking_data[gmail_id] = {
            'gmail_id': gmail_id,
            'thread_id': thread_id,
            'subject': subject,
            'received': date,
            'status': 'reply',
            'is_reply': True,
            'reply_to': original_id,
            'created_at': datetime.now().isoformat()
        }
        
        # Update thread
        if thread_id and thread_id in self.threads_data:
            self.threads_data[thread_id]['messages'].append(gmail_id)
            self.threads_data[thread_id]['last_activity'] = datetime.now().isoformat()
            self.threads_data[thread_id]['has_replies'] = True
        
        self._save_tracking()
        self._save_threads()
        return True
    
    def update(self, gmail_id: str, status: str, filepath: str = None):
        """Update email status"""
        if gmail_id in self.tracking_data:
            self.tracking_data[gmail_id]['status'] = status
            if filepath:
                self.tracking_data[gmail_id]['content_file'] = filepath
            self.tracking_data[gmail_id]['updated_at'] = datetime.now().isoformat()
            
            # Update thread status too
            thread_id = self.tracking_data[gmail_id].get('thread_id')
            if thread_id and thread_id in self.threads_data:
                self.threads_data[thread_id]['status'] = status
                if filepath:
                    self.threads_data[thread_id]['content_file'] = filepath
            
            self._save_tracking()
            self._save_threads()
    
    def mark_sent(self, gmail_id: str):
        """Mark email as sent"""
        if gmail_id in self.tracking_data:
            self.tracking_data[gmail_id]['email_sent'] = True
            self.tracking_data[gmail_id]['email_sent_at'] = datetime.now().isoformat()
            self.tracking_data[gmail_id]['status'] = 'done'
            self.tracking_data[gmail_id]['updated_at'] = datetime.now().isoformat()
            
            # Update thread
            thread_id = self.tracking_data[gmail_id].get('thread_id')
            if thread_id and thread_id in self.threads_data:
                self.threads_data[thread_id]['status'] = 'done'
                self.threads_data[thread_id]['completed_at'] = datetime.now().isoformat()
            
            self._save_tracking()
            self._save_threads()
    
    def get_thread(self, thread_id: str) -> Optional[dict]:
        """Get thread data"""
        return self.threads_data.get(thread_id)
    
    def get_replies(self, gmail_id: str) -> list:
        """Get all replies to a message"""
        thread_id = self.tracking_data.get(gmail_id, {}).get('thread_id')
        if not thread_id:
            return []
        
        thread = self.threads_data.get(thread_id, {})
        message_ids = thread.get('messages', [])
        
        replies = []
        for msg_id in message_ids:
            if msg_id != gmail_id and self.tracking_data.get(msg_id, {}).get('is_reply'):
                replies.append(self.tracking_data[msg_id])
        
        return replies
    
    def get_status(self, gmail_id: str) -> Optional[str]:
        """Get current status of email"""
        if gmail_id in self.tracking_data:
            return self.tracking_data[gmail_id]['status']
        return None
    
    def get_summary(self) -> dict:
        """Get summary of all emails by status"""
        summary = {
            'pending': 0,
            'processing': 0,
            'draft': 0,
            'reply': 0,
            'published': 0,
            'done': 0,
            'total': len(self.tracking_data),
            'threads': len(self.threads_data)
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
    
    print("📧 Email Tracking Summary v2 (with Threads)")
    print("=" * 50)
    print(f"Total Emails Tracked: {summary['total']}")
    print(f"Total Threads: {summary['threads']}")
    print()
    print('Status breakdown:')
    for status, count in summary.items():
        if status not in ['total', 'threads']:
            print(f'  {status}: {count}')
