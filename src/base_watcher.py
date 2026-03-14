"""
Base Watcher Class for SEO Content Writing Employee

All watcher scripts should inherit from this base class.
Watchers monitor external sources and create action files in the vault.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class BaseWatcher(ABC):
    """
    Abstract base class for all watchers.
    
    Watchers run continuously in the background, monitoring external sources
    (Gmail, Search Console, etc.) and creating action files when they detect
    new items that need processing.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: How often to check for updates (in seconds)
        """
        self.vault_path = Path(vault_path)
        self.content_ideas = self.vault_path / 'Content_Ideas'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Ensure Content_Ideas folder exists
        self.content_ideas.mkdir(parents=True, exist_ok=True)
        
    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check the external source for new items.
        
        Returns:
            List of new items to process
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: dict) -> Path:
        """
        Create a markdown action file in the Content_Ideas folder.
        
        Args:
            item: Dictionary containing item data
            
        Returns:
            Path to the created file
        """
        pass
    
    def run(self):
        """
        Main run loop for the watcher.
        
        Continuously checks for updates and creates action files.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        
        while True:
            try:
                items = self.check_for_updates()
                
                if items:
                    self.logger.info(f'Found {len(items)} new item(s) to process')
                    
                for item in items:
                    try:
                        filepath = self.create_action_file(item)
                        self.logger.info(f'Created action file: {filepath.name}')
                    except Exception as e:
                        self.logger.error(f'Error creating action file: {e}')
                        
            except Exception as e:
                self.logger.error(f'Error in watcher loop: {e}')
            
            time.sleep(self.check_interval)
    
    def sanitize_filename(self, name: str, max_length: int = 50) -> str:
        """
        Sanitize a string for use in a filename.
        
        Args:
            name: The original string
            max_length: Maximum length of the filename
            
        Returns:
            Sanitized filename
        """
        # Replace invalid characters
        invalid_chars = '<>:"/\\|？*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        
        # Truncate to max length
        if len(name) > max_length:
            name = name[:max_length]
        
        return name.strip()
