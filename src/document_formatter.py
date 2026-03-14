#!/usr/bin/env python
"""
Document Formatter for Email Attachments
Converts markdown content to properly formatted HTML/PDF documents
"""

import re
from pathlib import Path
from datetime import datetime
from typing import Optional


class DocumentFormatter:
    """Format content into professional documents"""

    def __init__(self):
        self.styles = self._get_default_styles()

    def _get_default_styles(self) -> str:
        """Get default CSS styles for documents"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
            background: #f9f9f9;
        }
        
        .document-container {
            background: white;
            padding: 50px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        .header {
            border-bottom: 3px solid #2563eb;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        
        .header h1 {
            color: #1e40af;
            font-size: 28px;
            margin-bottom: 10px;
        }
        
        .header .meta {
            color: #666;
            font-size: 14px;
        }
        
        .header .meta span {
            margin-right: 20px;
        }
        
        h2 {
            color: #1e40af;
            font-size: 22px;
            margin: 30px 0 15px 0;
            padding-bottom: 10px;
            border-bottom: 2px solid #e5e7eb;
        }
        
        h3 {
            color: #374151;
            font-size: 18px;
            margin: 25px 0 12px 0;
        }
        
        h4 {
            color: #4b5563;
            font-size: 16px;
            margin: 20px 0 10px 0;
        }
        
        p {
            margin-bottom: 15px;
            text-align: justify;
        }
        
        ul, ol {
            margin: 15px 0 15px 25px;
        }
        
        li {
            margin-bottom: 8px;
        }
        
        .info-box {
            background: #eff6ff;
            border-left: 4px solid #2563eb;
            padding: 15px 20px;
            margin: 20px 0;
            border-radius: 0 5px 5px 0;
        }
        
        .info-box strong {
            color: #1e40af;
        }
        
        .content-section {
            background: #f9fafb;
            padding: 25px;
            margin: 20px 0;
            border-radius: 8px;
            border: 1px solid #e5e7eb;
        }
        
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #e5e7eb;
            text-align: center;
            color: #6b7280;
            font-size: 13px;
        }
        
        .highlight {
            background: #fef3c7;
            padding: 2px 6px;
            border-radius: 3px;
        }
        
        pre {
            background: #1f2937;
            color: #f3f4f6;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            margin: 20px 0;
            font-family: 'Courier New', monospace;
            font-size: 14px;
        }
        
        blockquote {
            border-left: 4px solid #9ca3af;
            padding-left: 20px;
            margin: 20px 0;
            color: #4b5563;
            font-style: italic;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        
        th, td {
            border: 1px solid #e5e7eb;
            padding: 12px;
            text-align: left;
        }
        
        th {
            background: #f3f4f6;
            font-weight: 600;
            color: #1f2937;
        }
        
        tr:nth-child(even) {
            background: #f9fafb;
        }
        
        .checkbox-list {
            list-style: none;
            margin: 15px 0;
        }
        
        .checkbox-list li {
            padding: 8px 0;
        }
        
        .checkbox-list li:before {
            content: "☐ ";
            color: #6b7280;
        }
        
        .branding {
            text-align: center;
            margin-top: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
            color: white;
            border-radius: 8px;
        }
        
        .branding h3 {
            color: white;
            margin-bottom: 10px;
        }
        
        .branding p {
            color: #dbeafe;
            text-align: center;
            margin-bottom: 0;
        }
        """

    def markdown_to_html(self, markdown_content: str, title: str = "Document", 
                         metadata: dict = None) -> str:
        """
        Convert markdown to formatted HTML document
        
        Args:
            markdown_content: Raw markdown content
            title: Document title
            metadata: Optional metadata dict (from, date, etc.)
        
        Returns:
            Formatted HTML string
        """
        # Extract main content (remove frontmatter if present)
        content = self._remove_frontmatter(markdown_content)
        
        # Convert markdown to HTML
        html_content = self._convert_markdown_to_html(content)
        
        # Build metadata HTML
        meta_html = ""
        if metadata:
            meta_parts = []
            if metadata.get('from'):
                meta_parts.append(f"<strong>From:</strong> {metadata['from']}")
            if metadata.get('date'):
                meta_parts.append(f"<strong>Date:</strong> {metadata['date']}")
            if metadata.get('subject'):
                meta_parts.append(f"<strong>Subject:</strong> {metadata['subject']}")
            if metadata.get('status'):
                meta_parts.append(f"<strong>Status:</strong> {metadata['status'].replace('_', ' ').title()}")
            if meta_parts:
                meta_html = f'<div class="meta">{" | ".join(meta_parts)}</div>'
        
        # Build complete HTML document
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>{self.styles}</style>
</head>
<body>
    <div class="document-container">
        <div class="header">
            <h1>{title}</h1>
            {meta_html}
        </div>
        
        <div class="content">
            {html_content}
        </div>
        
        <div class="footer">
            <p>Generated by SEO Content Writing Employee</p>
            <p>{datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>
        
        <div class="branding">
            <h3>🎯 SEO Content Writing Employee</h3>
            <p>Intelligent Content Creation & Email Management</p>
        </div>
    </div>
</body>
</html>"""
        
        return html

    def _remove_frontmatter(self, content: str) -> str:
        """Remove YAML frontmatter from markdown"""
        if content.strip().startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                return parts[2].strip()
        return content.strip()

    def _convert_markdown_to_html(self, markdown: str) -> str:
        """Convert markdown to HTML (basic conversion)"""
        html = markdown
        
        # Headers
        html = re.sub(r'^###### (.*?)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
        html = re.sub(r'^##### (.*?)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
        html = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        
        # Bold and italic
        html = re.sub(r'\*\*\*(.*?)\*\*\*', r'<strong><em>\1</em></strong>', html)
        html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
        
        # Code blocks
        html = re.sub(r'```(\w*)\n(.*?)```', r'<pre><code class="language-\1">\2</code></pre>', html, flags=re.DOTALL)
        html = re.sub(r'`(.*?)`', r'<code>\1</code>', html)
        
        # Blockquotes
        html = re.sub(r'^> (.*?)$', r'<blockquote>\1</blockquote>', html, flags=re.MULTILINE)
        
        # Unordered lists
        html = re.sub(r'^[-*+] (.*?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
        html = re.sub(r'(<li>.*?</li>\n?)+', r'<ul>\g<0></ul>', html)
        
        # Ordered lists
        html = re.sub(r'^\d+\. (.*?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
        
        # Horizontal rules
        html = re.sub(r'^---$', r'<hr>', html, flags=re.MULTILINE)
        html = re.sub(r'^\*\*\*$', r'<hr>', html, flags=re.MULTILINE)
        
        # Links
        html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', html)
        
        # Images
        html = re.sub(r'!\[(.*?)\]\((.*?)\)', r'<img src="\2" alt="\1" style="max-width:100%; height:auto; margin: 15px 0;">', html)
        
        # Paragraphs (simple conversion)
        lines = html.split('\n')
        processed_lines = []
        in_paragraph = False
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                if in_paragraph:
                    processed_lines.append('</p>')
                    in_paragraph = False
                processed_lines.append('')
            elif stripped.startswith('<'):
                if in_paragraph and not stripped.startswith('<li>') and not stripped.startswith('<ul>'):
                    processed_lines.append('</p>')
                    in_paragraph = False
                processed_lines.append(stripped)
            else:
                if not in_paragraph and not stripped.startswith('#'):
                    processed_lines.append('<p>')
                    in_paragraph = True
                processed_lines.append(stripped)
        
        if in_paragraph:
            processed_lines.append('</p>')
        
        html = '\n'.join(processed_lines)
        
        # Clean up empty paragraphs
        html = re.sub(r'<p>\s*</p>', '', html)
        
        return html

    def create_email_body(self, topic: str, recipient_name: str = "Valued Client") -> str:
        """Create a professional email body for sending with attachment"""
        return f"""
<html>
<body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); color: white; padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
            <h1 style="margin: 0; font-size: 24px;">🎯 Your Content is Ready!</h1>
        </div>
        
        <div style="background: white; padding: 30px; border: 1px solid #e5e7eb; border-top: none;">
            <p style="font-size: 16px; margin-bottom: 20px;">Dear {recipient_name},</p>
            
            <p style="margin-bottom: 20px;">
                Great news! Your content request has been completed and is attached to this email.
            </p>
            
            <div style="background: #eff6ff; border-left: 4px solid #2563eb; padding: 20px; margin: 20px 0; border-radius: 0 5px 5px 0;">
                <p style="margin: 0; color: #1e40af;">
                    <strong>📄 Attachment:</strong> {topic}<br>
                    <strong>✨ Format:</strong> Professional Document (HTML)<br>
                    <strong>📅 Completed:</strong> {datetime.now().strftime('%B %d, %Y')}
                </p>
            </div>
            
            <p style="margin-bottom: 20px;">
                The attached document contains your professionally formatted content with proper headings, 
                sections, and formatting for easy reading and sharing.
            </p>
            
            <p style="margin-bottom: 20px;">
                If you have any questions or need revisions, please don't hesitate to reach out. 
                We're here to help!
            </p>
            
            <p style="margin-bottom: 30px;">
                Best regards,<br>
                <strong style="color: #1e40af;">SEO Content Writing Employee</strong><br>
                <span style="color: #6b7280; font-size: 14px;">Intelligent Content Creation & Email Management</span>
            </p>
        </div>
        
        <div style="background: #f9fafb; padding: 20px; text-align: center; border: 1px solid #e5e7eb; border-top: none; border-radius: 0 0 10px 10px;">
            <p style="margin: 0; color: #6b7280; font-size: 13px;">
                This email was automatically generated by SEO Content Writing Employee
            </p>
        </div>
    </div>
