"""
End-to-end article pipeline: research → NLP → writing → scoring → vault save.
"""

import asyncio
import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent.parent))

from batch_context import BatchContextManager
from article_qa_loop import ArticleQALoop
from content_scorer import ContentScorer
from delivery import send_article_docx
from keyword_engine import KeywordEngine
from llm_client import LLMClient
from nlp_engine import NLPEngine
from rate_limiter import RateLimiter
from request_validator import RequestValidator, ValidationError
from serp_scraper import SerpScraper

logger = logging.getLogger(__name__)


def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[-\s]+", "_", slug).strip("_")[:60]


# Keep article length in publish-ready range (set by user's spec).
ARTICLE_MIN_WORDS = int(os.getenv("ARTICLE_MIN_WORDS", "1200"))
ARTICLE_MAX_WORDS = int(os.getenv("ARTICLE_MAX_WORDS", "1500"))


def _clamp_word_count(value: Any) -> int:
    """Clamp the requested word count to the publish-ready band (1200-1500)."""
    try:
        n = int(value or 0)
    except (TypeError, ValueError):
        n = 0
    if n < ARTICLE_MIN_WORDS:
        return ARTICLE_MIN_WORDS + 100
    if n > ARTICLE_MAX_WORDS:
        return ARTICLE_MAX_WORDS
    return n

def _unwrap_outer_code_fence(content: str) -> str:
    """Strip a single ```...``` fence wrapping the entire article."""
    if not content:
        return content
    text = content.strip()
    m = re.match(r"^```(?:[a-zA-Z0-9_-]+)?\s*\n([\s\S]*?)\n```\s*$", text)
    if m:
        return m.group(1).strip()
    return content


def _fix_yaml_fence_frontmatter(content: str) -> str:
    """Convert a leading ```yaml ... ``` block into proper --- frontmatter."""
    if not content:
        return content
    m = re.match(r"^\s*```ya?ml\s*\n([\s\S]*?)\n```\s*\n", content, flags=re.IGNORECASE)
    if not m:
        return content
    body = content[m.end():]
    return f"---\n{m.group(1).strip()}\n---\n\n{body.lstrip()}"


def _remove_stray_terminal_fence(content: str) -> str:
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


def sanitize_final_article(content: str) -> str:
    """Final guardrail against duplicated article blocks and stray fences from revision loops."""
    if not content:
        return content
    cleaned = _unwrap_outer_code_fence(content)
    cleaned = _fix_yaml_fence_frontmatter(cleaned)
    cleaned = re.sub(r"\n{4,}", "\n\n\n", cleaned).strip()
    h1_matches = list(re.finditer(r"^#\s+.+$", cleaned, flags=re.MULTILINE))
    if len(h1_matches) > 1:
        first_h1 = h1_matches[0].group(0).strip().lower()
        lines = cleaned.splitlines()
        first_seen = False
        for idx, line in enumerate(lines):
            if re.match(r"^#\s+.+$", line):
                if line.strip().lower() == first_h1:
                    if not first_seen:
                        first_seen = True
                    else:
                        lines[idx] = ""
        cleaned = re.sub(r"\n{4,}", "\n\n\n", "\n".join(lines)).strip()
    cleaned = _normalize_markdown_tables(cleaned)
    cleaned = _remove_stray_terminal_fence(cleaned)
    return cleaned

def _normalize_markdown_tables(content: str) -> str:
    lines = content.splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        if "|" in lines[i] and i + 1 < len(lines):
            sep = lines[i + 1].strip()
            if sep.startswith("|") and re.fullmatch(r"[|\-:\s]+", sep):
                block = [lines[i], lines[i + 1]]
                j = i + 2
                while j < len(lines) and "|" in lines[j]:
                    block.append(lines[j])
                    j += 1
                out.extend(_normalize_table_block(block))
                i = j
                continue
        out.append(lines[i].rstrip())
        i += 1
    return "\n".join(out).strip()

