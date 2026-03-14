"""
Enhanced Orchestrator for SEO Content Writing Employee

Monitors Content_Ideas folder and triggers qwen Code to process items.
Uses Agent Skills for intelligent, reusable workflows.
"""

import os
import sys
import time
import logging
import subprocess
import re
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import email tracker
from email_tracker import EmailTracker
from docx_generator import DocxGenerator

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
    """
    Orchestrates the SEO Content Writing Employee workflow.
    
    Uses Agent Skills for intelligent, reusable task execution.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 30):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: How often to check for new items (in seconds)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Import skill executor
        try:
            from skills.skill_loader import SkillExecutor
            self.skill_executor = SkillExecutor(str(vault_path))
            logger.info('Skill executor loaded successfully')
        except Exception as e:
            logger.warning(f'Could not load skill executor: {e}')
            self.skill_executor = None
        
        # Initialize email tracker
        self.tracker = EmailTracker(str(vault_path))
        self.docx_gen = DocxGenerator()
        
        # Define folders
        self.content_ideas = self.vault_path / 'Content_Ideas'
        self.content_briefs = self.vault_path / 'Content_Briefs'
        self.drafts = self.vault_path / 'Drafts'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.published = self.vault_path / 'Published'
        self.done = self.vault_path / 'Done'
        self.inbox = self.vault_path / 'Inbox'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure all folders exist
        for folder in [self.content_ideas, self.content_briefs, self.drafts,
                       self.pending_approval, self.approved, self.published, self.done, self.inbox]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files
        self.processed_files = set()
        self.processed_approved = set()  # Track approved files that have been sent
        self._load_processed_files()
        
        logger.info(f'Enhanced Orchestrator initialized with Skills')
        logger.info(f'Vault path: {self.vault_path}')
        logger.info(f'Monitoring: Content_Ideas, Approved folders')
    
    def _load_processed_files(self):
        """Load previously processed files from cache."""
        cache_file = self.vault_path / '.processed_files.txt'
        if cache_file.exists():
            try:
                content = cache_file.read_text()
                self.processed_files = set(content.strip().split('\n'))
                logger.info(f'Loaded {len(self.processed_files)} processed files')
            except Exception as e:
                logger.warning(f'Could not load processed files cache: {e}')
                self.processed_files = set()
    
    def _save_processed_file(self, filepath: str):
        """Save a processed file to the cache."""
        cache_file = self.vault_path / '.processed_files.txt'
        with open(cache_file, 'a') as f:
            f.write(f'{filepath}\n')
        self.processed_files.add(filepath)
    
    def get_pending_items(self) -> list:
        """Get list of pending items in Content_Ideas folder."""
        if not self.content_ideas.exists():
            return []
        
        pending = []
        for file in self.content_ideas.glob('*.md'):
            if str(file) not in self.processed_files:
                pending.append(file)
        
        pending.sort(key=lambda x: x.stat().st_ctime)
        return pending
    
    def detect_content_type(self, content: str) -> str:
        """
        Detect the type of content request.
        
        Args:
            content: Content of the idea file
            
        Returns:
            Type: 'keyword_research', 'content_writing', 'content_optimization', or 'general'
        """
        content_lower = content.lower()
        
        # Keyword research indicators
        keyword_indicators = [
            'keyword research', 'find keywords', 'keyword difficulty',
            'search volume', 'kd score', 'keyword opportunities',
            'what keywords', 'target keyword', 'keyword strategy'
        ]
        
        # Content writing indicators
        writing_indicators = [
            'write an article', 'write a post', 'create content',
            'blog post', 'write about', 'article about',
            'guide about', 'tutorial on', 'how to write'
        ]
        
        # Content optimization indicators
        optimization_indicators = [
            'optimize', 'improve seo', 'seo optimization',
            'meta description', 'title tag', 'heading optimization',
            'content refresh', 'update content', 'improve ranking'
        ]
        
        # Score each type
        keyword_score = sum(1 for indicator in keyword_indicators if indicator in content_lower)
        writing_score = sum(1 for indicator in writing_indicators if indicator in content_lower)
        optimization_score = sum(1 for indicator in optimization_indicators if indicator in content_lower)
        
        # Determine type
        max_score = max(keyword_score, writing_score, optimization_score)
        
        if max_score == 0:
            return 'general'
        elif keyword_score == max_score:
            return 'keyword_research'
        elif writing_score == max_score:
            return 'content_writing'
        elif optimization_score == max_score:
            return 'content_optimization'
        else:
            return 'general'
    
    def process_item(self, filepath: Path):
        """
        Process a single content idea using Skills.
        
        Args:
            filepath: Path to the content idea file
        """
        logger.info(f'Processing: {filepath.name}')
        
        try:
            # Read the content idea
            content = filepath.read_text()
            
            # Check if email delivery is requested
            send_email = 'send_email_on_complete: true' in content.lower() or 'email on complete: yes' in content.lower()
            recipient_email = self._extract_recipient_email(content)
            
            # Detect content type
            content_type = self.detect_content_type(content)
            logger.info(f'Detected content type: {content_type}')
            logger.info(f'Email delivery requested: {send_email}')
            if send_email and recipient_email:
                logger.info(f'Will send email to: {recipient_email}')
            
            # Extract topic from filename or content
            topic = self.extract_topic(filepath, content)

            # Execute skill if available
            if self.skill_executor:
                # Determine flow based on content type
                if content_type in ['content_writing', 'general']:
                    logger.info(f'Starting full SEO content pipeline for topic: {topic}')
                    
                    # 1. Keyword Research
                    logger.info('Step 1/3: Executing Keyword Research')
                    kr_params = {
                        'topic': topic,
                        'priority': 'high' if 'high' in content.lower() else 'medium',
                        'source_file': str(filepath)
                    }
                    kr_success = self.skill_executor.execute_with_qwen('keyword_research', kr_params)
                    
                    if not kr_success:
                        logger.warning('Keyword research failed, but continuing to SERP analysis')
                    
                    # 2. SERP Checking
                    logger.info('Step 2/3: Executing SERP Checking')
                    serp_params = {
                        'topic': topic,
                        'priority': kr_params['priority'],
                        'keyword_brief': f'Content_Briefs/KEYWORD_BRIEF_{self.extract_topic(filepath, content).replace(" ", "_").lower()}.md'
                    }
                    serp_success = self.skill_executor.execute_with_qwen('serp_checking', serp_params)
                    
                    if not serp_success:
                        logger.warning('SERP checking failed, but continuing to content writing')
                    
                    # 3. Content Writing
                    logger.info('Step 3/3: Executing Content Writing')
                    write_params = {
                        'topic': topic,
                        'priority': kr_params['priority'],
                        'brief_file': serp_params['keyword_brief'],
                        'serp_report': f'Content_Briefs/SERP_ANALYSIS_{self.extract_topic(filepath, content).replace(" ", "_").lower()}.md'
                    }
                    success = self.skill_executor.execute_with_qwen('content_writing', write_params)

                else:
                    # Map other content types to single skills
                    skill_map = {
                        'keyword_research': 'keyword_research',
                        'content_optimization': 'content_optimization'
                    }
                    skill_name = skill_map.get(content_type, 'keyword_research')
                    
                    logger.info(f'Executing single skill: {skill_name} for topic: {topic}')
                    
                    params = {
                        'topic': topic,
                        'priority': 'high' if 'high' in content.lower() else 'medium',
                        'source_file': str(filepath)
                    }
                    
                    if skill_name == 'content_optimization':
                        params['target_keyword'] = topic
                        
                    success = self.skill_executor.execute_with_qwen(skill_name, params)

                if success:
                    self._update_dashboard('processed', filepath.name, content_type)
                    self._save_processed_file(str(filepath))
                    logger.info(f'✓ Successfully processed: {filepath.name}')

                    # Move original file to Done folder (cleanup Content_Ideas)
                    done_folder = self.vault_path / 'Done'
                    done_folder.mkdir(parents=True, exist_ok=True)
                    done_file = done_folder / filepath.name
                    filepath.rename(done_file)
                    logger.info(f'📁 Moved to Done: {filepath.name}')

                    # Send email if requested
                    if send_email and recipient_email:
                        logger.info(f'Sending completion email to: {recipient_email}')
                        self._send_completion_email(recipient_email, filepath.name, topic, content_type)
                else:
                    logger.warning(f'Skill execution failed for: {filepath.name}')
            else:
                # Fallback to direct qwen Code
                logger.warning('Skill executor not available, using fallback')
                self._process_with_fallback(filepath, content, content_type)
        
        except Exception as e:
            logger.error(f'Error processing {filepath.name}: {e}')
            self._update_dashboard('error', filepath.name, str(e))
    
    def _extract_recipient_email(self, content: str) -> str:
        """Extract recipient email from content."""
        import re
        
        # Look for recipient_email or to_email in frontmatter or content
        patterns = [
            r'recipient_email:\s*([^\s\n]+)',
            r'to_email:\s*([^\s\n]+)',
            r'send to:\s*([^\s\n]+)',
            r'email to:\s*([^\s\n]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                email = match.group(1).strip()
                # Basic email validation
                if '@' in email and '.' in email:
                    return email
        
        return None
    
    def _send_completion_email(self, to_email: str, filename: str, topic: str, content_type: str):
        """
        Send completion email automatically.
        
        Args:
            to_email: Recipient email address
            filename: Name of processed file
            topic: Content topic
            content_type: Type of content created
        """
        try:
            from skills.email_send.skill import send_email
            
            # Create email body
            subject = f"✅ Content Complete: {topic}"
            
            body = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6;">

<h2>✅ Content Creation Complete!</h2>

<p>Your content has been successfully generated and is ready for review.</p>

<h3>📊 Content Summary</h3>
<ul>
    <li><strong>Topic:</strong> {topic}</li>
    <li><strong>Content Type:</strong> {content_type.replace('_', ' ').title()}</li>
    <li><strong>File:</strong> {filename}</li>
    <li><strong>Status:</strong> Ready for Review</li>
</ul>

<h3>📁 Where to Find Your Content</h3>
<p>All files are in your Obsidian vault:</p>
<ul>
    <li><strong>Content Briefs:</strong> <code>Content_Briefs/</code></li>
    <li><strong>Drafts:</strong> <code>Drafts/</code></li>
    <li><strong>For Review:</strong> <code>Pending_Approval/</code></li>
</ul>

<h3>🎯 Next Steps</h3>
<ol>
    <li>Open Obsidian and navigate to your vault</li>
    <li>Review the content in <code>Pending_Approval/</code> folder</li>
    <li>Move to <code>Approved/</code> to publish or <code>Rejected/</code> for changes</li>
</ol>

<h3>📊 Performance Prediction</h3>
<p>Based on keyword research and SEO optimization:</p>
<ul>
    <li>Month 1: Initial ranking (position 40-60)</li>
    <li>Month 3: Top 30 (position 20-30)</li>
    <li>Month 6: Top 10 (position 8-12)</li>
</ul>

<hr>
<p style="color: #666; font-size: 12px;">
<em>Generated by SEO Content Writing Employee<br>
Created: {datetime.now().strftime('%Y-%m-%d %H:%M')}</em>
</p>

</body>
</html>
            """
            
            # Send email
            result = send_email(
                to=to_email,
                subject=subject,
                body=body,
                credentials_path=os.getenv('GMAIL_CREDENTIALS_PATH')
            )
            
            if result['status'] == 'success':
                logger.info(f'✅ Email sent to {to_email}, Message ID: {result["message_id"]}')
                
                # Log email activity
                from skills.email_send.skill import log_email_activity
                log_email_activity(self.vault_path, result)
            else:
                logger.error(f'❌ Failed to send email: {result.get("error", "Unknown error")}')
                
        except Exception as e:
            logger.error(f'Error sending email: {e}')
    
    def _create_type_specific_prompt(self, filepath: Path, content: str, content_type: str) -> str:
        """
        Create a specialized prompt based on content type.
        
        Args:
            filepath: Path to the content idea file
            content: Content of the file
            content_type: Detected content type
            
        Returns:
            Specialized prompt for qwen Code
        """
        
        base_context = f"""You are the SEO Content Writing Employee. You are an expert SEO content creator, keyword researcher, and content optimizer.

VAULT PATH: {self.vault_path}
FILE: {filepath.name}
CONTENT TYPE: {content_type}

IMPORTANT GUIDELINES:
1. Always follow the Content_Handbook.md for quality standards
2. Align with Content_Strategy.md for Q1 2026 goals
3. Log all actions in the file
4. Move processed files to /Done folder when complete

"""
        
        if content_type == 'keyword_research':
            return f"""{base_context}
TASK: Keyword Research and Analysis

CONTENT IDEA:
{content}

YOUR WORKFLOW:
1. Read the keyword research request above
2. Read Content_Strategy.md to understand target keywords and strategy
3. Perform keyword research:
   - Identify primary keyword and search intent
   - Find 10-15 related keywords and LSI terms
   - Analyze keyword difficulty (KD) and search volume
   - Identify quick win opportunities (KD < 30)
   - Analyze top 10 ranking pages for competition
4. Create a comprehensive Keyword Research Report in /Content_Briefs/ folder with:
   * Primary keyword with metrics
   * Related keywords table
   * Search intent analysis
   * Competition analysis
   * Content recommendations
   * Internal linking suggestions
5. Update Dashboard.md with findings
6. Move original file to /Done/

Start by reading the Content_Strategy.md, then perform the keyword research step by step.
"""
        
        elif content_type == 'content_writing':
            return f"""{base_context}
TASK: SEO Content Creation

CONTENT IDEA:
{content}

YOUR WORKFLOW:
1. Read the content request above
2. Read Content_Handbook.md for writing guidelines
3. Read Content_Strategy.md for strategic alignment
4. Create a Content Brief first in /Content_Briefs/:
   * Target keyword and related terms
   * Search intent analysis
   * Competitor analysis (top 5 ranking pages)
   * Suggested outline with H2/H3 structure
   * Word count recommendation (1500-3000 based on competition)
   * Internal linking opportunities
   * Meta description draft
5. After creating the brief, ask for approval before writing full content
6. Update Dashboard.md with the new brief
7. Move original file to /Done/

Start by reading Content_Handbook.md and Content_Strategy.md, then create the content brief.
"""
        
        elif content_type == 'content_optimization':
            return f"""{base_context}
TASK: Content SEO Optimization

CONTENT IDEA:
{content}

YOUR WORKFLOW:
1. Read the optimization request above
2. Read Content_Handbook.md for SEO standards
3. Analyze the content for optimization opportunities:
   * Title tag and meta description
   * Header structure (H1, H2, H3)
   * Keyword placement and density
   * Internal linking opportunities
   * External authoritative links
   * Image alt text
   * Readability and structure
   * Featured snippet optimization
4. Create an Optimization Report in /Content_Briefs/:
   * Current SEO score
   * Issues found (critical, warning, informational)
   * Specific recommendations with examples
   * Priority action items
5. If content URL is provided, create specific recommendations
6. Update Dashboard.md with findings
7. Move original file to /Done/

Start by analyzing the content against the Content_Handbook standards.
"""
        
        else:  # general
            return f"""{base_context}
TASK: Content Idea Analysis and Processing

CONTENT IDEA:
{content}

YOUR WORKFLOW:
1. Read the content idea above
2. Read Content_Handbook.md and Content_Strategy.md
3. Analyze the idea:
   * Is it viable for content creation?
   * What type of content is needed?
   * What is the search intent?
   * What keywords should be targeted?
4. If viable:
   * Create a Content Brief in /Content_Briefs/
   * Include keyword research, outline, and recommendations
   * Update Dashboard.md
5. If not viable:
   * Add notes explaining why
   * Archive in /Done/
6. Move original file to /Done/

Start by reading the guidelines, then analyze and process the idea.
"""
    
    def _run_qwen_code(self, prompt: str) -> bool:
        """Run qwen Code with the given prompt."""
        try:
            vault_dir = str(self.vault_path)
            
            # Create a temporary prompt file
            prompt_file = self.vault_path / '.current_prompt.txt'
            prompt_file.write_text(prompt)
            
            cmd = [
                'qwen',
                '--prompt',
                prompt,
                '--cwd',
                vault_dir,
                '-y'
            ]
            
            logger.info(f'Running qwen Code...')
            
            result = subprocess.run(
                cmd,
                cwd=vault_dir,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout for complex tasks
            )
            
            if result.returncode == 0:
                logger.info('qwen Code completed successfully')
                return True
            else:
                logger.error(f'qwen Code failed with code {result.returncode}')
                logger.error(f'Stderr: {result.stderr}')
                return False
        
        except subprocess.TimeoutExpired:
            logger.error('qwen Code timed out after 10 minutes')
            return False
        except FileNotFoundError:
            logger.error('qwen Code not found. Install: npm install -g @anthropic/qwen-code')
            return False
        except Exception as e:
            logger.error(f'Error running qwen Code: {e}')
            return False
    
    def _update_dashboard(self, action: str, item: str, content_type: str = None, error: str = None):
        """Update the Dashboard.md with recent activity."""
        try:
            if not self.dashboard.exists():
                logger.warning('Dashboard.md not found')
                return
            
            content = self.dashboard.read_text()
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
            
            if action == 'processed':
                activity_line = f'- [{timestamp}] ✅ Processed [{content_type}]: {item}\n'
            elif action == 'error':
                activity_line = f'- [{timestamp}] ❌ ERROR: {item} - {error}\n'
            else:
                activity_line = f'- [{timestamp}] {action}: {item}\n'
            
            lines = content.split('\n')
            new_lines = []
            inserted = False
            
            for i, line in enumerate(lines):
                new_lines.append(line)
                if '## 📈 Recent Activity' in line and not inserted:
                    new_lines.append(activity_line)
                    inserted = True
            
            if not inserted:
                # If section doesn't exist, create it at the end
                if not any('Recent Activity' in line for line in new_lines):
                    new_lines.append('')
                    new_lines.append('## 📈 Recent Activity')
                    new_lines.append('')
                new_lines.append(activity_line)
                inserted = True

            self.dashboard.write_text('\n'.join(new_lines))
            logger.info('Dashboard updated')
        
        except Exception as e:
            logger.error(f'Error updating dashboard: {e}')
    
    def extract_topic(self, filepath: Path, content: str) -> str:
        """Extract topic from content or filename."""
        topic = None
        
        # 1. Try to extract from content first (most reliable)
        if 'Topic:' in content:
            topic = content.split('Topic:')[1].split('\n')[0].strip()
        elif '**Topic:**' in content:
            topic = content.split('**Topic:**')[1].split('\n')[0].strip()
        
        # 2. Fallback to filename if no topic in content
        if not topic:
            name = filepath.stem
            # Remove common system prefixes
            for prefix in ['DEMO_', 'TOPIC_', 'GMAIL_', 'MANUAL_', 'EMAIL_']:
                if name.startswith(prefix):
                    name = name[len(prefix):]
            topic = name.replace('_', ' ').strip()
        
        # 3. Last fallback if everything is empty
        if not topic:
            topic = "SEO Content"
            
        return topic.title()
    
    def _process_with_fallback(self, filepath: Path, content: str, content_type: str):
        """Fallback processing without skills."""
        prompt = self._create_type_specific_prompt(filepath, content, content_type)
        result = self._run_qwen_code(prompt)
        
        if result:
            self._update_dashboard('processed', filepath.name, content_type)
            self._save_processed_file(str(filepath))
            logger.info(f'✓ Successfully processed (fallback): {filepath.name}')
    
    def check_approved_content(self):
        """Check for approved content and send emails"""
        if not self.approved.exists():
            return
        
        approved_files = list(self.approved.glob('*.md'))
        
        for filepath in approved_files:
            if str(filepath) in self.processed_approved:
                continue
            
            logger.info(f'Found approved content: {filepath.name}')
            
            try:
                # Read the draft content
                content = filepath.read_text()
                
                # Extract email recipient from frontmatter (check multiple common fields)
                recipient_email = None
                metadata_lines = content.split('\n')[:30] # Check first 30 lines
                
                # Field patterns to check for recipient
                recipient_fields = ['recipient_email:', 'from:', 'sender:']
                
                for line in metadata_lines:
                    for field in recipient_fields:
                        if field in line.lower():
                            parts = line.split(':', 1)
                            if len(parts) > 1:
                                value = parts[1].strip()
                                # Basic email validation attempt (must contain @)
                                if '@' in value:
                                    # Handle names with emails: "Name <email@example.com>"
                                    if '<' in value and '>' in value:
                                        recipient_email = value.split('<')[1].split('>')[0].strip()
                                    else:
                                        recipient_email = value
                                    break
                    if recipient_email:
                        break
                
                if not recipient_email:
                    logger.warning(f'⚠️ No recipient found for {filepath.name}, falling back to default')
                    recipient_email = 'arshahdev08@gmail.com'
                
                # Extract topic
                topic = self.extract_topic(filepath, content)
                
                # Send email with content
                self._send_content_email(recipient_email, filepath, topic, content)
                
                # Move to Published
                published_file = self.published / filepath.name
                filepath.rename(published_file)
                self.processed_approved.add(str(filepath))
                
                logger.info(f'✅ Email sent and moved to Published: {filepath.name}')
                self._update_dashboard('published', filepath.name)
                
            except Exception as e:
                logger.error(f'Error processing approved file {filepath.name}: {e}')
    
    def _sanitize_display_topic(self, topic: str) -> str:
        """Clean up topic for professional display (remove Draft IDs, timestamps, etc.)"""
        # Remove "Draft YYYYMMDD HHMMSS" or similar patterns
        clean_topic = re.sub(r'(?i)Draft\s+\d{8}\s+\d{6}', '', topic)
        # Remove "Re Write Me", "no_subject", and "Content" indicators
        clean_topic = re.sub(r'(?i)(Re\s*Write\s*Me|no_subject|Content)', '', clean_topic)
        # Replace all types of dashes (hyphen, en-dash, em-dash) and underscores with spaces
        clean_topic = re.sub(r'[\-_—–]+', ' ', clean_topic)
        # Collapse multiple spaces into single space
        clean_topic = re.sub(r'\s+', ' ', clean_topic).strip()
        # Ensure it's not empty if everything was filtered
        if not clean_topic:
            return "Professional SEO Content"
        # Title case for professional appearance
        return clean_topic.title()

    def _send_content_email(self, to_email: str, filepath: Path, topic: str, content: str):
        """Send content via email"""
        try:
            from skills.email_send.skill import send_email
            
            # Sanitize topic for professional display
            display_topic = self._sanitize_display_topic(topic)
            
            # Create professional subject using the topic
            subject = display_topic
            
            # Extract word count if available
            word_count = "Unknown"
            if 'word_count:' in content:
                for line in content.split('\n')[:20]:
                    if 'word_count:' in line:
                        word_count = line.split(':')[1].strip()
                        break
            
            # Generate DOCX
            docx_filename = Path(filepath.name).with_suffix('.docx').name
            docx_path = self.vault_path / 'temp' / docx_filename
            docx_path.parent.mkdir(parents=True, exist_ok=True)
            self.docx_gen.from_markdown(content, docx_path)

            body = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">

