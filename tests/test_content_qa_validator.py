import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from content_qa_validator import ContentQAValidator

SAMPLE = """---
title: "Best SEO Tools for Small Business"
meta_description: "Discover the best SEO tools for small business. Start improving rankings today."
---

# Best SEO Tools for Small Business

**Meta Description:** Discover the best SEO tools for small business. Start improving rankings today.

The best SEO tools for small business help you track rankings and fix technical issues quickly.

## Why SEO Tools Matter

Small businesses need affordable SEO tools to compete online. For example, a simple workflow works well.

## Top Tools Compared

| Tool | Price |
|------|-------|
| Ahrefs | $99 |

### Tool One
Google Search Console is essential.

## FAQ

### What is the best SEO tool?
It depends on your budget and goals.

### How much do SEO tools cost?
Plans range from free to enterprise levels.

## Conclusion

Explore these SEO tools and start optimizing your site today.
"""


def test_qa_validates_sample():
    v = ContentQAValidator(pass_threshold=50)
    report = v.validate(
        SAMPLE,
        topic="best SEO tools for small business",
        keyword_brief={
            "primary_keyword": "SEO tools",
            "related_keywords": ["keyword research", "rank tracking"],
            "suggestions": ["best seo tools", "seo software"],
        },
        serp_data={"results": [{"title": "Best SEO Tools 2026 vs Alternatives"}], "paa": []},
        competitor_texts=["generic seo tools article with rankings"],
        required_entities=["Google", "Ahrefs"],
        external_links=[],
        content_type="informational",
    )
    assert "total_score" in report
    assert "category_scores" in report
    assert "formatting" in report["category_scores"]


def test_qa_fails_wrong_external_link():
    v = ContentQAValidator()
    content = SAMPLE + "\n\nRead more at [spam](https://evil.com/spam)"
    report = v.validate(
        content,
        topic="SEO tools",
        keyword_brief={},
        serp_data={"results": []},
        competitor_texts=[],
        required_entities=[],
        external_links=[{"url": "https://ahrefs.com", "anchor": "Ahrefs platform"}],
    )
    assert any("evil.com" in c for c in report.get("critical_issues", []))