def _normalize_table_block(rows: List[str]) -> List[str]:
    split_rows: List[List[str]] = []
    max_cols = 0
    for row in rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        split_rows.append(cells)
        max_cols = max(max_cols, len(cells))
    for cells in split_rows:
        while len(cells) < max_cols:
            cells.append("")
    widths = [3] * max_cols
    for ridx, cells in enumerate(split_rows):
        if ridx == 1:
            continue
        for cidx, cell in enumerate(cells):
            widths[cidx] = max(widths[cidx], len(cell))
    normalized: List[str] = []
    for ridx, cells in enumerate(split_rows):
        if ridx == 1:
            normalized.append("| " + " | ".join("-" * w for w in widths) + " |")
        else:
            padded = [cells[c].ljust(widths[c]) for c in range(max_cols)]
            normalized.append("| " + " | ".join(padded) + " |")
    return normalized


def write_keyword_brief(vault_path: Path, topic: str, brief: dict) -> Path:
    slug = _slugify(topic)
    path = vault_path / "Content_Briefs" / f"KEYWORD_BRIEF_{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)

    keywords = brief.get("keywords", [])
    by_intent = brief.get("by_intent", {})
    clusters = brief.get("clusters", [])
    questions = brief.get("question_keywords", [])
    source = brief.get("source", "google_suggest")
    ads_error = brief.get("ads_error")

    metrics_rows = "\n".join(
        f"| {kw['keyword'][:60]} | {kw.get('avg_monthly_searches', 0):,} "
        f"| {kw.get('competition', 'unknown')} | ${kw.get('low_cpc', 0):.2f} - ${kw.get('high_cpc', 0):.2f} "
        f"| {kw.get('source', 'n/a')} |"
        for kw in keywords[:25]
    ) or "| - | - | - | - | - |"

    cluster_lines = ""
    for c in clusters[:6]:
        cluster_lines += (
            f"\n### {c['head']} ({c['size']} keywords, {c['total_volume']:,} total searches)\n"
            + "\n".join(f"- {k}" for k in c["keywords"][:8])
            + "\n"
        )

    def _intent_block(name: str) -> str:
        items = by_intent.get(name, [])[:10]
        return "\n".join(f"- {s}" for s in items) or "- (none)"

    content = f"""---
type: keyword_brief
topic: {topic}
primary_keyword: {brief.get('primary_keyword', topic)}
source: {source}
total_keywords: {len(keywords)}
created: {datetime.now().isoformat()}
---

# Keyword Brief: {topic}

**Primary keyword:** {brief.get('primary_keyword', topic)}
**Data source:** {source}
**Total keyword ideas:** {len(keywords)}
{f"**Ads API status:** {ads_error}" if ads_error else ""}

## Keyword Metrics (Top 25 by Search Volume)

| Keyword | Monthly Searches | Competition | CPC Range | Source |
|---------|------------------|-------------|-----------|--------|
{metrics_rows}

## Topic Clusters
{cluster_lines or "_(no clusters identified)_"}

## Question Keywords (FAQ / PAA seeds)
{chr(10).join(f'- {q}' for q in questions[:12]) or "- (none)"}

## By Intent

### Informational
{_intent_block('informational')}

### Commercial
{_intent_block('commercial')}

### Transactional
{_intent_block('transactional')}
"""
    path.write_text(content)
    return path


