"""
Iterate: validate → LLM revise → re-validate until pass, then deliver.
"""

import asyncio
import logging
import os
import re
from typing import Any, Dict, List, Optional

from content_qa_validator import ContentQAValidator

logger = logging.getLogger(__name__)

REVISION_SYSTEM = """You are a senior SEO editor. Revise the article to fix every QA issue.

Hard rules (follow exactly):
- Output RAW markdown. NEVER wrap the article in ``` fences.
- Use --- delimited YAML frontmatter at the top (NEVER a ```yaml fenced block).
- Keep exactly these 7 H2 sections in this order: ## Introduction, ## Background, ## Why It Matters, ## Core Strategy, ## Step by Step Implementation, ## Best Practices and Common Mistakes, ## FAQ and Conclusion.
- Total body must be 1200-1500 words.
- Preserve required external links with the EXACT anchor text given.
- Use natural human English. No AI filler phrases.
- Do NOT invent statistics, studies, or brand claims."""


class ArticleQALoop:
    """Run QA validation and revision iterations until pass or max attempts."""

    def __init__(self, llm_client, max_iterations: Optional[int] = None, pass_threshold: Optional[float] = None):
        self.llm = llm_client
        self.max_iterations = max_iterations or int(os.getenv("QA_MAX_ITERATIONS", "4"))
        threshold = pass_threshold or float(os.getenv("QA_PASS_THRESHOLD", "75"))
        self.validator = ContentQAValidator(pass_threshold=threshold)
        self.compact_revision_context = os.getenv("QA_COMPACT_REVISION_CONTEXT", "true").lower() == "true"
        self.max_revision_context_chars = int(os.getenv("QA_MAX_REVISION_CONTEXT_CHARS", "7000"))

    async def run_until_pass(
        self,
        content: str,
        topic: str,
        keyword_brief: dict,
        serp_data: dict,
        competitor_texts: List[str],
        required_entities: List[str],
        external_links: List[dict],
        content_type: str = "informational",
        tone: str = "professional",
        target_word_count: int = 2000,
        user_instructions: str = "",
    ) -> Dict[str, Any]:
        current = content
        last_report: dict = {}

        for attempt in range(1, self.max_iterations + 1):
            last_report = self.validator.validate(
                current,
                topic,
                keyword_brief,
                serp_data,
                competitor_texts,
                required_entities,
                external_links,
                content_type=content_type,
                tone=tone,
                target_word_count=target_word_count,
                user_instructions=user_instructions,
            )
            last_report["attempt"] = attempt

            logger.info(
                "QA attempt %s/%s — score %.1f passed=%s",
                attempt,
                self.max_iterations,
                last_report["total_score"],
                last_report["passed"],
            )

            if last_report["passed"]:
                return {
                    "content": current,
                    "qa_report": last_report,
                    "iterations": attempt,
                    "deliverable": True,
                }

            if attempt >= self.max_iterations:
                break

            current = await self._revise(
                current,
                topic,
                last_report["revision_instructions"],
                external_links,
                user_instructions,
            )

        return {
            "content": current,
            "qa_report": last_report,
            "iterations": self.max_iterations,
            "deliverable": last_report.get("passed", False),
        }

    async def _revise(
        self,
        content: str,
        topic: str,
        revision_instructions: str,
        external_links: List[dict],
        user_instructions: str,
    ) -> str:
        links_block = ""
        if external_links:
            links_block = "Required links (exact anchors):\n" + "\n".join(
                f'- [{l["anchor"]}]({l["url"]})' for l in external_links
            )

        needs_full = self._needs_full_context(revision_instructions)
        article_context = (
            content[:14000] if needs_full else self._revision_context(content)
        )
        prompt = f"""Revise this complete article for topic: "{topic}"

QA findings to fix (address every one):
{revision_instructions}

{links_block}

Mandatory output format:
- Raw markdown only (NO ``` wrapping the article).
- --- delimited YAML frontmatter (NOT ```yaml).
- Exactly 7 H2 sections in order: Introduction, Background, Why It Matters, Core Strategy, Step by Step Implementation, Best Practices and Common Mistakes, FAQ and Conclusion.
- 1200-1500 words total. If too short, expand body sections (esp. Background, Core Strategy, Step by Step Implementation).
- The Core Strategy section MUST contain a markdown comparison table (3+ rows).

User instructions to honor:
{user_instructions or 'None'}

Return the FULL revised markdown article only.

CURRENT ARTICLE:
{article_context}
"""
        revised = await self.llm.generate(REVISION_SYSTEM, prompt, temperature=0.5, max_tokens=8000)
        return self._sanitize_full_article(revised.strip()) if revised else content

    @staticmethod
    def _needs_full_context(revision_instructions: str) -> bool:
        """Word-count / structural fixes need the entire article, not a compact view."""
        if not revision_instructions:
            return False
        triggers = (
            "word count",
            "word",
            "thin content",
            "expand",
            "1200",
            "1500",
            "missing",
            "section",
            "code fence",
            "frontmatter",
        )
        low = revision_instructions.lower()
        return any(t in low for t in triggers)

    def _revision_context(self, content: str) -> str:
        if not self.compact_revision_context:
            return content[:14000]
        return self._build_compact_revision_context(content, self.max_revision_context_chars)

    def _build_compact_revision_context(self, content: str, max_chars: int) -> str:
        """Token-saving context: keep frontmatter, first section, all headings."""
        m = re.match(r"^---\s*\n[\s\S]*?\n---\s*\n?", content)
        frontmatter = m.group(0) if m else ""
        body = content[m.end():] if m else content

        h1 = ""
        h1_match = re.search(r"^#\s+.+$", body, flags=re.MULTILINE)
        if h1_match:
            h1 = h1_match.group(0) + "\n"

        headings = re.findall(r"^##\s+.+$", body, flags=re.MULTILINE)
        heading_list = "\n".join(headings[:30])

        lead = body[:2500]
        compact = (
            f"{frontmatter}"
            f"{h1}\n"
            f"{lead}\n\n"
            "## Section map (keep structure)\n"
            f"{heading_list}\n"
        )
        if len(compact) > max_chars:
            compact = compact[:max_chars]
        return compact

    def _sanitize_full_article(self, content: str) -> str:
        """Guard against LLM returning code-fenced or duplicate article copies."""
        if not content:
            return content

        text = content.strip()

        outer = re.match(r"^```(?:[a-zA-Z0-9_-]+)?\s*\n([\s\S]*?)\n```\s*$", text)
        if outer:
            text = outer.group(1).strip()

        yaml_fence = re.match(r"^```ya?ml\s*\n([\s\S]*?)\n```\s*\n", text, flags=re.IGNORECASE)
        if yaml_fence:
            rest = text[yaml_fence.end():]
            text = f"---\n{yaml_fence.group(1).strip()}\n---\n\n{rest.lstrip()}"

        m = re.match(r"^---\s*\n[\s\S]*?\n---\s*\n?", text)
        frontmatter = m.group(0) if m else ""
        body = text[m.end():] if m else text

        h1_matches = list(re.finditer(r"^#\s+.+$", body, flags=re.MULTILINE))
        if len(h1_matches) > 1:
            first = h1_matches[0]
            first_h1 = first.group(0).strip().lower()
            cleaned_lines = body.splitlines()
            for hm in h1_matches[1:]:
                if hm.group(0).strip().lower() == first_h1:
                    dup = hm.group(0)
                    for idx, line in enumerate(cleaned_lines):
                        if line.strip() == dup.strip():
                            cleaned_lines[idx] = ""
                            break
            body = "\n".join(cleaned_lines)

        # Drop a stray closing ``` on the last non-empty line if it has no opener.
        body_lines = body.rstrip().splitlines()
        if body_lines and body_lines[-1].strip() == "```":
            opens = sum(1 for ln in body_lines[:-1] if ln.strip().startswith("```"))
            if opens % 2 == 0:
                body_lines.pop()
        body = "\n".join(body_lines).rstrip()

        body = re.sub(r"\n{4,}", "\n\n\n", body).strip()
        return f"{frontmatter}{body}".strip()

    def run_until_pass_sync(self, **kwargs) -> Dict[str, Any]:
        return asyncio.run(self.run_until_pass(**kwargs))
