"""
Post-generation content quality and SEO scorer.
"""

import re
from typing import Dict, List, Optional


class ContentScorer:
    """Score generated content before approval."""

    FORBIDDEN_TITLE_CHARS = ("—", "–", "|", ":", "»", "«", "•")

    def score(
        self,
        content: str,
        keyword: str,
        required_entities: Optional[List[str]] = None,
        min_word_count: int = 500,
        target_word_count: int = 2000,
    ) -> dict:
        required_entities = required_entities or []
        title = self._extract_title(content)
        meta = self._extract_meta(content)

        title_score = self._score_title(title, keyword)
        meta_score = self._score_meta(meta, keyword)
        keyword_density = self._keyword_density_score(content, keyword)
        heading_score = self._heading_score(content)
        entity_coverage = self._entity_coverage(content, required_entities)
        readability = self._readability_score(content)
        word_count = self._word_count(content)
        word_count_score = self._word_count_score(word_count, min_word_count, target_word_count)
        link_score = self._link_count_score(content)

        issues = []
        if title_score < 70:
            issues.append("Title: must be <=60 chars, include keyword, no em-dash/pipe/colon")
        if meta_score < 70:
            issues.append("Meta: must be <=155 chars with keyword and CTA")
        if keyword_density < 50:
            issues.append("Keyword not present enough in body and headings")
        if entity_coverage < 50 and required_entities:
            issues.append(f"Cover more topical entities: {', '.join(required_entities[:8])}")
        if word_count_score < 60:
            issues.append(f"Word count {word_count} below target ~{target_word_count}")

        weights = {
            "title_score": 0.15,
            "meta_score": 0.12,
            "keyword_density": 0.15,
            "heading_structure": 0.12,
            "entity_coverage": 0.15,
            "readability": 0.10,
            "word_count": 0.11,
            "external_links": 0.10,
        }

        scores = {
            "title_score": title_score,
            "meta_score": meta_score,
            "keyword_density": keyword_density,
            "heading_structure": heading_score,
            "entity_coverage": entity_coverage,
            "readability": readability,
            "word_count": word_count_score,
            "external_links": link_score,
        }

        total = round(sum(scores[k] * weights[k] for k in weights), 1)

        return {
            "total": total,
            **scores,
            "word_count_actual": word_count,
            "issues": issues,
            "failed_steps": self._failed_steps(scores),
        }

    def _failed_steps(self, scores: dict) -> List[str]:
        mapping = {
            "title_score": "title_meta",
            "meta_score": "title_meta",
            "keyword_density": "sections",
            "heading_structure": "outline",
            "entity_coverage": "sections",
            "readability": "sections",
            "word_count": "sections",
            "external_links": "link_placement",
        }
        failed = set()
        for key, val in scores.items():
            if val < 65 and key in mapping:
                failed.add(mapping[key])
        return list(failed)

    def _extract_title(self, content: str) -> str:
        m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if m:
            return m.group(1).strip()
        m = re.search(r"title:\s*['\"]?(.+?)['\"]?\s*$", content, re.MULTILINE | re.IGNORECASE)
        return m.group(1).strip() if m else ""

    def _extract_meta(self, content: str) -> str:
        m = re.search(
            r"meta[_\s]?description:\s*['\"]?(.+?)['\"]?\s*$",
            content,
            re.MULTILINE | re.IGNORECASE,
        )
        if m:
            return m.group(1).strip()
        m = re.search(r"\*\*Meta Description:\*\*\s*(.+)", content, re.IGNORECASE)
        return m.group(1).strip() if m else ""

    def _score_title(self, title: str, keyword: str) -> float:
        if not title:
            return 0
        score = 100.0
        if len(title) > 60:
            score -= 40
        if keyword.lower() not in title.lower():
            score -= 30
        if any(c in title for c in self.FORBIDDEN_TITLE_CHARS):
            score -= 35
        return max(0, score)

    def _score_meta(self, meta: str, keyword: str) -> float:
        if not meta:
            return 20
        score = 100.0
        if len(meta) > 155:
            score -= 35
        if keyword.lower() not in meta.lower():
            score -= 25
        cta_words = ("learn", "discover", "find", "get", "start", "read", "explore", "try")
        if not any(w in meta.lower() for w in cta_words):
            score -= 20
        return max(0, score)

    def _keyword_density_score(self, content: str, keyword: str) -> float:
        body = content.lower()
        kw = keyword.lower()
        if kw not in body:
            return 0
        count = body.count(kw)
        words = len(body.split())
        if words == 0:
            return 0
        density = (count / words) * 100
        if 0.3 <= density <= 2.5:
            return 100
        if density < 0.3:
            return 50
        return 70

    def _heading_score(self, content: str) -> float:
        h2 = len(re.findall(r"^##\s+", content, re.MULTILINE))
        h3 = len(re.findall(r"^###\s+", content, re.MULTILINE))
        if h2 >= 3:
            return min(100, 60 + h2 * 5 + h3 * 2)
        if h2 >= 1:
            return 60
        return 30

    def _entity_coverage(self, content: str, entities: List[str]) -> float:
        if not entities:
            return 100
        found = sum(1 for e in entities if e.lower() in content.lower())
        return round(100 * found / len(entities), 1)

    def _readability_score(self, content: str) -> float:
        sentences = re.split(r"[.!?]+", content)
        sentences = [s for s in sentences if len(s.split()) > 3]
        if not sentences:
            return 50
        avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
        if 12 <= avg_len <= 22:
            return 90
        if 8 <= avg_len <= 28:
            return 75
        return 60

    def _word_count(self, content: str) -> int:
        body = re.sub(r"^---[\s\S]*?---", "", content, count=1)
        body = re.sub(r"^#.+$", "", body, flags=re.MULTILINE)
        return len(body.split())

    def _word_count_score(self, count: int, min_w: int, target: int) -> float:
        if count < min_w:
            return max(0, 50 * count / min_w)
        if count >= target * 0.85:
            return 100
        return 70 + 30 * (count - min_w) / max(target - min_w, 1)

    def _link_count_score(self, content: str) -> float:
        links = re.findall(r"\[([^\]]+)\]\(https?://[^)]+\)", content)
        if len(links) >= 1:
            return min(100, 60 + len(links) * 15)
        return 40