def write_serp_analysis(vault_path: Path, topic: str, serp: dict, competitors: List[dict]) -> Path:
    slug = _slugify(topic)
    path = vault_path / "Content_Briefs" / f"SERP_ANALYSIS_{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    results = serp.get("results", [])
    rows = "\n".join(
        f"| {i+1} | {(r.get('title') or '')[:60]} | {(r.get('url') or '')[:70]} | {(r.get('snippet') or '')[:90]} |"
        for i, r in enumerate(results[:10])
    )

    comp_sections = ""
    for c in competitors:
        if c.get("error"):
            comp_sections += f"\n### {c.get('url', 'Competitor')} _(scrape error: {c.get('error')})_\n"
            continue
        headings = c.get("headings", [])
        comp_sections += (
            f"\n### {c.get('title') or c.get('url') or 'Competitor'}\n"
            f"- URL: {c.get('url', '')}\n"
            f"- Word count: {c.get('word_count', 0)}\n"
            f"- H1: {c.get('h1', '')}\n"
            f"- Top headings: {', '.join(headings[:10]) or '(none)'}\n"
        )

    error_block = ""
    if serp.get("error"):
        error_block = (
            f"\n> SERP fetch encountered: `{serp.get('error')}` "
            f"(status {serp.get('status_code')}). Falling back to keyword + entity data.\n"
        )

    related = serp.get("related_searches", []) or []
    paa = serp.get("paa", []) or []

    content = f"""---
type: serp_analysis
topic: {topic}
country: {serp.get('country', 'us')}
language: {serp.get('language', 'en')}
results_found: {len(results)}
created: {datetime.now().isoformat()}
---

# SERP Analysis: {topic}
{error_block}
## Top Results

| Rank | Title | URL | Snippet |
|------|-------|-----|---------|
{rows or '| - | - | - | - |'}

## People Also Ask
{chr(10).join(f'- {p}' for p in paa[:10]) or '- (none returned)'}

## Related Searches
{chr(10).join(f'- {r}' for r in related[:10]) or '- (none returned)'}

## Featured Snippet
{serp.get('featured_snippet') or '(none)'}

## Competitor Deep Dive
{comp_sections or '_(no competitors scraped)_'}
"""
    path.write_text(content)
    return path


def save_draft(vault_path: Path, topic: str, content: str, score: dict) -> Path:
    slug = _slugify(topic)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = vault_path / "Drafts" / f"DRAFT_{ts}_{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    header = f"\nquality_score: {score.get('total', 0)}\n"
    if content.startswith("---"):
        content = content.replace("---\n", f"---\n{header.strip()}\n", 1)
    path.write_text(content)
    return path


def save_qa_report(vault_path: Path, topic: str, qa_report: dict, request: dict) -> Path:
    slug = _slugify(topic)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = vault_path / "Logs" / f"QA_REPORT_{ts}_{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    scores = qa_report.get("category_scores", {})
    lines = "\n".join(f"- {k}: {v}" for k, v in scores.items())
    issues = "\n".join(f"- {i}" for i in qa_report.get("issues", [])[:30])
    content = f"""---
type: qa_report
topic: {topic}
passed: {qa_report.get('passed', False)}
total_score: {qa_report.get('total_score', 0)}
iterations: {qa_report.get('iterations', 0)}
requester: {request.get('email', '')}
created: {datetime.now().isoformat()}
---

# QA Report: {topic}

**Passed:** {qa_report.get('passed')} | **Score:** {qa_report.get('total_score')}/100

## Category Scores
{lines}

## Issues
{issues or '- None'}
"""
    path.write_text(content)
    return path


def save_approved(
    vault_path: Path, topic: str, content: str, qa_report: dict, request: dict
) -> Path:
    """Save auto-approved article (QA passed)."""
    slug = _slugify(topic)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = vault_path / "Approved" / f"APPROVED_{ts}_{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    header = (
        f"recipient_email: {request.get('email', '')}\n"
        f"sender_email: {request.get('email', '')}\n"
        f"qa_score: {qa_report.get('total_score', 0)}\n"
        f"auto_approved: true\n"
    )
    if content.startswith("---"):
        content = content.replace("---\n", f"---\n{header}", 1)
    path.write_text(content)
    return path


def save_pending_approval(
    vault_path: Path, topic: str, draft_path: Path, qa_report: dict, request: dict
) -> Path:
    """Fallback when QA did not pass after max iterations."""
    slug = _slugify(topic)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = vault_path / "Pending_Approval" / f"APPROVAL_{ts}_{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    content = f"""---
type: approval_request
topic: {topic}
draft_file: {draft_path.name}
quality_score: {qa_report.get('total_score', 0)}
requester: {request.get('email', '')}
created: {datetime.now().isoformat()}
status: needs_manual_review
---

# Manual Review Required: {topic}

QA did not fully pass after automated iterations.

**Score:** {qa_report.get('total_score', 0)}/100

## Critical Issues
{chr(10).join(f'- {i}' for i in qa_report.get('critical_issues', [])) or '- See QA log'}

