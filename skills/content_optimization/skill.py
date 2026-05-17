"""
Content Optimization Skill for SEO Content Writing Employee

Analyzes and optimizes existing content for better SEO.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """Generate prompt for content optimization."""
    
    content = params.get('content', '')
    target_keyword = params.get('target_keyword', 'SEO keyword')
    
    return f"""You are an expert SEO Content Optimizer. Analyze and optimize content.

## Task
Optimize content for: "{target_keyword}"

## Vault Path
{vault_path}

## Instructions

### Step 1: Read Content and Guidelines
1. Read Content_Handbook.md for SEO standards
2. Read the content to optimize: {content if content else 'Find in /Drafts/ or provided text'}

### Step 2: Perform SEO Audit

Analyze the content for these factors:

**On-Page SEO:**
- Title tag optimization
- Meta description
- H1 heading
- H2/H3 structure
- Keyword placement (first 100 words, headers, throughout)
- Keyword density (aim for 1-2%)
- Image alt text
- Internal links
- External links
- URL structure
- Readability score

**Technical Factors:**
- Word count (is it sufficient?)
- Paragraph length
- Sentence structure
- Formatting (bullets, numbers, tables)
- Featured snippet optimization

### Step 3: Create Optimization Report

Create report in `/Content_Briefs/`:
`OPTIMIZATION_REPORT_{sanitize_topic(target_keyword)}.md`

```markdown
---
type: optimization_report
skill: content_optimization
target_keyword: {target_keyword}
created: {datetime.now().isoformat()}
status: ready
---

# Content Optimization Report

## Overview
- **Target Keyword:** {target_keyword}
- **Content Analyzed:** [content title/URL]
- **Audit Date:** {datetime.now().strftime('%Y-%m-%d')}

## SEO Score

| Category | Score | Status |
|----------|-------|--------|
| Overall | [0-100] | [Good/Needs Work/Poor] |
| Title Tag | [0-100] | [status] |
| Meta Description | [0-100] | [status] |
| Headers | [0-100] | [status] |
| Keyword Usage | [0-100] | [status] |
| Internal Links | [0-100] | [status] |
| Content Quality | [0-100] | [status] |

## Critical Issues (Fix Immediately)

### 1. [Issue Name]
**Problem:** [Description]
**Impact:** [SEO impact]
**Fix:** [Specific action with example]

**Before:**
```
[Current version]
```

**After:**
```
[Optimized version]
```

[Repeat for each critical issue]

## Warnings (Should Fix)

### 1. [Issue Name]
**Problem:** [Description]
**Recommendation:** [Action]

[Repeat for each warning]

## Recommendations (Nice to Have)

- [Recommendation 1]
- [Recommendation 2]
- [Recommendation 3]

## Keyword Optimization

### Current Usage
- **Density:** [X%]
- **In Title:** [Yes/No]
- **In H1:** [Yes/No]
- **In First 100 Words:** [Yes/No]
- **In Headers:** [Yes/No]
- **Total Mentions:** [count]

### Recommended Changes
- [Specific keyword placement suggestions]

## Meta Tags

### Title Tag
**Current:** [current title]
**Length:** [X characters]
**Issue:** [too short/long/missing keyword]
**Recommended:** [optimized title - 60 chars]

### Meta Description
**Current:** [current or "Missing"]
**Length:** [X characters]
**Issue:** [too short/long/missing keyword]
**Recommended:** [optimized description - 155 chars]

## Header Structure

### Current Structure
```
H1: [current H1]
H2: [list H2s]
H3: [list H3s]
```

### Recommended Structure
```
H1: [optimized H1 with keyword]
H2: [suggested H2s]
H3: [suggested H3s]
```

## Content Enhancements

### Add These Sections
- [Missing topic 1]
- [Missing topic 2]
- [Missing topic 3]

### Expand These Sections
- [Section that needs more detail]
- [Section that needs examples]

### Improve Readability
- [Paragraphs to break up]
- [Sentences to simplify]
- [Jargon to explain]

## Linking Opportunities

### Internal Links to Add
1. [Anchor text] → [related page]
2. [Anchor text] → [related page]
3. [Anchor text] → [related page]

### External Authority Links
1. [Source] - [what to link]
2. [Source] - [what to link]

## Featured Snippet Optimization

### Opportunity Type
[Paragraph/List/Table]

### Recommended Content
```
[Optimized content formatted for snippet]
```

## Priority Action List

### High Priority (Do First)
1. [ ] [Action 1]
2. [ ] [Action 2]
3. [ ] [Action 3]

### Medium Priority
1. [ ] [Action 1]
2. [ ] [Action 2]

### Low Priority
1. [ ] [Action 1]
2. [ ] [Action 2]

---

*Created by SEO Content Writing Employee - Content Optimization Skill*
*Date: {datetime.now().strftime('%Y-%m-%d')}*
```

