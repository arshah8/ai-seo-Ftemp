"""
ScrapingFish SERP and competitor page scraper.
"""

import json
import logging
import os
import time
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import quote_plus

import requests

logger = logging.getLogger(__name__)

SCRAPINGFISH_API = "https://api.scrapingfish.com/api/v1/"

# Google SERP markup mutates often, so each selector accepts the union of
# class names we've seen in the wild. ScrapingFish runs CSS selectors with
# comma fallbacks left-to-right.
SERP_EXTRACT_RULES = {
    "results": {
        "selector": "div.g, div.tF2Cxc, div.MjjYud",
        "type": "all",
        "extract_rules": {
            "title": {"selector": "h3, h3.LC20lb", "type": "first"},
            "url": {"selector": "a", "type": "first", "output": "@href"},
            "snippet": {
                "selector": "div.VwiC3b, span.aCOpRe, div.IsZvec, div[data-sncf='1']",
                "type": "first",
            },
        },
    },
    "paa": {
        "selector": "div.related-question-pair, div[jsname='Cpkphb'], div.iDjcJe",
        "type": "all",
        "extract_rules": {
            "question": {"selector": "span, div.iDjcJe", "type": "first"},
        },
    },
    "related_searches": {
        "selector": "div.brs_col a, p.nVcaUb a, div.k8XOCe a",
        "type": "all",
    },
    "featured_snippet": {
        "selector": "div.IZ6rdc, div.xpdopen, div.kp-blk, div.c2xzTb",
        "type": "first",
    },
    "knowledge_panel": {
        "selector": "div.kp-wholepage, div.knowledge-panel",
        "type": "first",
    },
}

COMPETITOR_EXTRACT_RULES = {
    "title": {"selector": "title", "type": "first"},
    "h1": {"selector": "h1", "type": "first"},
    "headings": {"selector": "h2, h3", "type": "all"},
    "paragraphs": {"selector": "p", "type": "all"},
    "body_text": {"selector": "body", "type": "first"},
}


