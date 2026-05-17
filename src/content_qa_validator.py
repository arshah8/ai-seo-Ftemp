"""
Comprehensive automated content QA — rule-based checks before delivery.
"""

import re
from collections import Counter
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse

from content_scorer import ContentScorer

AI_FILLER_PHRASES = [
    "in today's digital landscape",
    "it is important to note",
    "it is worth noting",
    "furthermore",
    "moreover",
    "additionally",
    "in conclusion",
    "at the end of the day",
    "game-changer",
    "leverage",
    "utilize",
    "delve",
    "dive deep",
    "navigate the complexities",
    "robust solution",
    "seamless experience",
    "ever-evolving",
    "cutting-edge",
    "holistic approach",
]

HALLUCINATION_PATTERNS = [
    r"\b\d{1,3}%\s+of\s+(?:users|people|companies)\b",
    r"\bstudies\s+show\b",
    r"\bresearch\s+proves\b",
    r"\bguaranteed\s+results\b",
    r"\b#\d+\s+(?:best|top)\b",
    r"\bas\s+seen\s+on\s+(?:forbes|cnn|bbc)\b",
]

TECHNICAL_TOPIC_HINTS = (
    "schema", "json-ld", "structured data", "api", "code", "html", "css",
    "javascript", "python", "sql", "robots.txt", "sitemap", "regex",
    "open graph", "hreflang", "canonical", "redirect", "webhook",
)

COMPARISON_SIGNALS = (" vs ", " versus ", "compare", "comparison", "best ", "top ")
DEFINITION_SIGNALS = ("what is", "definition", "meaning of", "introduction to")
TRANSACTIONAL_SIGNALS = ("buy", "price", "discount", "coupon", "free trial", "subscribe")