Draft: `{draft_path}`
"""
    path.write_text(content)
    return path


class ArticlePipelineRunner:
    """Runs full article generation for one or more topics."""

    def __init__(self, vault_path: Path):
        self.vault_path = Path(vault_path)
        self.llm = LLMClient()
        self.keyword_engine = KeywordEngine()
        self.rate_limiter = RateLimiter(str(self.vault_path / ".rate_limits.db"))
        self.serp_scraper = SerpScraper(on_scrape_call=self.rate_limiter.record_scraping_call)
        self.nlp_engine = NLPEngine()
        self.scorer = ContentScorer()
        self.validator = RequestValidator()
        self.threshold = int(os.getenv("CONTENT_SCORE_THRESHOLD", "65"))
        self.qa_loop = ArticleQALoop(self.llm)
        self.auto_deliver = os.getenv("AUTO_DELIVER_ON_QA_PASS", "true").lower() == "true"

        from skills.content_writing.pipeline import ArticleContext, ContentWritingPipeline

        self._ArticleContext = ArticleContext
        self._ContentWritingPipeline = ContentWritingPipeline
        self.writing_pipeline = ContentWritingPipeline(self.llm)

    def process_content_idea(self, filepath: Path, content: str) -> bool:
        """Process a Content_Ideas markdown file."""
        try:
            meta = self._parse_frontmatter(content)
            request = self.validator.validate_markdown_request(content, meta)
        except ValidationError as e:
            logger.error("Validation failed for %s: %s", filepath.name, e)
            return False

        try:
            self.rate_limiter.assert_allowed(request["email"], request["articles"])
        except Exception as e:
            logger.error("Rate limit: %s", e)
            return False

        batch_ctx = BatchContextManager()
        success = True

        for topic in request["topics"]:
            try:
                self._process_single_article(topic, request, batch_ctx)
            except Exception as e:
                logger.error("Failed article %s: %s", topic, e)
                success = False

        return success

    def _process_single_article(
        self, topic: str, request: dict, batch_ctx: BatchContextManager
    ) -> None:
        target_word_count = _clamp_word_count(request.get("word_count"))
        scrape_enabled = self.rate_limiter.check_scraping_budget()
        if not scrape_enabled:
            logger.warning("ScrapingFish daily budget reached; continuing without live SERP data")

        keyword_enabled = os.getenv("KEYWORD_RESEARCH_ENABLED", "true").lower() == "true"
        if keyword_enabled:
            brief = self.keyword_engine.build_keyword_brief(
                topic,
                country=request.get("target_country", "us"),
                language=request.get("target_language", "en"),
            )
        else:
            logger.info("Keyword research disabled via KEYWORD_RESEARCH_ENABLED=false")
            brief = {
                "primary_keyword": topic,
                "source": "disabled",
                "ads_error": "keyword_research_disabled",
                "keywords": [{
                    "keyword": topic,
                    "avg_monthly_searches": 0,
                    "competition": "unknown",
                    "competition_index": 0,
                    "low_cpc": 0.0,
                    "high_cpc": 0.0,
                    "source": "disabled",
                }],
                "suggestions": [topic],
                "related_keywords": [topic],
                "question_keywords": [],
                "by_intent": {
                    "informational": [topic],
                    "commercial": [],
                    "transactional": [],
                },
                "by_intent_metrics": {
                    "informational": [],
                    "commercial": [],
                    "transactional": [],
                },
                "clusters": [],
            }
        write_keyword_brief(self.vault_path, topic, brief)

        serp = {
            "keyword": topic,
            "country": request.get("target_country", "us"),
            "language": request.get("target_language", "en"),
            "results": [],
            "paa": [],
            "featured_snippet": "",
            "fallback_reason": "",
        }
        competitors: List[dict] = []

        if scrape_enabled:
            serp = self.serp_scraper.scrape_serp(
                topic,
                country=request.get("target_country", "us"),
                lang=request.get("target_language", "en"),
            )
            urls = [r["url"] for r in serp.get("results", [])[:3] if r.get("url")]
            if urls:
                competitors = self.serp_scraper.scrape_competitors(urls, max_pages=5)

            if serp.get("error"):
                serp["fallback_reason"] = f"scraping_error:{serp.get('error')}"
                logger.warning(
                    "SERP scraping unavailable (%s). Continuing with keyword-only context.",
                    serp.get("error"),
                )
        else:
            serp["fallback_reason"] = "daily_budget_exceeded"

        comp_texts = []
        for c in competitors:
            comp_texts.append(" ".join(c.get("paragraphs", [])))

        entities = self.nlp_engine.extract_topical_entities(comp_texts)
        tfidf_gaps = self.nlp_engine.calculate_tfidf_keywords("", comp_texts)
        self.nlp_engine.unload()

        write_serp_analysis(self.vault_path, topic, serp, competitors)

        ctx = self._ArticleContext(
            topic=topic,
            content_type=request.get("content_type", "informational"),
            tone=request.get("tone", "professional"),
            word_count=target_word_count,
            keyword_brief=brief,
            serp_data=serp,
            required_entities=entities,
            tfidf_gaps=tfidf_gaps,
            external_links=request.get("external_links", []),
            batch_context=batch_ctx.get_context_prompt(),
            user_instructions=request.get("instructions", ""),
        )

        draft = asyncio.run(self.writing_pipeline.run(ctx))
        score = self.scorer.score(
            draft, topic, entities,
            target_word_count=target_word_count,
        )

        if score["total"] < self.threshold:
            logger.info("Score %s below threshold, retrying failed steps", score["total"])
            failed = score.get("failed_steps", ["sections"])
            draft = asyncio.run(
                self.writing_pipeline.retry_steps(ctx, failed, score.get("issues", []))
            )

        qa_result = asyncio.run(
            self.qa_loop.run_until_pass(
                content=draft,
                topic=topic,
                keyword_brief=brief,
                serp_data=serp,
                competitor_texts=comp_texts,
                required_entities=entities,
                external_links=request.get("external_links", []),
                content_type=request.get("content_type", "informational"),
                tone=request.get("tone", "professional"),
                target_word_count=target_word_count,
                user_instructions=request.get("instructions", ""),
            )
        )

        draft = sanitize_final_article(qa_result["content"])
        qa_report = qa_result["qa_report"]
        qa_report["iterations"] = qa_result.get("iterations", 0)

        final_score = self.scorer.score(
            draft, topic, entities,
            target_word_count=target_word_count,
        )
        qa_report["seo_score"] = final_score.get("total", 0)

        draft_path = save_draft(self.vault_path, topic, draft, {
            "total": qa_report.get("total_score", 0),
            **final_score,
        })
        save_qa_report(self.vault_path, topic, qa_report, request)

        recipient = request.get("email", "")

        if qa_result.get("deliverable") and self.auto_deliver and recipient:
            approved_path = save_approved(self.vault_path, topic, draft, qa_report, request)
            send_article_docx(
                self.vault_path,
                recipient,
                topic,
                draft,
                qa_score=qa_report.get("total_score", 0),
            )
            published = self.vault_path / "Published" / approved_path.name
            self.vault_path.joinpath("Published").mkdir(parents=True, exist_ok=True)
            approved_path.rename(published)
            logger.info("Auto-delivered article to %s (QA %.1f)", recipient, qa_report.get("total_score"))
        else:
            save_pending_approval(self.vault_path, topic, draft_path, qa_report, request)
            logger.warning(
                "Article %s needs manual review (QA score %.1f, deliverable=%s)",
                topic,
                qa_report.get("total_score", 0),
                qa_result.get("deliverable"),
            )

        batch_ctx.add_completed_article(topic, draft, entities)
        self.rate_limiter.record_article(request["email"], topic)
        logger.info(
            "Article complete: %s (QA %.1f, iterations %s)",
            topic,
            qa_report.get("total_score", 0),
            qa_result.get("iterations"),
        )

    def _parse_frontmatter(self, content: str) -> dict:
        meta = {}
        m = re.search(r"^---\s*\n([\s\S]*?)\n---", content)
        if m:
            for line in m.group(1).split("\n"):
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
        return meta

    def close(self) -> None:
        self.rate_limiter.close()
