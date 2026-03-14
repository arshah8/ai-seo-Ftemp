#!/usr/bin/env python
"""
Orchestrator with PROPER Tracking
Updates status at every step to prevent token waste
"""

import os
import sys
import time
import logging
import subprocess
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import email tracker
from email_tracker import EmailTracker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('orchestrator.log')
    ]
)

logger = logging.getLogger(__name__)


class SEOContentOrchestrator:
    """Orchestrator with proper tracking"""
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Initialize tracker - CRITICAL!
        self.tracker = EmailTracker(self.vault_path)
        logger.info(f'✅ Orchestrator tracker initialized: {len(self.tracker.tracking_data)} emails tracked')
        
        # Define folders
        self.content_ideas = self.vault_path / 'Content_Ideas'
        self.drafts = self.vault_path / 'Drafts'
        self.approved = self.vault_path / 'Approved'
        self.published = self.vault_path / 'Published'
        self.done = self.vault_path / 'Done'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure folders exist
        for folder in [self.content_ideas, self.drafts, self.approved, self.published, self.done]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files
        self.processed_files = set()
        self._load_processed_files()
        
        logger.info(f'✅ Orchestrator initialized')
        logger.info(f'Vault: {self.vault_path}')
        logger.info(f'Monitoring: Content_Ideas, Approved')
    
    def _load_processed_files(self):
        """Load processed files cache"""
        cache_file = self.vault_path / '.processed_files.txt'
        if cache_file.exists():
            content = cache_file.read_text()
            self.processed_files = set(content.strip().split('\n'))
            logger.info(f'Loaded {len(self.processed_files)} processed files')
    
    def _save_processed_file(self, filepath: str):
        """Save processed file to cache"""
        cache_file = self.vault_path / '.processed_files.txt'
        with open(cache_file, 'a') as f:
            f.write(f'{filepath}\n')
        self.processed_files.add(filepath)
    
    def get_pending_items(self) -> list:
        """Get pending content ideas"""
        if not self.content_ideas.exists():
            return []
        
        pending = []
        for file in self.content_ideas.glob('*.md'):
            if str(file) not in self.processed_files:
                pending.append(file)
        
        pending.sort(key=lambda x: x.stat().st_ctime)
        return pending
    
    def extract_gmail_id(self, content: str) -> str:
        """Extract Gmail ID from content"""
        for line in content.split('\n')[:20]:
            if 'gmail_id:' in line:
                return line.split(':')[1].strip()
        return None
    
    def process_item(self, filepath: Path):
        """Process content idea WITH TRACKING"""
        logger.info(f'Processing: {filepath.name}')
        
        try:
            content = filepath.read_text()
            
            # Extract Gmail ID - CRITICAL FOR TRACKING
            gmail_id = self.extract_gmail_id(content)
            
            if gmail_id:
                # Update status to processing
                self.tracker.update_status(gmail_id, 'processing', str(filepath))
                logger.info(f'📊 Updated {gmail_id} status: processing')

            # Simple processing - just move to drafts for now
            # In production, this would call qwen Code

            # For demo, just update status to draft
            if gmail_id:
                self.tracker.update_status(gmail_id, 'draft', str(filepath))
                logger.info(f'📊 Updated {gmail_id} status: draft')

            self._save_processed_file(str(filepath))
            logger.info(f'✅ Processed: {filepath.name}')

        except Exception as e:
            logger.error(f'❌ Error processing {filepath.name}: {e}')
            if gmail_id:
                self.tracker.update_status(gmail_id, 'error', str(filepath))
    
    def check_approved_content(self):
        """Check approved folder and send emails with formatted document attachments"""
        if not self.approved.exists():
            return

        approved_files = list(self.approved.glob('*.md'))

        if not approved_files:
            return  # Nothing to send

        logger.info(f'📧 Found {len(approved_files)} file(s) in Approved - sending emails!')

        for filepath in approved_files:
            if str(filepath) in self.processed_files:
                continue

            logger.info(f'Processing approved: {filepath.name}')

            try:
                content = filepath.read_text()
                gmail_id = self.extract_gmail_id(content)

                # Extract recipient
                recipient = 'arshahdev08@gmail.com'
                recipient_name = 'Valued Client'
                for line in content.split('\n')[:20]:
                    if 'recipient_email:' in line:
                        recipient = line.split(':')[1].strip()
                    if 'recipient_name:' in line:
                        recipient_name = line.split(':')[1].strip()

                # Extract topic and create title
                topic = filepath.stem.replace('DRAFT_', '').replace('_', ' ').title()

                # Extract metadata from frontmatter
                metadata = {}
                for line in content.split('\n')[:30]:
                    if 'from:' in line:
                        metadata['from'] = line.split(':')[1].strip()
                    if 'received:' in line:
                        metadata['date'] = line.split(':')[1].strip()
                    if 'subject:' in line:
                        metadata['subject'] = line.split(':')[1].strip()
                metadata['status'] = 'completed'

                # Generate formatted HTML document
                logger.info(f'📄 Generating formatted document...')
                
                from document_formatter import DocumentFormatter
                
                formatter = DocumentFormatter()
                
                # Create formatted HTML document
                html_document = formatter.markdown_to_html(content, topic, metadata)
                
                # Save to temp file for attachment
                temp_dir = self.vault_path / 'Temp'
                temp_dir.mkdir(parents=True, exist_ok=True)
                temp_html_path = temp_dir / f"{filepath.stem}.html"
                formatter.save_html_document(html_document, temp_html_path)
                
                logger.info(f'✅ Document generated: {temp_html_path.name}')

                # Create professional email body
                email_body = formatter.create_email_body(topic, recipient_name)

                # Send email with HTML document as attachment
                logger.info(f'📧 Sending email to {recipient} with attachment...')
                
                from skills.email_send.skill import send_email
                
                result = send_email(
                    to=recipient,
                    subject=f"✅ Your Content is Ready: {topic}",
                    body=email_body,
                    attachments=[str(temp_html_path)],
                    credentials_path=os.getenv('GMAIL_CREDENTIALS_PATH')
                )

                if result['status'] == 'success':
                    logger.info(f'✅ Email sent successfully to {recipient}')
                    logger.info(f'   Message ID: {result.get("message_id")}')
                    logger.info(f'   Attachment: {temp_html_path.name}')
                    
                    # Clean up temp file
                    temp_html_path.unlink()
                    logger.info(f'🗑️ Temp file cleaned up')
                else:
                    logger.error(f'❌ Failed to send email: {result.get("error")}')
                    continue

                # Update tracking
                if gmail_id:
                    self.tracker.mark_email_sent(gmail_id)
                    logger.info(f'📊 Updated {gmail_id} status: sent')

                # MOVE to Published (not copy!)
                published_file = self.published / filepath.name
                filepath.rename(published_file)  # MOVE, not copy!
                self.processed_files.add(str(filepath))

                logger.info(f'✅ Email sent and MOVED to Published: {filepath.name}')
                logger.info(f'   Removed from Approved/, now in Published/')

            except Exception as e:
                logger.error(f'❌ Error processing approved {filepath.name}: {e}')
                import traceback
                logger.error(traceback.format_exc())
    
    def run(self):
        """Main run loop"""
        logger.info('=' * 60)
        logger.info('SEO Orchestrator with Tracking - Starting')
        logger.info('=' * 60)
        logger.info(f'Tracked emails: {len(self.tracker.tracking_data)}')
        summary = self.tracker.get_summary()
        logger.info(f'Status: {summary}')
        logger.info('')

        while True:
            try:
                # Check approved content and send emails
                self.check_approved_content()

                # Process content ideas
                pending = self.get_pending_items()

                if pending:
                    logger.info(f'Found {len(pending)} pending item(s)')

                    for item in pending:
                        self.process_item(item)
                        time.sleep(2)
                else:
                    logger.debug('⏳ No pending items - waiting...')

            except KeyboardInterrupt:
                logger.info('\n⏹️  Stopped by user')
                break
            except Exception as e:
                logger.error(f'❌ Error in loop: {e}')

            time.sleep(self.check_interval)


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault')
    check_interval = int(os.getenv('ORCHESTRATOR_INTERVAL', '30'))
    
    orchestrator = SEOContentOrchestrator(
        vault_path=vault_path,
        check_interval=check_interval
    )
    
    try:
        orchestrator.run()
    except KeyboardInterrupt:
        logger.info('Orchestrator stopped by user')
    except Exception as e:
        logger.error(f'Orchestrator crashed: {e}')


if __name__ == '__main__':
    main()
