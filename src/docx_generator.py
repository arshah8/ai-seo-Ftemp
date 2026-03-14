import re
from pathlib import Path
from docx import Document
from docx.shared import Pt
import logging

logger = logging.getLogger(__name__)

class DocxGenerator:
    """Utility to convert SEO-optimized Markdown to a professional DOCX file."""
    
    def __init__(self):
        self.doc = None

    def _setup_styles(self):
        """Configure standard styles for the document."""
        if not self.doc:
            return
        style = self.doc.styles['Normal']
        font = style.font
        font.name = 'Arial'
        font.size = Pt(11)

    def from_markdown(self, markdown_content: str, output_path: Path) -> Path:
        """
        Convert markdown string to DOCX file.
        
        Args:
            markdown_content: The markdown text to convert
            output_path: Where to save the generated .docx
            
        Returns:
            The Path to the generated file
        """
        # Reset document for each run to prevent content merging
        self.doc = Document()
        self._setup_styles()

        # 1. Aggressively remove frontmatter (even if there's leading whitespace)
        markdown_content = markdown_content.strip()
        if markdown_content.startswith('---'):
            parts = re.split(r'^---', markdown_content, maxsplit=2, flags=re.MULTILINE)
            # We want to catch the second --- and everything before it
            if len(parts) >= 3:
                markdown_content = parts[2].strip()
            else:
                # If only one --- at start, just strip it
                markdown_content = markdown_content[3:].strip()

        # 2. Filter out specific internal metadata lines that might be outside frontmatter
        internal_patterns = [
            r'^\*?Created by SEO Content Writing Employee.*$',
            r'^\*?Date: \d{4}-\d{2}-\d{2}.*$',
            r'^\*?Topic: .*$',
            r'^\*?Status: (Pending Review|Approved|Draft).*$',
            r'^Status: (Pending Review|Approved|Draft)$',
            r'^Topic: .*$'
        ]
        
        lines = markdown_content.split('\n')
        filtered_lines = []
        # Only check for internal metadata at the start of the document (first 15 lines max)
        for i, line in enumerate(lines):
            stripped = line.strip()
            if i < 15 and any(re.match(pattern, stripped, re.IGNORECASE) for pattern in internal_patterns):
                continue
            filtered_lines.append(line)
        
        lines = filtered_lines
        
        table_buffer = []
        in_table = False
        
        for line in lines:
            stripped_line = line.strip()
            
            # Table detection
            if stripped_line.startswith('|') and stripped_line.endswith('|'):
                if not in_table:
                    in_table = True
                    table_buffer = []
                table_buffer.append(stripped_line)
                continue
            else:
                if in_table:
                    self._add_table(table_buffer)
                    in_table = False
                    table_buffer = []

            if not stripped_line:
                continue
                
            # Handle Headings - Clean markers for professional look
            if stripped_line.startswith('# '):
                text = self._clean_markdown_syntax(stripped_line[2:].strip())
                self.doc.add_heading(text, level=1)
            elif stripped_line.startswith('## '):
                text = self._clean_markdown_syntax(stripped_line[3:].strip())
                self.doc.add_heading(text, level=2)
            elif stripped_line.startswith('### '):
                text = self._clean_markdown_syntax(stripped_line[4:].strip())
                self.doc.add_heading(text, level=3)
            elif stripped_line.startswith('#### '):
                text = self._clean_markdown_syntax(stripped_line[5:].strip())
                self.doc.add_heading(text, level=4)
            
            # Handle Lists
            elif stripped_line.startswith('- ') or stripped_line.startswith('* '):
                p = self.doc.add_paragraph(style='List Bullet')
                self._add_formatted_text(p, stripped_line[2:].strip())
            elif re.match(r'^\d+\. ', stripped_line):
                p = self.doc.add_paragraph(style='List Number')
                clean_line = re.sub(r'^\d+\. ', '', stripped_line).strip()
                self._add_formatted_text(p, clean_line)
            
            # Handle Bold/Italic (Basic support)
            else:
                p = self.doc.add_paragraph()
                self._add_formatted_text(p, stripped_line)
        
        # Final table buffer check
        if in_table:
            self._add_table(table_buffer)

        self.doc.save(str(output_path))
        logger.info(f"DOCX generated: {output_path}")
        return output_path

    def _clean_markdown_syntax(self, text: str) -> str:
        """Remove markdown syntax for plain text contexts (like headings)."""
        # Remove bold markers
        text = text.replace('**', '').replace('__', '')
        # Remove links: [text](url) -> text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        # Remove backticks
        text = text.replace('`', '')
        return text

    def _add_table(self, table_lines):
        """Parse markdown table lines and add a native DOCX table."""
        # Filter out separator lines like |---|---|
        rows = []
        for line in table_lines:
            if re.match(r'^\|[\s\-\|]+\|$', line):
                continue
            # Split and clean cells
            cells = [c.strip() for c in line.split('|') if c.strip() or line.count('|') > 1]
            if not cells and line.strip() == '||': # Handle empty cells better if needed
                 cells = ['']
            # Re-process for actually empty cells in a pipe table
            actual_cells = [c.strip() for c in line.strip('|').split('|')]
            rows.append(actual_cells)

        if not rows:
            return

        num_cols = max(len(row) for row in rows)
        table = self.doc.add_table(rows=0, cols=num_cols)
        table.style = 'Table Grid'

        for i, row_data in enumerate(rows):
            row = table.add_row()
            for j, cell_text in enumerate(row_data):
                if j < len(row.cells):
                    p = row.cells[j].paragraphs[0]
                    self._add_formatted_text(p, cell_text)
                    if i == 0: # Header
                        for run in p.runs:
                            run.bold = True

    def _add_formatted_text(self, paragraph, text):
        """Add text with bold and link cleanup to a paragraph."""
        # 1. Clean links first: [text](url) -> text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        
        # 2. Clean backticks
        text = text.replace('`', '')
        
        # 3. Parse bold sequences
        parts = re.split(r'(\*\*.*?\*\*|__.*?__)', text)
        for part in parts:
            if (part.startswith('**') and part.endswith('**')) or \
               (part.startswith('__') and part.endswith('__')):
                # Remove markers and apply bold
                run = paragraph.add_run(part[2:-2])
                run.bold = True
            else:
                paragraph.add_run(part)

if __name__ == "__main__":
    # Test
    test_md = """
# SEO Article: AI in 2026
This is a test article about **AI technology**.

## Key Features
- Dynamic learning
- Autonomous tasks
- Real-time optimization

### How it works
1. Data collection
2. Pattern recognition
3. Execution
"""
    gen = DocxGenerator()
    gen.from_markdown(test_md, Path("test_output.docx"))
    print("Test DOCX created: test_output.docx")
