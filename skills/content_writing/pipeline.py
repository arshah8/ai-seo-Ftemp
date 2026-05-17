"""
Divided content writing pipeline — 7 focused LLM steps per article.
"""

import logging
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert SEO content writer. Follow output format exactly.
Do not use internal links. Do not use em-dash (—), pipe (|), or colon in titles.
Write natural, helpful content for humans and answer engines.

CRITICAL OUTPUT RULES (must follow):
- NEVER wrap the whole article in a fenced code block. Output raw markdown only.
- Use --- delimited YAML frontmatter at the top (NOT a ```yaml fenced block).
- Do NOT add tags, author, or date fields unless explicitly asked.
- Never invent statistics, studies, brand quotes, or research papers. If a number is needed, attribute it generically (e.g. "industry surveys", "Google documentation").

Visual / structural requirements for every article:
- Include at least ONE markdown comparison table in the body (3+ rows, 2+ columns).
- Include at least ONE blockquote-style "stat callout" starting with `> ` containing a realistic figure or rule of thumb.
- Use bullet lists for checklists / quick takeaways and numbered lists for steps.
- For technical topics, include at least ONE fenced code block with a realistic example (```json, ```html, ```bash, etc.).
- Bold the first mention of each key entity (use **bold**).
- Vary sentence rhythm — mix short and longer explanatory sentences."""


SEVEN_SECTION_FORMAT = """MANDATORY 7-section structure for every article (use these exact H2 headings, in this exact order):
1. ## Introduction
2. ## Background
3. ## Why It Matters
4. ## Core Strategy
5. ## Step by Step Implementation
6. ## Best Practices and Common Mistakes
7. ## FAQ and Conclusion

Section length guidance:
- Introduction: ~140 words, AEO-style direct answer to the searcher's core question.
- Background: ~200 words, define terms and set context.
- Why It Matters: ~180 words, stakes / business impact.
- Core Strategy: ~260 words, include the mandatory markdown comparison table here (3+ rows).
- Step by Step Implementation: ~260 words, numbered 1. 2. 3. ... with at least 5 concrete steps.
- Best Practices and Common Mistakes: ~180 words, two short bullet lists (Do / Avoid).
- FAQ and Conclusion: ~220 words combined — exactly 4-5 Q&A pairs as ### sub-headings, then a short Conclusion paragraph with a soft CTA.

