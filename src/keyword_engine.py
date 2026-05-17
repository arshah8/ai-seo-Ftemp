"""
Keyword research pipeline.

Primary source : Google Ads Keyword Planner (volume, competition, CPC)
Fallback source: Google Suggest (free autocomplete expansion)

Returns a unified brief with metrics, intent clusters and question keywords.
"""

import logging
import re
import time
from typing import Dict, List, Optional
from urllib.parse import quote_plus

import requests

from google_ads_keywords import GoogleAdsKeywordsClient, micros_to_dollars

logger = logging.getLogger(__name__)

COMMERCIAL_MODIFIERS = ("best", "top", "review", "vs", "compare", "buy", "price", "cheap")
TRANSACTIONAL_MODIFIERS = ("buy", "purchase", "order", "discount", "deal", "coupon", "subscribe", "hire")
INFORMATIONAL_MODIFIERS = ("how", "what", "why", "guide", "tutorial", "tips", "learn", "meaning", "ideas")
QUESTION_STARTERS = ("how", "what", "why", "when", "where", "who", "is", "are", "does", "can")


class KeywordEngine:
    """Build keyword briefs from Google Ads + Google Suggest."""

    def __init__(self) -> None:
        self.ads_client = GoogleAdsKeywordsClient()

    # ---------- Free expansion (always available) ----------

    def google_suggest(self, seed: str, max_suggestions: int = 20) -> List[str]:
        """Free Google Autocomplete API."""
        url = (
            "http://suggestqueries.google.com/complete/search"
            f"?client=firefox&q={quote_plus(seed)}"
        )
        try:
            response = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            data = response.json()
            if len(data) >= 2 and isinstance(data[1], list):
                suggestions = [s for s in data[1] if isinstance(s, str)]
                return list(dict.fromkeys(suggestions))[:max_suggestions]
        except Exception as e:
            logger.warning("Google Suggest failed for %s: %s", seed, e)
        return []

    def _expand_seeds(self, topic: str) -> List[str]:
        """Build a small set of seed phrases for Suggest/Ads to broaden recall."""
        core = topic.strip()
        # Try a shorter "head" version for sentence-style topics
        short = self._head_phrase(core)
        candidates = [
            core,
            short,
            f"how to {short}",
            f"best {short}",
            f"{short} guide",
            f"{short} examples",
            f"{short} benefits",
        ]
        seen = []
        for c in candidates:
            c = c.strip()
            if c and c not in seen:
                seen.append(c)
        return seen

    @staticmethod
    def _head_phrase(topic: str) -> str:
        """Strip leading question words and trailing year to get a short head term."""
        t = re.sub(r"^(how|what|why|where|when|does|do|is|are|can)\s+", "", topic, flags=re.IGNORECASE)
        t = re.sub(r"\s+in\s+\d{4}\s*$", "", t, flags=re.IGNORECASE).strip(" .")
        # Keep ~4-6 leading words for the head phrase
        words = t.split()
        return " ".join(words[:6]) if words else topic

    # ---------- Intent classification ----------

    def _classify_intent(self, keyword: str) -> str:
        kw = keyword.lower()
        if any(m in kw for m in TRANSACTIONAL_MODIFIERS):
            return "transactional"
        if any(m in kw for m in COMMERCIAL_MODIFIERS):
            return "commercial"
        if any(m in kw for m in INFORMATIONAL_MODIFIERS):
            return "informational"
        if re.search(r"\b(how|what|why|when|where|who)\b", kw):
            return "informational"
        return "informational"

    # ---------- Main brief builder ----------

    def build_keyword_brief(self, topic: str, country: str = "us", language: str = "en") -> dict:
        primary = topic.strip()
        seeds = self._expand_seeds(primary)

        ads_ideas: List[dict] = []
        ads_used = False
        ads_error: Optional[str] = None
        if self.ads_client.is_configured():
            ads_ideas = self.ads_client.generate_keyword_ideas(
                seeds, country_code=country, language_code=language, max_ideas=60
            )
            ads_used = bool(ads_ideas)
            ads_error = self.ads_client.last_error

        suggestions = self._collect_suggestions(seeds)

        merged: Dict[str, dict] = {}

        for idea in ads_ideas:
            key = idea["keyword"].lower().strip()
            merged[key] = {
                "keyword": idea["keyword"],
                "avg_monthly_searches": idea["avg_monthly_searches"],
                "competition": idea["competition"],
                "competition_index": idea.get("competition_index", 0),
                "low_cpc": micros_to_dollars(idea.get("low_top_of_page_bid_micros", 0)),
                "high_cpc": micros_to_dollars(idea.get("high_top_of_page_bid_micros", 0)),
                "source": "ads_api",
            }

        for s in suggestions:
            key = s.lower().strip()
            if key not in merged:
                merged[key] = {
                    "keyword": s,
                    "avg_monthly_searches": 0,
                    "competition": "unknown",
                    "competition_index": 0,
                    "low_cpc": 0.0,
                    "high_cpc": 0.0,
                    "source": "google_suggest",
                }

        # Always make sure the primary keyword is in the set
        primary_key = primary.lower().strip()
        if primary_key not in merged:
            merged[primary_key] = {
                "keyword": primary,
                "avg_monthly_searches": 0,
                "competition": "unknown",
                "competition_index": 0,
                "low_cpc": 0.0,
                "high_cpc": 0.0,
                "source": "seed",
            }

        all_keywords = sorted(
            merged.values(),
            key=lambda x: (x["avg_monthly_searches"], 1 if x["source"] == "ads_api" else 0),
            reverse=True,
        )

        by_intent: Dict[str, List[dict]] = {
            "informational": [],
            "commercial": [],
            "transactional": [],
        }
        for kw in all_keywords:
            by_intent[self._classify_intent(kw["keyword"])].append(kw)

        question_keywords = [
            kw for kw in all_keywords
            if "?" in kw["keyword"]
            or kw["keyword"].lower().startswith(QUESTION_STARTERS)
        ][:15]

        related = [kw for kw in all_keywords if kw["keyword"].lower() != primary.lower()][:30]

        clusters = self._build_clusters(all_keywords)

        keyword_strings = [kw["keyword"] for kw in all_keywords]
        return {
            "primary_keyword": primary,
            "source": "ads_api" if ads_used else "google_suggest",
            "ads_error": ads_error,
            "keywords": all_keywords[:60],
            "suggestions": keyword_strings[:60],
            "related_keywords": [kw["keyword"] for kw in related],
            "question_keywords": [kw["keyword"] for kw in question_keywords],
            "by_intent": {
                k: [item["keyword"] for item in v]
                for k, v in by_intent.items()
            },
            "by_intent_metrics": by_intent,
            "clusters": clusters,
        }

    # ---------- Helpers ----------

    def _collect_suggestions(self, seeds: List[str]) -> List[str]:
        out: List[str] = []
        for seed in seeds[:6]:
            out.extend(self.google_suggest(seed, max_suggestions=15))
            time.sleep(0.25)
        deduped: List[str] = []
        seen = set()
        for s in out:
            k = s.lower().strip()
            if k and k not in seen:
                seen.add(k)
                deduped.append(s)
        return deduped[:60]

    def _build_clusters(self, keywords: List[dict]) -> List[dict]:
        """Group keywords by shared head term (first 2 significant words)."""
        groups: Dict[str, List[dict]] = {}
        stop = {"the", "a", "an", "for", "of", "to", "in", "on", "and", "or"}
        for kw in keywords:
            words = [w for w in re.split(r"\W+", kw["keyword"].lower()) if w and w not in stop]
            head = " ".join(words[:2]) if words else kw["keyword"][:20]
            groups.setdefault(head, []).append(kw)

        clusters = []
        for head, items in groups.items():
            if len(items) < 2:
                continue
            total_volume = sum(i["avg_monthly_searches"] for i in items)
            clusters.append({
                "head": head,
                "size": len(items),
                "total_volume": total_volume,
                "keywords": [i["keyword"] for i in items[:10]],
            })
        clusters.sort(key=lambda c: c["total_volume"], reverse=True)
        return clusters[:10]
