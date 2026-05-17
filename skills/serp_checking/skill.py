"""
SERP Checking Skill for SEO Content Writing Employee

Analyzes Google Search results to understand competition and find content gaps.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """
    Generate a specialized prompt for SERP checking and competitor analysis.
    
    Args:
        params: Skill parameters
        vault_path: Path to vault
        
    Returns:
        Prompt string for qwen Code
    """
    topic = params.get('topic', 'SEO topic')
    keyword_brief = params.get('keyword_brief', '')
    priority = params.get('priority', 'medium')
    
    return f"""You are an expert SEO Competitor Analyst. Your goal is to analyze the SERP (Search Engine Results Page) for a specific topic and provide actionable insights for content creation.

## Task
Analyze the SERP for: "{topic}"
Priority: {priority}

## Vault Path
{vault_path}

## Instructions

### Step 1: Review Existing Data
If available, read the keyword research brief:
- {keyword_brief if keyword_brief else 'Find the relevant brief in Content_Briefs/ if it exists'}

### Step 2: SERP Research
Use your search and browsing capabilities to analyze the top 10 results for "{topic}":

**1. Competitor Identification:**
- Identify the top 10 ranking URLs.
- Categorize them (e.g., authoritative blogs, product pages, forum posts, news sites).

**2. Quality & Depth Analysis:**
- For the top 3-5 results, analyze their content:
  - Word count estimate.
  - Heading structure (H1, H2, H3).
  - Use of media (images, videos, infographics).
  - Presence of data, original research, or case studies.
  - Tone and readability.

**3. Intent & Format:**
- What is the dominant search intent (Informational, Commercial, etc.)?
- What formats are ranking best (How-to guides, List posts, Reviews, Comparisons)?
- Are there SERP features present (Featured Snippets, People Also Ask, Video carousels)?

**4. Gap Analysis (Differentiators):**
- What are all competitors missing?
- Is their information outdated?
- Is the user experience poor (e.g., too many ads, slow loading)?
- Are there specific questions in 'People Also Ask' that aren't well-answered?

### Step 3: Create SERP Analysis Report

Create a markdown file in `/Content_Briefs/` named:
`SERP_ANALYSIS_{sanitize_topic(topic)}.md`

Use this structure:

```markdown
---
type: serp_analysis_report
skill: serp_checking
topic: {topic}
priority: {priority}
created: {datetime.now().isoformat()}
status: ready
---

# SERP Analysis Report: {topic.title()}

## Competitive Landscape Overview
[Summary of the top 10 results and how difficult it is to rank]

## Top Competitor Analysis

| Rank | Website | Type | Word Count (Est) | Key Strengths | Weaknesses/Gaps |
|------|---------|------|------------------|---------------|-----------------|
| 1    | [Name]  | [Type]| [Count]          | [Strengths]   | [Gaps]          |
| 2    | [Name]  | [Type]| [Count]          | [Strengths]   | [Gaps]          |
| 3    | [Name]  | [Type]| [Count]          | [Strengths]   | [Gaps]          |

## Winning Content Structure
[The "perfect" heading structure based on what's currently ranking]

## Common Themes & Elements
- [Common section/point 1]
- [Common section/point 2]
- [FAQs covered by most]

## Content Gaps & Our "Edge"
[Detailed breakdown of how we can beat the current results. What can we add that they don't have?]

## Recommended Content Format
[Guide/List/Comparison/etc.]

## SERP Features Opportunities
- Featured Snippet: [Target paragraph/table]
- People Also Ask: [Questions to answer precisely]

---
*Created by SEO Content Writing Employee - SERP Checking Skill*
*Date: {datetime.now().strftime('%Y-%m-%d')}*
```

### Step 4: Update Dashboard & Log
- Update `Dashboard.md` with: "- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] 🔍 SERP Analysis Completed: {topic}"
- Log activity in `/Logs/serp_checking_{datetime.now().strftime('%Y%m%d')}.md`

**Start by performing the search for "{topic}" and analyzing the top results.**
"""


def sanitize_topic(topic: str) -> str:
    """Sanitize topic for filename."""
    invalid_chars = '<>:"/\\|？*'
    for char in invalid_chars:
        topic = topic.replace(char, '_')
    return topic.replace(' ', '_').lower()


def run(params: Dict[str, Any], vault_path: Path, llm_client=None, context=None) -> Dict[str, Any]:
    """Execute SERP analysis with ScrapingFish."""
    import os
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
    from serp_scraper import SerpScraper
    from pipeline_runner import write_serp_analysis

    topic = params.get("topic", "SEO topic")
    country = params.get("target_country", "us")
    lang = params.get("target_language", "en")
    scraper = SerpScraper()
    serp = scraper.scrape_serp(topic, country=country, lang=lang)
    urls = [r["url"] for r in serp.get("results", [])[:3] if r.get("url")]
    competitors = scraper.scrape_competitors(urls, max_pages=3)
    path = write_serp_analysis(Path(vault_path), topic, serp, competitors)
    return {
        "skill": "serp_checking",
        "topic": topic,
        "report_path": str(path),
        "status": "completed",
        "serp": serp,
    }


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """Execute the SERP checking skill."""
    logger.info(f'Executing SERP checking skill for: {params.get("topic")}')
    
    topic = params.get('topic', 'SEO topic')
    safe_topic = sanitize_topic(topic)
    
    report_path = vault_path / 'Content_Briefs' / f'SERP_ANALYSIS_{safe_topic}.md'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    return {
        'skill': 'serp_checking',
        'topic': topic,
        'report_path': str(report_path),
        'status': 'prompt_generated'
    }


def main():
    """Command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='SERP Checking Skill')
    parser.add_argument('--vault', type=str, required=True, help='Vault path')
    parser.add_argument('--topic', type=str, required=True, help='Content topic')
    parser.add_argument('--keyword-brief', type=str, help='Keyword brief path')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    params = {
        'topic': args.topic,
        'keyword_brief': args.keyword_brief
    }
    
    prompt = generate_prompt(params, vault_path)
    prompt_file = vault_path / '.serp_checking_prompt.txt'
    prompt_file.write_text(prompt)
    
    print(f"✅ SERP checking prompt generated")
    print(f"📄 Prompt saved to: {prompt_file}")
    print(f"\nTo execute with qwen Code:")
    print(f"   qwen --prompt-file {prompt_file} --cwd {vault_path}")


if __name__ == '__main__':
    main()