<div style="max-width: 600px; margin: 0 auto; border: 1px solid #eee; padding: 30px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.05);">
    <h2 style="color: #1a5f7a; border-bottom: 3px solid #1a5f7a; padding-bottom: 12px; margin-top: 0;">🚀 Your Professional Content is Ready</h2>
    
    <p>We are pleased to inform you that your SEO-optimized content for <strong>"{display_topic}"</strong> has been successfully generated and is attached as a fully formatted DOCX file.</p>
    
    <div style="background: #fdfdfd; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px; margin: 25px 0;">
        <h3 style="margin-top: 0; color: #1a5f7a; font-size: 18px;">📊 Content Delivery Summary</h3>
        <table style="width: 100%; border-collapse: collapse;">
            <tr style="border-bottom: 1px solid #f0f0f0;">
                <td style="padding: 10px 0; color: #666;"><strong>Primary Topic:</strong></td>
                <td style="color: #333;">{display_topic}</td>
            </tr>
            <tr style="border-bottom: 1px solid #f0f0f0;">
                <td style="padding: 10px 0; color: #666;"><strong>Word Count:</strong></td>
                <td style="color: #333;">{word_count} words</td>
            </tr>
            <tr>
                <td style="padding: 10px 0; color: #666;"><strong>Delivery Format:</strong></td>
                <td style="color: #333;">Microsoft Word (.docx)</td>
            </tr>
        </table>
    </div>

    <h3 style="color: #1a5f7a;">✨ Key Deliverables Included:</h3>
    <ul style="padding-left: 20px; color: #444;">
        <li>High-Quality, Ready-to-Publish SEO Content</li>
        <li>Optimized Heading Hierarchy (H1 — H4)</li>
        <li>Professionally Formatted Data Tables</li>
        <li>Strategic Keyword Placement</li>
        <li>Clean, Professional Document Structure</li>
    </ul>

    <div style="background: #e7f3f7; padding: 15px; border-radius: 8px; margin-top: 25px; border-left: 4px solid #1a5f7a;">
        <p style="margin: 0; color: #1a5f7a;"><strong>Action Required:</strong> Please review the attached DOCX file. The content is fully formatted and prepared for immediate use on your platform.</p>
    </div>

    <hr style="border: 0; border-top: 1px solid #eee; margin: 40px 0;">
    
    <p style="color: #999; font-size: 12px; text-align: center; margin-bottom: 0;">
        Delivered via Autonomous Content Operations<br>
        {datetime.now().strftime('%B %d, %Y')}
    </p>
