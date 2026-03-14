"""
File System Watcher for SEO Content Writing Employee

Monitors a drop folder for new files that could trigger content creation.
This is useful for testing and for manually adding topic ideas.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher

logger = logging.getLogger(__name__)


class ContentDropHandler(FileSystemEventHandler):
    """
    Handles file creation events in the drop folder.
    
    When a new file is created, it creates a corresponding action file
    in the Content_Ideas folder.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize the handler.
        
        Args:
            vault_path: Path to the Obsidian vault
        """
        super().__init__()
        self.vault_path = Path(vault_path)
        self.content_ideas = self.vault_path / 'Content_Ideas'
        self.drop_folder = self.vault_path / 'Inbox'
        
        # Ensure folders exist
        self.content_ideas.mkdir(parents=True, exist_ok=True)
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        logger.info(f'ContentDropHandler initialized')
        logger.info(f'Drop folder: {self.drop_folder}')
        logger.info(f'Content ideas folder: {self.content_ideas}')
    
    def sanitize_filename(self, name: str, max_length: int = 50) -> str:
        """Sanitize a string for use in a filename."""
        invalid_chars = '<>:"/\\|？*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        
        if len(name) > max_length:
            name = name[:max_length]
        
        return name.strip()
    
    def on_created(self, event):
        """
        Called when a file is created.
        
        Args:
            event: File system event
        """
        if event.is_directory:
            return
        
        source_path = Path(event.src_path)
        
        # Only process files in the drop folder
        if source_path.parent != self.drop_folder:
            return
        
        # Skip hidden files and non-text files
        if source_path.name.startswith('.'):
            return
        
        valid_extensions = ['.txt', '.md', '.markdown']
        if source_path.suffix.lower() not in valid_extensions:
            return
        
        logger.info(f'New file detected: {source_path.name}')
        
        try:
            # Read the file content
            content = source_path.read_text()
            
            # Create action file
            self.create_action_file(source_path, content)
            
            # Move original file to Done folder
            done_folder = self.vault_path / 'Done' / 'Inbox_Archive'
            done_folder.mkdir(parents=True, exist_ok=True)
            destination = done_folder / source_path.name
            source_path.rename(destination)
            
            logger.info(f'Processed file: {source_path.name} -> {destination}')
            
        except Exception as e:
            logger.error(f'Error processing file {source_path.name}: {e}')
    
    def create_action_file(self, source_path: Path, content: str):
        """
        Create a markdown action file for the dropped content.
        
        Args:
            source_path: Path to the source file
            content: Content of the source file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = self.sanitize_filename(source_path.stem)
        filename = f"TOPIC_{timestamp}_{safe_name}.md"
        filepath = self.content_ideas / filename
        
        action_content = f"""---
type: topic_drop
source: file_system
original_file: {source_path.name}
created: {datetime.now().isoformat()}
priority: medium
status: pending
---

# Topic Idea: {source_path.stem.replace('_', ' ').title()}

## Source
File dropped in Inbox: `{source_path.name}`

## Content
{content}

## Suggested Actions
- [ ] Review topic idea
- [ ] Research keyword potential
- [ ] Create content brief if viable
- [ ] Add to content calendar or archive

## Notes
_Add your analysis and decision here_

---
*Created by File System Watcher*
*Original file archived in /Done/Inbox_Archive/*
"""
        
        filepath.write_text(action_content)
        logger.info(f'Created action file: {filepath.name}')


class FileSystemWatcher(BaseWatcher):
    """
    Watches a folder for new files using watchdog.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 10):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Check interval (not used, watchdog is event-driven)
        """
        super().__init__(vault_path, check_interval)
        self.observer = None
    
    def run(self):
        """
        Start the file system watcher.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Watching folder: {self.vault_path / "Inbox"}')
        
        event_handler = ContentDropHandler(str(self.vault_path))
        
        self.observer = Observer()
        self.observer.schedule(
            event_handler,
            str(self.vault_path / 'Inbox'),
            recursive=False
        )
        
        self.observer.start()
        self.logger.info('File System Watcher is running...')
        
        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info('File System Watcher stopped by user')
            self.observer.stop()
        
        self.observer.join()


def main():
    """Main entry point for running the File System Watcher."""
    import os
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Get configuration from environment
    vault_path = os.getenv('VAULT_PATH', '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault')
    
    # Create and run watcher
    watcher = FileSystemWatcher(vault_path=vault_path)
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        logger.info('File System Watcher stopped by user')
    except Exception as e:
        logger.error(f'File System Watcher crashed: {e}')


if __name__ == '__main__':
    main()