TOTAL article length: 1200-1500 words. Never below 1200."""


TECHNICAL_TOPIC_HINTS = (
    "schema", "json-ld", "structured data", "api", "code", "html", "css",
    "javascript", "python", "sql", "robots.txt", "sitemap", "regex",
    "open graph", "hreflang", "canonical", "redirect", "webhook",
)
MAX_RESEARCH_LINES = int(os.getenv("MAX_RESEARCH_LINES", "4"))
MAX_SNIPPET_CHARS = int(os.getenv("MAX_RESEARCH_SNIPPET_CHARS", "90"))
MAX_BATCH_CONTEXT_CHARS = int(os.getenv("MAX_BATCH_CONTEXT_CHARS", "600"))


@dataclass
class ArticleContext:
    topic: str
    content_type: str = "informational"
    tone: str = "professional"
    word_count: int = 2000
    keyword: str = ""
    serp_data: dict = field(default_factory=dict)
    keyword_brief: dict = field(default_factory=dict)
    required_entities: List[str] = field(default_factory=list)
    tfidf_gaps: List[str] = field(default_factory=list)
    external_links: List[dict] = field(default_factory=list)
    batch_context: str = ""
    user_instructions: str = ""

    def __post_init__(self):
        if not self.keyword:
            self.keyword = self.keyword_brief.get("primary_keyword", self.topic)


class ContentWritingPipeline:
    """Seven-step content generation via OpenRouter."""

    def __init__(self, llm_client):
        self.llm = llm_client
        self._steps: Dict[str, str] = {}

    async def run(self, ctx: ArticleContext) -> str:
        if os.getenv("OPENROUTER_LOW_RATE_MODE", "false").lower() == "true":
            return await self._step_full_article(ctx)

        self._steps = {}
        self._steps["outline"] = await self._step_outline(ctx)
        self._steps["title_meta"] = await self._step_title_meta(ctx)
        self._steps["aeo_intro"] = await self._step_aeo_intro(ctx)
        if ctx.word_count > 1500:
            self._steps["toc"] = await self._step_toc(ctx)
        else:
            self._steps["toc"] = ""
        self._steps["sections"] = await self._step_sections(ctx)
        self._steps["faq_conclusion"] = await self._step_faq_conclusion(ctx)
        self._steps["link_placement"] = await self._step_link_placement(ctx)
        return self._assemble(ctx)

    async def retry_steps(
        self, ctx: ArticleContext, failed_steps: List[str], score_issues: List[str]
    ) -> str:
        feedback = "\n".join(score_issues)
        for step in failed_steps:
            if step == "outline":
                self._steps["outline"] = await self._step_outline(ctx, feedback)
            elif step == "title_meta":
                self._steps["title_meta"] = await self._step_title_meta(ctx, feedback)
            elif step == "sections":
                self._steps["sections"] = await self._step_sections(ctx, feedback)
            elif step == "link_placement":
                self._steps["link_placement"] = await self._step_link_placement(ctx, feedback)
            elif step == "aeo_intro":
                self._steps["aeo_intro"] = await self._step_aeo_intro(ctx, feedback)
        return self._assemble(ctx)

    def _assemble(self, ctx: ArticleContext) -> str:
        title_meta = self._steps.get("title_meta", "")
        title = self._parse_field(title_meta, "TITLE") or ctx.topic
        meta = self._parse_field(title_meta, "META") or ""

        raw_body = self._steps.get("link_placement") or self._steps.get("sections", "")
        body = self._extract_body_only(raw_body)
        faq_conclusion = self._extract_faq_conclusion(self._steps.get("faq_conclusion", ""))
        toc = self._steps.get("toc", "")

        parts = [
            "---",
            f'title: "{title}"',
            f'meta_description: "{meta}"',
            f'primary_keyword: "{ctx.keyword}"',
            f"content_type: {ctx.content_type}",
            f"created: {datetime.now().isoformat()}",
            f"target_word_count: {ctx.word_count}",
            "---",
            "",
            f"# {title}",
            "",
            f"**Meta Description:** {meta}",
            "",
            self._steps.get("aeo_intro", ""),
            "",
        ]
        if toc:
            parts.extend([toc, ""])
        parts.extend([body, "", faq_conclusion])
        assembled = self._dedupe_content("\n".join(parts))
        return self._finalize_article(assembled)

    async def _step_full_article(self, ctx: ArticleContext) -> str:
        """Single-call generation path for rate-limited environments."""
        is_technical = self._is_technical(ctx.topic)
        target_words = max(1200, min(1500, ctx.word_count or 1300))
        external_links_block = (
            "\n".join(f'- [{l["anchor"]}]({l["url"]})' for l in ctx.external_links)
            if ctx.external_links
            else "- None required"
        )
        prompt = f"""Write a COMPLETE SEO article in raw markdown for topic: "{ctx.topic}".

{SEVEN_SECTION_FORMAT}

Output format (exactly this order, raw markdown — DO NOT wrap any of this in a code fence):
---
title: "<<title>>"
meta_description: "<<meta>>"
primary_keyword: "{ctx.keyword}"
content_type: {ctx.content_type}
target_word_count: {target_words}
---

# <<title>>

**Meta Description:** <<meta>>

## Introduction
<paragraphs>

## Background
<paragraphs>

## Why It Matters
<paragraphs>

## Core Strategy
<paragraphs + comparison table>

## Step by Step Implementation
<numbered list of 5-7 steps with explanations>

## Best Practices and Common Mistakes
<two short bullet sections>

## FAQ and Conclusion
### <Q1>
<A1>
### <Q2>
<A2>
### <Q3>
<A3>
### <Q4>
<A4>