### Step 4: Update Dashboard
Add: "- [{timestamp}] 🔍 Optimization Report: {target_keyword}"

### Step 5: Log Activity
Create entry in `/Logs/optimization_{date}.md`

---

**Start by reading Content_Handbook.md for SEO standards**
"""


def sanitize_topic(topic: str) -> str:
    """Sanitize topic for filename."""
    invalid_chars = '<>:"/\\|？*'
    for char in invalid_chars:
        topic = topic.replace(char, '_')
    return topic.replace(' ', '_').lower()


def run(params: Dict[str, Any], vault_path: Path, llm_client=None, context=None) -> Dict[str, Any]:
    """Analyze draft with NLP engine and content scorer."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
    from nlp_engine import NLPEngine
    from content_scorer import ContentScorer

    target_keyword = params.get("target_keyword", params.get("topic", "SEO"))
    content_path = params.get("content", "")
    vault = Path(vault_path)

    if content_path and (vault / content_path).exists():
        content = (vault / content_path).read_text()
    elif params.get("draft_file") and (vault / params["draft_file"]).exists():
        content = (vault / params["draft_file"]).read_text()
    else:
        drafts = sorted((vault / "Drafts").glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        content = drafts[0].read_text() if drafts else ""

    nlp = NLPEngine()
    entities = nlp.extract_topical_entities([content])
    nlp.unload()
    scorer = ContentScorer()
    score = scorer.score(content, target_keyword, entities)

    safe_keyword = sanitize_topic(target_keyword)
    report_path = vault / "Content_Briefs" / f"OPTIMIZATION_REPORT_{safe_keyword}.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(f"""---
type: optimization_report
keyword: {target_keyword}
score: {score.get('total', 0)}
created: {datetime.now().isoformat()}
---

# Optimization Report: {target_keyword}

**Total Score:** {score.get('total', 0)}/100

## Breakdown
{chr(10).join(f'- {k}: {v}' for k, v in score.items() if k.endswith('_score') or k == 'word_count_actual')}

## Issues
{chr(10).join(f'- {i}' for i in score.get('issues', []))}

## Topical Entities Found
{', '.join(entities[:20])}
""")
    return {
        "skill": "content_optimization",
        "report_path": str(report_path),
        "score": score,
        "status": "completed",
    }


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """Execute the content optimization skill."""
    logger.info(f'Executing content optimization for: {params.get("target_keyword")}')
    
    target_keyword = params.get('target_keyword', 'SEO')
    safe_keyword = sanitize_topic(target_keyword)
    
    report_path = vault_path / 'Content_Briefs' / f'OPTIMIZATION_REPORT_{safe_keyword}.md'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    return {
        'skill': 'content_optimization',
        'target_keyword': target_keyword,
        'report_path': str(report_path),
        'status': 'prompt_generated'
    }


def main():
    """Command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Content Optimization Skill')
    parser.add_argument('--vault', type=str, required=True, help='Vault path')
    parser.add_argument('--target-keyword', type=str, required=True, help='Target keyword')
    parser.add_argument('--content', type=str, help='Content file or text')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    params = {
        'target_keyword': args.target_keyword,
        'content': args.content
    }
    
    prompt = generate_prompt(params, vault_path)
    prompt_file = vault_path / '.content_optimization_prompt.txt'
    prompt_file.write_text(prompt)
    
    print(f"✅ Content optimization prompt generated")
    print(f"📄 Saved to: {prompt_file}")
    
    result = execute(params, vault_path)
    print(f"\n📊 Report will be: {result['report_path']}")


if __name__ == '__main__':
    main()