class ContentQAValidator:
    """Multi-layer QA validation with pass/fail and revision instructions."""

    def __init__(self, pass_threshold: float = 75.0):
        self.pass_threshold = pass_threshold
        self.scorer = ContentScorer()

    def validate(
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
    ) -> dict:
        paa_questions = self._extract_paa(serp_data)
        related_kw = keyword_brief.get("related_keywords", [])[:15]
        semantic_vars = keyword_brief.get("suggestions", [])[:20]

        seo = self.scorer.score(
            content, topic, required_entities, target_word_count=target_word_count
        )

        checks = {
            "formatting": self._check_formatting(content, topic=topic),
            "topical_coverage": self._check_topical_coverage(
                content, topic, required_entities, related_kw, paa_questions, semantic_vars
            ),
            "search_intent": self._check_search_intent(
                content, topic, serp_data, content_type
            ),
            "external_links": self._check_external_links(content, external_links),
            "faq": self._check_faq(content, paa_questions),
            "ai_patterns": self._check_ai_patterns(content),
            "hallucination_risk": self._check_hallucination(content),
            "eeat": self._check_eeat(content, external_links),
            "serp_differentiation": self._check_serp_differentiation(
                content, competitor_texts
            ),
            "brand_voice": self._check_brand_voice(content, tone),
            "instructions": self._check_user_instructions(content, user_instructions),
            "seo": {"score": seo["total"], "issues": seo.get("issues", [])},
        }

        category_scores = {k: v["score"] for k, v in checks.items() if k != "seo"}
        category_scores["seo"] = checks["seo"]["score"]

        weights = {
            "formatting": 0.08,
            "topical_coverage": 0.15,
            "search_intent": 0.12,
            "external_links": 0.10,
            "faq": 0.06,
            "ai_patterns": 0.10,
            "hallucination_risk": 0.08,
            "eeat": 0.10,
            "serp_differentiation": 0.12,
            "brand_voice": 0.04,
            "instructions": 0.05,
            "seo": 0.10,
        }

        total = round(
            sum(category_scores.get(k, 0) * weights.get(k, 0) for k in weights), 1
        )

        all_issues: List[str] = []
        critical: List[str] = []
        for name, result in checks.items():
            if name == "seo":
                all_issues.extend(result.get("issues", []))
                continue
            all_issues.extend(result.get("issues", []))
            if result.get("critical"):
                critical.extend(result["critical"])

        passed = total >= self.pass_threshold and len(critical) == 0

        return {
            "passed": passed,
            "total_score": total,
            "category_scores": category_scores,
            "checks": checks,
            "issues": all_issues,
            "critical_issues": critical,
            "revision_instructions": self._build_revision_instructions(checks, critical),
        }

    def _extract_paa(self, serp_data: dict) -> List[str]:
        questions = []
        for item in serp_data.get("paa", []):
            if isinstance(item, dict):
                q = item.get("question", "")
            else:
                q = str(item)
            if q:
                questions.append(q.strip())
        return questions

    def _check_formatting(self, content: str, topic: str = "") -> dict:
        issues = []
        critical = []
        score = 100.0

        stripped = content.strip()

        if stripped.startswith("```"):
            score -= 25
            critical.append("Article is wrapped in a code fence — output raw markdown only")

        if re.search(r"^```ya?ml\b", stripped, flags=re.IGNORECASE | re.MULTILINE):
            score -= 15
            issues.append("Frontmatter must use --- delimiters, not a ```yaml fenced block")

        if not stripped.startswith("---"):
            score -= 10
            issues.append("Add YAML frontmatter block delimited by ---")

        h1_count = len(re.findall(r"^#\s+[^#]", content, re.MULTILINE))
        if h1_count != 1:
            score -= 25
            issues.append(f"Exactly one H1 required (found {h1_count})")

        h2 = re.findall(r"^##\s+(.+)", content, re.MULTILINE)
        if len(h2) < 3:
            score -= 20
            issues.append("Need at least 3 H2 sections")

        required_h2 = [
            "introduction",
            "background",
            "why it matters",
            "core strategy",
            "step by step implementation",
            "best practices and common mistakes",
            "faq and conclusion",
        ]
        h2_lower = [h.strip().lower() for h in h2]
        missing = [r for r in required_h2 if not any(r in h for h in h2_lower)]
        if missing:
            score -= min(20, len(missing) * 4)
            issues.append(
                "Article must include all 7 mandatory H2 sections — missing: "
                + ", ".join(missing)
            )

        long_paras = [
            p for p in re.split(r"\n\n+", content)
            if len(p.split()) > 120 and not p.strip().startswith("#")
        ]
        if long_paras:
            score -= 10
            issues.append("Break up paragraphs longer than ~120 words")

        if re.search(r"^#{4,}\s", content, re.MULTILINE):
            score -= 5
            issues.append("Avoid H4+ unless necessary; keep hierarchy clean")

        # Visual / structural richness — tables, code blocks, callouts
        has_table = self._has_markdown_table(content)
        if not has_table:
            score -= 12
            issues.append("Add at least one markdown comparison table (3+ rows, 2+ columns)")

        callouts = re.findall(r"^>\s+.+", content, re.MULTILINE)
        if not callouts:
            score -= 6
            issues.append("Add at least one blockquote stat callout (line starting with '>')")

        bullets = re.findall(r"^\s*[-*]\s+", content, re.MULTILINE)
        if len(bullets) < 4:
            score -= 5
            issues.append("Add bullet lists for steps, takeaways or checklists")

        bold_count = len(re.findall(r"\*\*[^*\n]{2,}\*\*", content))
        if bold_count < 3:
            score -= 4
            issues.append("Bold the first mention of each key entity")

        if topic and any(hint in topic.lower() for hint in TECHNICAL_TOPIC_HINTS):
            if "```" not in content:
                score -= 10
                issues.append("Technical topic: add at least one fenced code block (```json/```html) with a realistic example")

        return {"score": max(0, score), "issues": issues, "critical": critical}

    @staticmethod
    def _has_markdown_table(content: str) -> bool:
        # Detect a real GFM table: header line | --- separator | at least 1 row
        pattern = re.compile(
            r"^\|.+\|\s*\n\|[\s\-\|:]+\|\s*\n(?:\|.+\|\s*\n){1,}",
            re.MULTILINE,
        )
        return bool(pattern.search(content))

    def _check_topical_coverage(
        self,
        content: str,
        topic: str,
        entities: List[str],
        related_kw: List[str],
        paa: List[str],
        semantic_vars: List[str],
    ) -> dict:
        issues = []
        critical = []
        body = content.lower()
        score = 100.0

        if topic.lower() not in body:
            score -= 30
            critical.append(f"Primary topic missing in body: {topic}")

        if entities:
            found = sum(1 for e in entities if e.lower() in body)
            ratio = found / len(entities)
            if ratio < 0.5:
                score -= 25
                issues.append(
                    f"Cover more topical entities ({found}/{len(entities)}): "
                    + ", ".join(entities[:8])
                )
            elif ratio < 0.7:
                score -= 10

        if related_kw:
            rk_found = sum(1 for k in related_kw if k.lower() in body)
            if rk_found < min(3, len(related_kw) * 0.3):
                score -= 15
                issues.append("Include more related subtopics/keywords from brief")

        if semantic_vars:
            sv_found = sum(1 for s in semantic_vars[:10] if s.lower() in body)
            if sv_found < 2:
                score -= 10
                issues.append("Add semantic keyword variations naturally")

        if paa:
            paa_hit = sum(
                1 for q in paa
                if any(w in body for w in q.lower().split()[:4] if len(w) > 3)
            )
            if paa_hit < min(2, len(paa)):
                score -= 15
                issues.append("Address more People Also Ask style questions in FAQ/body")

        wc = len(re.sub(r"^---[\s\S]*?---", "", content).split())
        if wc < 500:
            score -= 30
            critical.append(f"Thin content: only {wc} words")
        elif wc < 1200:
            score -= 20
            critical.append(f"Below target word count (1200-1500): only {wc} words — expand body sections")
        elif wc > 1700:
            score -= 8
            issues.append(f"Article is {wc} words; trim to 1200-1500 for publish-ready length")

        return {"score": max(0, score), "issues": issues, "critical": critical}

    def _check_search_intent(
        self, content: str, topic: str, serp_data: dict, content_type: str
    ) -> dict:
        issues = []
        critical = []
        score = 100.0
        body = content.lower()
        serp_titles = " ".join(
            r.get("title", "").lower() for r in serp_data.get("results", [])[:8]
        )

        serp_comparison = any(s in serp_titles for s in COMPARISON_SIGNALS)
        serp_definition = any(s in serp_titles for s in DEFINITION_SIGNALS)
        serp_transactional = any(s in serp_titles for s in TRANSACTIONAL_SIGNALS)

        article_comparison = any(
            s in body for s in (" vs ", " compared ", "comparison", "best ", "top ")
        )
        article_definition = body[:400].count(" is ") > 2 or "what is" in body[:500]
        has_table = "|" in content and "---" in content

        if serp_comparison and not article_comparison and not has_table:
            score -= 25
            critical.append(
                "SERP shows comparison intent but article lacks comparison structure/table"
            )

        if serp_definition and content_type == "promotional":
            score -= 15
            issues.append("SERP is informational/definition but content_type is promotional")

        if serp_transactional and content_type == "informational" and "buy" not in body:
            pass  # OK — informational can still rank

        if content_type == "listicle" and len(re.findall(r"^##\s+\d", content, re.MULTILINE)) < 2:
            score -= 15
            issues.append("Listicle should use numbered H2 sections")

        intro = body[:600]
        if topic.lower().split()[0] not in intro:
            score -= 10
            issues.append("Intro should align with primary topic in first 100 words")

        if not re.search(r"(learn|discover|explore|start|try|get started)", body[-800:]):
            score -= 5
            issues.append("Add appropriate CTA in conclusion")

        return {"score": max(0, score), "issues": issues, "critical": critical}

    def _check_external_links(
        self, content: str, required_links: List[dict]
    ) -> dict:
        issues = []
        critical = []
        score = 100.0

        found = re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", content)
        found_urls = {u.rstrip("/").lower() for _, u in found}
        found_anchors = {a.strip().lower() for a, _ in found}

        if required_links:
            for link in required_links:
                url = link.get("url", "").rstrip("/").lower()
                anchor = link.get("anchor", "").strip().lower()
                url_ok = any(url in u or u in url for u in found_urls)
                anchor_ok = anchor in found_anchors or any(
                    anchor in a for a in found_anchors
                )
                if not url_ok:
                    score -= 30
                    critical.append(f"Missing required external link: {link.get('url')}")
                elif not anchor_ok:
                    score -= 20
                    critical.append(
                        f"Link URL present but anchor must be exact: \"{link.get('anchor')}\""
                    )
        else:
            if found:
                score -= 0  # optional links OK

        allowed_domains = {
            urlparse(l.get("url", "")).netloc.lower() for l in required_links if l.get("url")
        }
        for anchor, url in found:
            domain = urlparse(url).netloc.lower()
            if required_links and domain and domain not in allowed_domains:
                score -= 25
                critical.append(f"Remove unapproved external link: {url}")

        return {"score": max(0, score), "issues": issues, "critical": critical}

    def _check_faq(self, content: str, paa: List[str]) -> dict:
        issues = []
        score = 100.0
        body = content.lower()

        if not re.search(r"^##\s+.*faq", content, re.MULTILINE | re.IGNORECASE):
            score -= 25
            issues.append("Add ## FAQ section with Q&A pairs")
        else:
            qa_count = len(re.findall(r"^###\s+.+\?", content, re.MULTILINE))
            qa_count += len(re.findall(r"^\*\*Q:", content, re.MULTILINE | re.IGNORECASE))
            if qa_count < 2:
                score -= 15
                issues.append("FAQ needs at least 3 question-answer pairs")

        return {"score": max(0, score), "issues": issues, "critical": []}

    def _check_ai_patterns(self, content: str) -> dict:
        issues = []
        body_lower = content.lower()
        score = 100.0
        hits = [p for p in AI_FILLER_PHRASES if p in body_lower]
        if hits:
            score -= min(40, len(hits) * 8)
            issues.append(f"Remove AI filler phrases: {', '.join(hits[:5])}")

        sentences = [s.strip() for s in re.split(r"[.!?]+", content) if len(s.split()) > 5]
        if len(sentences) >= 10:
            starters = Counter(s.split()[:2][0].lower() if len(s.split()) >= 2 else "" for s in sentences)
            common = starters.most_common(1)[0]
            if common[1] > len(sentences) * 0.25:
                score -= 15
                issues.append("Vary sentence openings — too repetitive structure")

        transition_count = sum(
            body_lower.count(t)
            for t in ("furthermore", "moreover", "additionally", "in addition")
        )
        if transition_count > 3:
            score -= 15
            issues.append("Reduce robotic transition words")

        return {"score": max(0, score), "issues": issues, "critical": []}

    def _check_hallucination(self, content: str) -> dict:
        issues = []
        critical = []
        score = 100.0

        for pat in HALLUCINATION_PATTERNS:
            if re.search(pat, content, re.IGNORECASE):
                score -= 20
                issues.append(f"Remove or substantiate unverifiable claim matching: {pat}")

        if re.search(r"\b\d{4}\s+study\b", content, re.IGNORECASE) and "http" not in content:
            score -= 10
            issues.append("Cite sources for study/year claims or remove them")

        superlatives = len(re.findall(
            r"\b(best|#1|only|always|never|guaranteed|proven)\b", content, re.IGNORECASE
        ))
        if superlatives > 8:
            score -= 15
            issues.append("Reduce absolute/superlative claims without evidence")

        return {"score": max(0, score), "issues": issues, "critical": critical}

    def _check_eeat(self, content: str, external_links: List[dict]) -> dict:
        issues = []
        score = 100.0
        body = content.lower()

        experience_signals = (
            "for example", "in practice", "workflow", "step-by-step",
            "case study", "when we", "you can", "try this",
        )
        exp_hits = sum(1 for s in experience_signals if s in body)
        if exp_hits < 2:
            score -= 15
            issues.append("Add experiential signals: examples, workflows, practical steps")

        if len(re.findall(r"^##\s+", content, re.MULTILINE)) >= 3:
            depth_words = len(content.split())
            if depth_words < 1200:
                score -= 10
                issues.append("Increase expertise depth for topic coverage")

        if external_links:
            score += 0
        else:
            score -= 5
            issues.append("Consider credible external references where appropriate")

        trust_phrases = ("according to", "source:", "data from", "research from")
        if not any(t in body for t in trust_phrases) and "http" in content:
            pass  # links provide some trust

        deceptive = re.search(
            r"\b(cure|guaranteed|instant|secret|they don't want you)\b", body
        )
        if deceptive:
            score -= 25
            issues.append("Remove deceptive or sensational trust-breaking language")

        return {"score": max(0, score), "issues": issues, "critical": []}

    def _check_serp_differentiation(
        self, content: str, competitor_texts: List[str]
    ) -> dict:
        issues = []
        critical = []
        score = 100.0

        if not competitor_texts:
            return {"score": 85, "issues": ["No competitor corpus for uniqueness check"], "critical": []}

        article_shingles = self._shingles(content.lower(), 5)
        if not article_shingles:
            return {"score": 50, "issues": ["Content too short for differentiation analysis"], "critical": []}

        max_overlap = 0.0
        for comp in competitor_texts:
            comp_shingles = self._shingles(comp.lower(), 5)
            if not comp_shingles:
                continue
            overlap = len(article_shingles & comp_shingles) / max(len(article_shingles), 1)
            max_overlap = max(max_overlap, overlap)

        if max_overlap > 0.35:
            score -= 35
            critical.append(
                f"Content too similar to competitors (overlap {max_overlap:.0%}) — add unique insights"
            )
        elif max_overlap > 0.25:
            score -= 15
            issues.append("Add more original examples and non-regurgitated explanations")

        unique_markers = (
            "our recommendation", "key takeaway", "in summary", "pro tip",
            "common mistake", "bottom line",
        )
        if not any(m in content.lower() for m in unique_markers):
            score -= 10
            issues.append("Add unique value layer: takeaways, opinions, or original framing")

        return {"score": max(0, score), "issues": issues, "critical": critical}

    def _shingles(self, text: str, n: int) -> Set[str]:
        words = re.findall(r"\w+", text)
        if len(words) < n:
            return set()
        return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}

    def _check_brand_voice(self, content: str, tone: str) -> dict:
        issues = []
        score = 100.0
        body = content.lower()

        if tone == "professional":
            casual = len(re.findall(r"\b(gonna|wanna|kinda|awesome|super)\b", body))
            if casual > 2:
                score -= 15
                issues.append("Reduce casual slang for professional tone")

        if tone == "conversational" and "you" not in body[:2000]:
            score -= 10
            issues.append("Use second person (you) for conversational tone")

        return {"score": max(0, score), "issues": issues, "critical": []}

    def _check_user_instructions(self, content: str, instructions: str) -> dict:
        issues = []
        score = 100.0
        if not instructions.strip():
            return {"score": 100, "issues": [], "critical": []}

        body = content.lower()
        inst_lower = instructions.lower()
        if "comparison table" in inst_lower and "|" not in content:
            score -= 25
            issues.append("User requested comparison table — add markdown table")
        if "faq" in inst_lower and "faq" not in body:
            score -= 15
            issues.append("User requested FAQ — ensure FAQ section exists")

        return {"score": max(0, score), "issues": issues, "critical": []}

    def _build_revision_instructions(self, checks: dict, critical: List[str]) -> str:
        lines = ["Fix ALL of the following issues in the article:", ""]
        if critical:
            lines.append("CRITICAL (must fix):")
            for c in critical:
                lines.append(f"- {c}")
            lines.append("")

        for name, result in checks.items():
            if name == "seo":
                for i in result.get("issues", []):
                    lines.append(f"- [SEO] {i}")
                continue
            for i in result.get("issues", []):
                lines.append(f"- [{name}] {i}")

        lines.extend([
            "",
            "Writing rules:",
            "- Simple English, human tone, short varied sentences",
            "- No AI filler phrases",
            "- No unverifiable statistics or fake studies",
            "- Keep required external links with EXACT anchor text",
            "- Do not add unapproved external links",
            "- Preserve markdown structure and frontmatter",
        ])
        return "\n".join(lines)