class SerpScraper:
    """Scrape Google SERP and competitor pages via ScrapingFish."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        on_scrape_call: Optional[Callable[[], None]] = None,
    ):
        self.api_key = api_key or os.getenv("SCRAPINGFISH_API_KEY", "")
        self.on_scrape_call = on_scrape_call

    def _record_call(self) -> None:
        if self.on_scrape_call:
            self.on_scrape_call()

    def _scrape(
        self,
        url: str,
        extract_rules: dict,
        render_js: bool = False,
        country: str = "us",
        language: str = "en",
    ) -> dict:
        if not self.api_key:
            raise ValueError("SCRAPINGFISH_API_KEY is not set")

        params = {
            "api_key": self.api_key,
            "url": url,
            "extract_rules": json.dumps(extract_rules),
        }
        if render_js:
            params["render_js"] = "true"

        empty_result: Dict[str, Any] = {
            "results": [],
            "paa": [],
            "featured_snippet": "",
            "related_searches": [],
            "knowledge_panel": "",
        }

        last_err: Optional[str] = None
        last_status: int = 0
        for attempt in range(3):
            self._record_call()
            try:
                response = requests.get(SCRAPINGFISH_API, params=params, timeout=90)
            except requests.RequestException as e:
                last_err = str(e)
                logger.warning("ScrapingFish request failed (attempt %s): %s", attempt + 1, e)
                time.sleep(min(8, 2 ** attempt))
                continue

            status_code = getattr(response, "status_code", 200)
            if not isinstance(status_code, int):
                status_code = 200
            last_status = status_code

            if status_code == 200:
                try:
                    return response.json()
                except json.JSONDecodeError:
                    return {**empty_result, "raw_html": response.text[:5000], "parse_error": True}

            details = response.text[:500] if hasattr(response, "text") else ""
            last_err = f"http_{status_code}: {details}"
            logger.warning(
                "ScrapingFish error %s (attempt %s): %s", status_code, attempt + 1, details
            )

            if status_code in (402, 429):
                # No point retrying credit/quota errors
                return {
                    **empty_result,
                    "error": "credits_or_rate_limit",
                    "status_code": status_code,
                    "details": details,
                }
            if status_code in (500, 502, 503, 504):
                time.sleep(min(10, 2 ** attempt + 1))
                continue
            # 4xx other than rate limit — no retry
            return {
                **empty_result,
                "error": "api_error",
                "status_code": status_code,
                "details": details,
            }

        return {
            **empty_result,
            "error": "request_failed",
            "status_code": last_status,
            "details": last_err or "exhausted_retries",
        }

    def scrape_serp(
        self,
        keyword: str,
        country: str = "us",
        lang: str = "en",
        num_results: int = 10,
        render_js: bool = True,
    ) -> dict:
        """Scrape Google SERP with extraction rules."""
        google_url = (
            f"https://www.google.com/search?"
            f"q={quote_plus(keyword)}&gl={country}&hl={lang}&num={num_results}"
        )

        data = self._scrape(
            google_url,
            SERP_EXTRACT_RULES,
            render_js=render_js,
            country=country,
            language=lang,
        )

        results = data.get("results", []) if isinstance(data, dict) else []
        cleaned = []
        for item in results[:num_results]:
            if not isinstance(item, dict):
                continue
            url = item.get("url", "")
            if not url or url.startswith("/search") or "google.com" in url and "/url?" not in url:
                continue
            if url.startswith("/url?"):
                from urllib.parse import parse_qs, urlparse

                parsed = urlparse(url)
                qs = parse_qs(parsed.query)
                url = qs.get("q", [url])[0]
            cleaned.append(
                {
                    "title": (item.get("title") or "").strip(),
                    "url": url.strip(),
                    "snippet": (item.get("snippet") or "").strip(),
                }
            )

        paa_raw = data.get("paa", []) if isinstance(data, dict) else []
        paa_questions: List[str] = []
        for p in paa_raw[:10]:
            if isinstance(p, dict):
                q = (p.get("question") or "").strip()
            else:
                q = str(p).strip()
            if q and q not in paa_questions:
                paa_questions.append(q)

        related_raw = data.get("related_searches", []) if isinstance(data, dict) else []
        related = [
            (r if isinstance(r, str) else r.get("text", "")).strip()
            for r in related_raw[:12]
            if r
        ]
        related = [r for r in related if r]

        out = {
            "keyword": keyword,
            "country": country,
            "language": lang,
            "results": cleaned,
            "paa": paa_questions,
            "featured_snippet": data.get("featured_snippet", "") if isinstance(data, dict) else "",
            "related_searches": related,
            "knowledge_panel": data.get("knowledge_panel", "") if isinstance(data, dict) else "",
        }
        if isinstance(data, dict) and data.get("error"):
            out["error"] = data["error"]
            out["status_code"] = data.get("status_code")
            out["details"] = data.get("details")
        return out

    def scrape_competitor_page(self, url: str) -> dict:
        """Scrape a competitor page for content analysis."""
        if not url or not url.startswith("http"):
            return {"url": url, "error": "invalid_url"}

        try:
            data = self._scrape(url, COMPETITOR_EXTRACT_RULES, render_js=False)
        except Exception as e:
            logger.warning("Failed to scrape competitor %s: %s", url, e)
            return {"url": url, "error": str(e)}

        paragraphs = data.get("paragraphs", []) if isinstance(data, dict) else []
        if isinstance(paragraphs, list):
            paragraphs = [p.strip() for p in paragraphs if isinstance(p, str) and len(p.strip()) > 40]
        else:
            paragraphs = []

        body_text = data.get("body_text", "") if isinstance(data, dict) else ""
        word_count = len(body_text.split()) if body_text else sum(len(p.split()) for p in paragraphs)

        headings = data.get("headings", []) if isinstance(data, dict) else []
        if isinstance(headings, list):
            headings = [h.strip() for h in headings if isinstance(h, str) and h.strip()]
        else:
            headings = []

        h1 = data.get("h1", "")
        if isinstance(h1, list):
            h1 = h1[0] if h1 else ""
        title = data.get("title", "")
        if isinstance(title, list):
            title = title[0] if title else ""

        return {
            "url": url,
            "title": str(title).strip(),
            "h1": str(h1).strip(),
            "headings": headings[:30],
            "paragraphs": paragraphs[:50],
            "word_count": word_count,
        }

    def scrape_competitors(self, urls: List[str], max_pages: int = 5) -> List[dict]:
        """Scrape multiple competitor pages."""
        pages = []
        for url in urls[:max_pages]:
            pages.append(self.scrape_competitor_page(url))
        return pages