</div>

</body>
</html>
            """
            
            # Send email with attachment
            result = send_email(
                to=to_email,
                subject=subject,
                body=body,
                attachments=[str(docx_path)],
                credentials_path=os.getenv('GMAIL_CREDENTIALS_PATH')
            )
            
            # Clean up temp DOCX
            if docx_path.exists():
                try:
                    docx_path.unlink()
                except:
                    pass
            
            if result['status'] == 'success':
                logger.info(f'✅ Email sent to {to_email}, Message ID: {result["message_id"]}')
                
                # Log email activity
                from skills.email_send.skill import log_email_activity
                log_email_activity(self.vault_path, result)
            else:
                logger.error(f'❌ Failed to send email: {result.get("error", "Unknown error")}')
                
        except Exception as e:
            logger.error(f'Error sending email: {e}')
    
    def run(self):
        """Main run loop for the orchestrator."""
        logger.info('=' * 60)
        logger.info('SEO Content Writing Employee - Enhanced Orchestrator')
        logger.info('=' * 60)
        logger.info('Starting orchestrator...')
        logger.info(f'Vault: {self.vault_path}')
        logger.info(f'Monitoring: {self.content_ideas}')
        
        # List available skills
        if self.skill_executor:
            try:
                skills = self.skill_executor.list_skills()
                logger.info(f'Available Skills ({len(skills)}): {", ".join(skills)}')
            except Exception as e:
                logger.warning(f'Could not list skills: {e}')
        
        logger.info('')
        logger.info('Waiting for content ideas...')
        logger.info('')
        logger.info('')
        
        while True:
            try:
                # FIRST: Check Approved folder (priority - send emails!)
                self.check_approved_content()
                
                # Check if there are files in Approved (need to send emails urgently)
                approved_files = list(self.approved.glob('*.md'))
                if approved_files:
                    logger.info(f'Found {len(approved_files)} file(s) in Approved - sending emails with high priority!')
                    # Process Approved immediately, don't wait for Content_Ideas
                    continue  # Skip Content_Ideas processing, go back to start of loop
                
                # THEN: Process Content_Ideas (only if no Approved files)
                pending = self.get_pending_items()

                if pending:
                    logger.info(f'Found {len(pending)} pending item(s)')

                    for item in pending:
                        self.process_item(item)
                        time.sleep(2)
                else:
                    logger.debug('No pending items - waiting...')

            except KeyboardInterrupt:
                logger.info('\nOrchestrator stopped by user')
                break
            except Exception as e:
                logger.error(f'Error in orchestrator loop: {e}')

            time.sleep(self.check_interval)


def main():
    """Main entry point."""
    load_dotenv()
    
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