**Conclusion**
<short closing paragraph with soft CTA>

Hard rules:
- TITLE <= 60 chars, natural, no em-dash / pipe / colon. Include the keyword.
- META description <= 155 chars with a soft CTA.
- TOTAL article body must be 1200-1500 words. Do NOT stop early.
- NO internal links. NO author / date / tags fields in frontmatter.
- Use --- delimited frontmatter, NEVER a ```yaml fenced block.
- Do NOT wrap the article in ``` fences. Output raw markdown only.
- Bold the first mention of each entity: {", ".join(ctx.required_entities[:12]) or "N/A"}.
- Weave in these related keywords naturally: {", ".join(ctx.keyword_brief.get("related_keywords", [])[:10]) or "N/A"}.
- The Core Strategy section MUST contain a markdown comparison table (3+ rows, 2+ cols, properly aligned with `|` and `---`).
- Include AT LEAST ONE blockquote stat callout starting with `> `.
- {"Include AT LEAST ONE fenced ```json or ```html / ```bash code block (real example)." if is_technical else "Use bullet checklists for quick wins."}
- Place required external links exactly with these anchors (each link once):
{external_links_block}

SERP context:
{self._research_block(ctx)}

User instructions:
{ctx.user_instructions or "None"}
"""
        draft = await self.llm.generate(
            SYSTEM_PROMPT,
            prompt,
            temperature=0.65,
            max_tokens=min(4500, int(target_words * 2.2)),
        )
        return self._finalize_article(draft)

    @staticmethod
    def _is_technical(topic: str) -> bool:
        t = topic.lower()
        return any(hint in t for hint in TECHNICAL_TOPIC_HINTS)

    def _dedupe_content(self, content: str) -> str:
        return re.sub(r"\n{4,}", "\n\n\n", content).strip()

    def _extract_body_only(self, text: str) -> str:
        if not text:
            return ""
        body = self._unwrap_outer_code_fence(text)
        body = re.sub(r"^---\s*\n[\s\S]*?\n---\s*\n?", "", body, count=1)
        body = re.sub(r"^\s*#\s+.+\n", "", body, count=1, flags=re.MULTILINE)
        body = re.sub(r"^\s*\*\*Meta Description:\*\*.*\n?", "", body, flags=re.MULTILINE)
        split_match = re.search(
            r"^\s*##\s+(FAQ\s+and\s+Conclusion|FAQ|Conclusion)\b",
            body,
            flags=re.IGNORECASE | re.MULTILINE,
        )
        if split_match:
            body = body[:split_match.start()].rstrip()
        return body.strip()

    def _extract_faq_conclusion(self, text: str) -> str:
        if not text:
            return ""
        chunk = self._unwrap_outer_code_fence(text)
        chunk = re.sub(r"^---\s*\n[\s\S]*?\n---\s*\n?", "", chunk, count=1)
        chunk = re.sub(r"^\s*#\s+.+\n", "", chunk, count=1, flags=re.MULTILINE)
        m = re.search(
            r"^\s*##\s+(FAQ\s+and\s+Conclusion|FAQ|Conclusion)\b",
            chunk,
            flags=re.IGNORECASE | re.MULTILINE,
        )
        if m:
            chunk = chunk[m.start():]
        return chunk.strip()

    def _finalize_article(self, content: str) -> str:
        cleaned = self._unwrap_outer_code_fence(content)
        cleaned = self._fix_yaml_fence_frontmatter(cleaned)
        cleaned = self._dedupe_content(cleaned)
        cleaned = self._strip_duplicate_h1_blocks(cleaned)
        cleaned = self._normalize_markdown_tables(cleaned)
        cleaned = self._remove_stray_terminal_fences(cleaned)
        return cleaned

    @staticmethod
    def _unwrap_outer_code_fence(content: str) -> str:
        """If the LLM wrapped the entire article in ```...```, strip those outer fences."""
        if not content:
            return content
        text = content.strip()
        m = re.match(r"^```(?:[a-zA-Z0-9_-]+)?\s*\n([\s\S]*?)\n```\s*$", text)
        if m:
            return m.group(1).strip()
        return content

    @staticmethod
    def _fix_yaml_fence_frontmatter(content: str) -> str:
        """Convert ```yaml ... ``` opening blocks into proper --- delimited frontmatter."""
        if not content:
            return content
        m = re.match(r"^\s*```ya?ml\s*\n([\s\S]*?)\n```\s*\n", content, flags=re.IGNORECASE)
        if not m:
            return content
        body = content[m.end():]
        return f"---\n{m.group(1).strip()}\n---\n\n{body.lstrip()}"

    @staticmethod
    def _remove_stray_terminal_fences(content: str) -> str:
        """Remove a dangling closing ``` on the last non-empty line if it has no opener after it."""
        if not content:
            return content
        lines = content.rstrip().splitlines()
        if not lines:
            return content
        if lines[-1].strip() == "```":
            opens = sum(1 for ln in lines[:-1] if ln.strip().startswith("```"))
            if opens % 2 == 0:
                lines.pop()
        return "\n".join(lines).rstrip() + "\n"

    def _strip_duplicate_h1_blocks(self, content: str) -> str:
        h1s = list(re.finditer(r"^#\s+.+$", content, flags=re.MULTILINE))
        if len(h1s) <= 1:
            return content
        first_h1 = h1s[0].group(0).strip().lower()
        out = content
        for h in h1s[1:]:
            h_text = h.group(0).strip().lower()
            if h_text == first_h1:
                out = out.replace(h.group(0), "", 1)
        return self._dedupe_content(out)

    def _normalize_markdown_tables(self, content: str) -> str:
        lines = content.splitlines()
        normalized: List[str] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if "|" in line and i + 1 < len(lines):
                sep = lines[i + 1].strip()
                if sep.startswith("|") and set(sep.replace("|", "").replace(":", "").replace("-", "").replace(" ", "")) == set():
                    block = [line, lines[i + 1]]
                    j = i + 2
                    while j < len(lines) and "|" in lines[j]:
                        block.append(lines[j])
                        j += 1
                    normalized.extend(self._normalize_table_block(block))
                    i = j
                    continue
            normalized.append(line.rstrip())
            i += 1
        return "\n".join(normalized).strip()

    def _normalize_table_block(self, rows: List[str]) -> List[str]:
        split_rows: List[List[str]] = []
        max_cols = 0
        for row in rows:
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            split_rows.append(cells)
            max_cols = max(max_cols, len(cells))

        for cells in split_rows:
            while len(cells) < max_cols:
                cells.append("")

        widths = [0] * max_cols
        for r_idx, cells in enumerate(split_rows):
            if r_idx == 1:
                continue
            for c_idx, cell in enumerate(cells):
                widths[c_idx] = max(widths[c_idx], len(cell), 3)

        out: List[str] = []
        for r_idx, cells in enumerate(split_rows):
            if r_idx == 1:
                out.append("| " + " | ".join("-" * w for w in widths) + " |")
                continue
            padded = [cells[c].ljust(widths[c]) for c in range(max_cols)]
            out.append("| " + " | ".join(padded) + " |")
        return out

    def _parse_field(self, text: str, label: str) -> str:
        m = re.search(rf"^{label}:\s*(.+)$", text, re.MULTILINE | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    def _research_block(self, ctx: ArticleContext) -> str:
        serp = ctx.serp_data.get("results", [])[:5]
        serp_lines = "\n".join(
            f"- {self._compact(r.get('title', ''), 70)}: "
            f"{self._compact(r.get('snippet', ''), MAX_SNIPPET_CHARS)}"
            for r in serp[:MAX_RESEARCH_LINES]
        )
        entities = ", ".join(ctx.required_entities[:12])
        gaps = ", ".join(ctx.tfidf_gaps[:8])
        kw = ctx.keyword_brief.get("related_keywords", [])[:8]
        batch_ctx = self._compact(ctx.batch_context, MAX_BATCH_CONTEXT_CHARS)
        return f"""
## SERP competitors
{serp_lines or 'N/A'}

## Topical entities to include naturally
{entities or 'N/A'}

## TF-IDF gap terms
{gaps or 'N/A'}

## Related keywords
{', '.join(kw) if kw else 'N/A'}

{batch_ctx}
"""

    @staticmethod
    def _compact(text: str, limit: int) -> str:
        t = re.sub(r"\s+", " ", (text or "")).strip()
        if len(t) <= limit:
            return t
        return t[: max(0, limit - 3)].rstrip() + "..."

    def _content_type_guide(self, ctx: ArticleContext) -> str:
        guides = {
            "listicle": "Use numbered H2 sections. Include a comparison table in one section.",
            "informational": "Problem → solution structure. Educational tone with actionable advice.",
            "promotional": "Benefits-focused with soft CTA. No fake statistics or unverifiable claims.",
        }
        return guides.get(ctx.content_type, guides["informational"])

    async def _step_outline(self, ctx: ArticleContext, feedback: str = "") -> str:
        prompt = f"""Create an article outline for: "{ctx.topic}"
Primary keyword: {ctx.keyword}
Content type: {ctx.content_type}
Target words: 1200-1500
{self._content_type_guide(ctx)}

{SEVEN_SECTION_FORMAT}

You MUST produce exactly these 7 H2 sections (in this order, no extras, no omissions):
## Introduction
## Background
## Why It Matters
## Core Strategy
## Step by Step Implementation
## Best Practices and Common Mistakes
## FAQ and Conclusion

Under each H2, add 1-3 H3 sub-bullets relevant to the topic ("{ctx.topic}").
Output H2 and H3 headings only (no body paragraphs).

{self._research_block(ctx)}
User instructions: {ctx.user_instructions or 'None'}
{feedback}"""
        return await self.llm.generate(SYSTEM_PROMPT, prompt, temperature=0.5, max_tokens=1200)

    async def _step_title_meta(self, ctx: ArticleContext, feedback: str = "") -> str:
        prompt = f"""Write ONLY title and meta for: "{ctx.topic}"
Keyword: {ctx.keyword}

RULES:
- TITLE: max 60 characters, include keyword, NO em-dash, pipe, or colon
- META: max 155 characters, include keyword and a clear CTA

Output exactly:
TITLE: your title here
META: your meta here

{feedback}"""
        return await self.llm.generate(SYSTEM_PROMPT, prompt, temperature=0.4, max_tokens=300)

    async def _step_aeo_intro(self, ctx: ArticleContext, feedback: str = "") -> str:
        outline = self._steps.get("outline", "")
        prompt = f"""Write the "## Introduction" section for: "{ctx.topic}".

Rules:
- Start with the H2 heading exactly: ## Introduction
- ~140 words.
- The FIRST sentence must directly answer the searcher's core question (AEO).
- Use natural human English. Vary sentence length.
- Keyword to include naturally: {ctx.keyword}.
- Tone: {ctx.tone}.
- No H1, no frontmatter, no code fences.

Outline context:
{outline[:1500]}

{feedback}"""
        return await self.llm.generate(SYSTEM_PROMPT, prompt, temperature=0.6, max_tokens=600)

    async def _step_toc(self, ctx: ArticleContext) -> str:
        outline = self._steps.get("outline", "")
        prompt = f"""Create a markdown Table of Contents from this outline:
{outline}

Use bullet links like: - [Section Name](#section-name)
Output TOC only."""
        return await self.llm.generate(SYSTEM_PROMPT, prompt, temperature=0.3, max_tokens=800)

    async def _step_sections(self, ctx: ArticleContext, feedback: str = "") -> str:
        outline = self._steps.get("outline", "")
        is_technical = self._is_technical(ctx.topic)
        questions = ctx.keyword_brief.get("question_keywords", [])[:6]
        questions_hint = "\n".join(f"  - {q}" for q in questions) or "  - (use outline)"
        prompt = f"""Write the BODY sections (Background through Best Practices) for: "{ctx.topic}"

Outline reference:
{outline}

Write these 5 sections in this exact order, each with the exact H2 heading:
## Background          (~200 words)
## Why It Matters      (~180 words)
## Core Strategy       (~260 words, MUST include the comparison table)
## Step by Step Implementation  (~260 words, numbered list of 5-7 steps)
## Best Practices and Common Mistakes (~180 words, two short bullet groups: "Do" and "Avoid")

Do NOT write Introduction, FAQ, or Conclusion sections — those are produced separately.
Do NOT wrap the output in ``` code fences.

Requirements:
- Use the ## headings exactly as listed above (no rewording).
- Include and bold the first mention of these entities: {', '.join(ctx.required_entities[:15]) or 'N/A'}.
- Cover these gap terms naturally: {', '.join(ctx.tfidf_gaps[:8]) or 'N/A'}.
- Embed (don't list) these latent questions in the relevant sections:
{questions_hint}
- NO internal links.
- Tone: {ctx.tone}.

Mandatory visual elements:
1. The "Core Strategy" section MUST contain a markdown comparison table (3+ rows, 2+ cols, properly formatted).
2. Include AT LEAST ONE blockquote stat callout starting with `> ` and a realistic figure / rule of thumb.
3. The "Step by Step Implementation" section MUST be a numbered list ("1.", "2.", "3.") with 5-7 steps.
4. Bold the first mention of each entity using **double asterisks**.
{"5. Include AT LEAST ONE fenced ```json or ```html / ```bash code block with a real, valid example." if is_technical else "5. Include a short bulleted Quick Wins / Checklist sublist."}

{self._research_block(ctx)}
{feedback}"""
        return await self.llm.generate(
            SYSTEM_PROMPT,
            prompt,
            temperature=0.65,
            max_tokens=min(4200, int(max(ctx.word_count, 1300) * 1.8)),
        )

    async def _step_faq_conclusion(self, ctx: ArticleContext) -> str:
        paa = ctx.serp_data.get("paa", [])
        questions = []
        for item in paa[:5]:
            if isinstance(item, dict):
                questions.append(item.get("question", ""))
            elif isinstance(item, str):
                questions.append(item)
        faq_hint = "\n".join(f"- {q}" for q in questions if q)
        prompt = f"""Write the final "## FAQ and Conclusion" section for: "{ctx.topic}".

Rules:
- Use a SINGLE H2 heading exactly: ## FAQ and Conclusion
- Then 4-5 Q&A pairs, each question as an ### sub-heading and a 2-3 sentence answer.
- Then a bold marker line: **Conclusion**
- Then a short closing paragraph (~80 words) that summarises the value and includes a soft CTA.
- Keep total length ~220 words.
- No code fences, no frontmatter, no second H2 heading.

People Also Ask hints (use as inspiration, refine wording):
{faq_hint or 'Generate 4-5 relevant questions a real searcher would ask.'}

Keyword: {ctx.keyword}"""
        return await self.llm.generate(SYSTEM_PROMPT, prompt, temperature=0.55, max_tokens=1300)

    async def _step_link_placement(self, ctx: ArticleContext, feedback: str = "") -> str:
        if not ctx.external_links:
            return self._steps.get("sections", "")

        links_desc = "\n".join(
            f'- URL: {l["url"]}, anchor text: "{l["anchor"]}"' for l in ctx.external_links
        )
        sections = self._steps.get("sections", "")
        prompt = f"""Revise this article body to place external links naturally in relevant paragraphs.

Links to place (use markdown [anchor](url)):
{links_desc}

Rules:
- Each link once, contextual placement
- NO internal links
- Keep all headings and structure

Article body:
{sections[:12000]}

Output the full revised body markdown only.
{feedback}"""
        return await self.llm.generate(SYSTEM_PROMPT, prompt, temperature=0.5, max_tokens=3200)

    def run_sync(self, ctx: ArticleContext) -> str:
        import asyncio
        return asyncio.run(self.run(ctx))
