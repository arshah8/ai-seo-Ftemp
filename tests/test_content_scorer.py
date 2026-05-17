import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from content_scorer import ContentScorer


SAMPLE = """---
title: "Best SEO Tools for Small Business"
meta_description: "Discover the best SEO tools for small business. Start improving rankings today."
---

# Best SEO Tools for Small Business

**Meta Description:** Discover the best SEO tools for small business. Start improving rankings today.

The best SEO tools for small business help you track rankings and fix technical issues quickly.

## Why SEO Tools Matter

Small businesses need affordable SEO tools to compete online.

## Top Tools

### Tool One
Great for beginners.

## FAQ

### What is the best SEO tool?
It depends on your budget.

## Conclusion

Explore these SEO tools and start optimizing today.
"""


def test_score_returns_total():
    scorer = ContentScorer()
    result = scorer.score(SAMPLE, "SEO tools", ["Google", "Ahrefs"])
    assert "total" in result
    assert 0 <= result["total"] <= 100


def test_title_score_penalizes_long_title():
    scorer = ContentScorer()
    long_title = "A" * 70 + " SEO tools"
    score = scorer._score_title(long_title, "SEO tools")
    assert score < 70