</body>
</html>
"""

    def save_html_document(self, html_content: str, output_path: Path) -> Path:
        """Save HTML content to file"""
        output_path.write_text(html_content, encoding='utf-8')
        return output_path


def format_document(markdown_content: str, title: str = "Document", 
                   metadata: dict = None, output_path: Path = None) -> str:
    """
    Format markdown content into a professional document
    
    Args:
        markdown_content: Raw markdown content
        title: Document title
        metadata: Optional metadata dict
        output_path: Optional path to save HTML file
    
    Returns:
        HTML content string or path if saved
    """
    formatter = DocumentFormatter()
    html = formatter.markdown_to_html(markdown_content, title, metadata)
    
    if output_path:
        formatter.save_html_document(html, output_path)
        return str(output_path)
    
    return html


if __name__ == '__main__':
    # Test the formatter
    test_content = """---
type: content_request
from: test@example.com
subject: Test Article
---

# Test Article Title

This is a **test** of the document formatter.

## Section 1: Introduction

Here's some introductory text with *italic* and **bold** formatting.

### Subsection

- List item 1
- List item 2
- List item 3

## Section 2: Main Content

This is the main content section with a code block:

```python
def hello():
    print("Hello, World!")
```

> This is a blockquote

## Section 3: Conclusion

Final thoughts and [link example](https://example.com).
"""
    
    formatter = DocumentFormatter()
    
    metadata = {
        'from': 'test@example.com',
        'date': datetime.now().strftime('%Y-%m-%d'),
        'subject': 'Test Article',
        'status': 'completed'
    }
    
    html = formatter.markdown_to_html(test_content, "Test Article", metadata)
    
    # Save test output
    test_output = Path('/tmp/test_document.html')
    formatter.save_html_document(html, test_output)
    
    print(f"✅ Test document created: {test_output}")
    print(f"   Open in browser to preview")
    
    # Test email body
    email_body = formatter.create_email_body("Test Article", "John Doe")
    print(f"\n✅ Email body generated ({len(email_body)} chars)")
