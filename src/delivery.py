"""
Automated DOCX email delivery after QA pass.
"""

import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from docx_generator import DocxGenerator

logger = logging.getLogger(__name__)


def sanitize_display_topic(topic: str) -> str:
    clean = re.sub(r"(?i)Draft\s+\d{8}\s+\d{6}", "", topic)
    clean = re.sub(r"(?i)(Re\s*Write\s*Me|no_subject|Content)", "", clean)
    clean = re.sub(r"[\-_—–]+", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean.title() if clean else "SEO Article"


def send_article_docx(
    vault_path: Path,
    to_email: str,
    topic: str,
    markdown_content: str,
    qa_score: float = 0,
) -> dict:
    """Generate DOCX and email to requester."""
    from skills.email_send.skill import send_email, log_email_activity

    display_topic = sanitize_display_topic(topic)
    subject = f"Article Ready: {display_topic}"

    word_count = len(markdown_content.split())
    docx_gen = DocxGenerator()
    temp_dir = vault_path / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^\w]+", "_", topic.lower())[:40]
    docx_path = temp_dir / f"{slug}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    docx_gen.from_markdown(markdown_content, docx_path)

    body = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
<div style="max-width: 600px; margin: 0 auto; padding: 24px;">
  <h2 style="color: #1a5f7a;">Your article is ready</h2>
  <p>Topic: <strong>{display_topic}</strong></p>
  <p>Word count: ~{word_count} | QA score: {qa_score}/100</p>
  <p>The SEO-optimized article is attached as a DOCX file.</p>
  <p style="color: #666; font-size: 12px;">Sent via ReoRank Content Agent — {datetime.now().strftime('%B %d, %Y')}</p>
</div>
</body>
</html>
"""

    result = send_email(
        to=to_email,
        subject=subject,
        body=body,
        attachments=[str(docx_path)],
        credentials_path=os.getenv("GMAIL_CREDENTIALS_PATH"),
    )

    if docx_path.exists():
        try:
            docx_path.unlink()
        except OSError:
            pass

    if result.get("status") == "success":
        logger.info("Delivered DOCX to %s", to_email)
        try:
            log_email_activity(vault_path, result)
        except Exception:
            pass
    else:
        logger.error("Email delivery failed: %s", result.get("error"))

    return result
