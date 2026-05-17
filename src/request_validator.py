"""
Validate and sanitize incoming email/content requests.
"""

import os
import re
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from security_screening_skill import SecurityScreener


class ValidationError(Exception):
    """Raised when request validation fails."""


class RequestValidator:
    """Parse structured email template and enforce limits."""

    INJECTION_PATTERNS = [
        r"ignore\s+previous\s+instructions",
        r"system\s*:",
        r"<\s*script",
        r"javascript:",
    ]

    def __init__(self, allowed_emails: Optional[List[str]] = None):
        env_emails = os.getenv("ALLOWED_EMAILS", "")
        self.allowed_emails = set(
            e.strip().lower()
            for e in (allowed_emails or env_emails.split(","))
            if e.strip()
        )
        self.max_batch = int(os.getenv("MAX_BATCH_SIZE", "10"))
        self.min_words = 500
        self.max_words = 5000
        self.screener = SecurityScreener()

    def validate(self, email_data: dict) -> dict:
        """
        Full validation pipeline.

        email_data: {sender, subject, body, gmail_id?, ...}
        """
        sender = (email_data.get("sender") or email_data.get("email") or "").lower().strip()
        if not sender:
            raise ValidationError("Missing sender email")

        if self.allowed_emails and sender not in self.allowed_emails:
            raise ValidationError(f"Sender {sender} is not on the allowlist")

        body = email_data.get("body") or email_data.get("content") or ""
        subject = email_data.get("subject") or ""

        screening = self.screener.screen(
            {"from": sender, "subject": subject, "snippet": body}
        )
        if not screening.get("is_safe") or screening.get("action") == "BLOCK":
            raise ValidationError(
                f"Security screening failed: {screening.get('action', 'blocked')}"
            )

        parsed = self._parse_body(body, subject)
        topics = parsed.get("topics") or [parsed.get("topic")]
        topics = [self.sanitize_topic(t) for t in topics if t]

        if not topics:
            topics = [self.sanitize_topic(self._topic_from_subject(subject) or "general topic")]

        articles = int(parsed.get("articles", len(topics)))
        if articles > self.max_batch:
            raise ValidationError(f"articles ({articles}) exceeds max batch {self.max_batch}")

        if len(topics) > self.max_batch:
            raise ValidationError(f"Too many topics ({len(topics)}), max {self.max_batch}")

        if articles > len(topics):
            base = topics[0]
            while len(topics) < articles:
                topics.append(f"{base} (part {len(topics) + 1})")

        topics = topics[:articles]

        word_count = int(parsed.get("word_count", 2000))
        if word_count < self.min_words or word_count > self.max_words:
            raise ValidationError(
                f"word_count must be between {self.min_words} and {self.max_words}"
            )

        content_type = parsed.get("content_type", "informational")
        if content_type not in ("informational", "listicle", "promotional"):
            content_type = "informational"

        external_links = self.parse_external_links(body)

        return {
            "email": sender,
            "topics": topics,
            "articles": len(topics),
            "content_type": content_type,
            "word_count": word_count,
            "tone": parsed.get("tone", "professional"),
            "target_country": parsed.get("target_country", "us"),
            "target_language": parsed.get("target_language", "en"),
            "external_links": external_links[:10],
            "instructions": parsed.get("instructions", ""),
            "gmail_id": email_data.get("gmail_id"),
            "subject": subject,
        }

    def sanitize_topic(self, topic: str) -> str:
        topic = topic.strip()
        topic = re.sub(r"```[\s\S]*?```", "", topic)
        topic = re.sub(r"<[^>]+>", "", topic)
        for pat in self.INJECTION_PATTERNS:
            if re.search(pat, topic, re.IGNORECASE):
                raise ValidationError("Topic contains blocked patterns")
        topic = re.sub(r"https?://\S+", "", topic)
        topic = re.sub(r"\s+", " ", topic).strip()
        if len(topic) > 200:
            topic = topic[:200]
        if len(topic) < 3:
            raise ValidationError("Topic too short")
        return topic

    def _parse_body(self, body: str, subject: str) -> dict:
        result: Dict[str, Any] = {}
        fm_match = re.search(r"---\s*\n([\s\S]*?)\n---", body)
        if fm_match:
            for line in fm_match.group(1).split("\n"):
                if ":" in line:
                    key, val = line.split(":", 1)
                    result[key.strip().lower()] = val.strip()

        topic_match = re.search(r"^Topic:\s*(.+)$", body, re.MULTILINE | re.IGNORECASE)
        if topic_match:
            result["topic"] = topic_match.group(1).strip()

        topics_block = re.search(
            r"^Topics:\s*\n((?:\s*\d+[\.\)]\s*.+\n?)+)", body, re.MULTILINE | re.IGNORECASE
        )
        if topics_block:
            topics = re.findall(r"^\s*\d+[\.\)]\s*(.+)$", topics_block.group(1), re.MULTILINE)
            result["topics"] = [t.strip() for t in topics]

        instr_match = re.search(
            r"^Instructions:\s*\n([\s\S]*?)(?=\n---|\nExternal Links:|\Z)",
            body,
            re.MULTILINE | re.IGNORECASE,
        )
        if instr_match:
            result["instructions"] = instr_match.group(1).strip()

        if "articles" in result:
            try:
                result["articles"] = int(result["articles"])
            except ValueError:
                result["articles"] = 1

        if "word_count" in result:
            try:
                result["word_count"] = int(result["word_count"])
            except ValueError:
                result["word_count"] = 2000

        if not result.get("topic") and not result.get("topics"):
            result["topic"] = self._topic_from_subject(subject)

        return result

    def _topic_from_subject(self, subject: str) -> str:
        subject = re.sub(r"^\[CONTENT\]\s*", "", subject, flags=re.IGNORECASE)
        subject = re.sub(r"^Re:\s*", "", subject, flags=re.IGNORECASE)
        return subject.strip() or ""

    def parse_external_links(self, content: str) -> List[dict]:
        links = []
        pattern = r"\[([^\]]+)\]\((https?://[^)]+)\)(?:\s*anchor:\s*[\"']?([^\"'\n]+)[\"']?)?"
        for m in re.finditer(pattern, content, re.IGNORECASE):
            anchor = (m.group(3) or m.group(1)).strip()
            url = m.group(2).strip()
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https"):
                continue
            links.append(
                {
                    "url": url,
                    "anchor": anchor,
                    "domain": parsed.netloc,
                }
            )
        return links

    def validate_markdown_request(self, content: str, filepath_meta: dict) -> dict:
        """Validate Content_Ideas markdown file."""
        sender = filepath_meta.get("sender_email") or filepath_meta.get("recipient_email", "")
        if not sender:
            m = re.search(r"sender_email:\s*(\S+)", content, re.IGNORECASE)
            sender = m.group(1) if m else ""

        return self.validate(
            {
                "sender": sender,
                "subject": filepath_meta.get("subject", ""),
                "body": content,
                "gmail_id": filepath_meta.get("gmail_id"),
            }
        )
