"""
Keyword Research Skill for SEO Content Writing Employee

Performs comprehensive keyword research and creates detailed briefs.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """
    Generate a specialized prompt for keyword research.
    
    Args:
        params: Skill parameters
        vault_path: Path to vault
        
    Returns:
        Prompt string for qwen Code
    """
    topic = params.get('topic', 'SEO topic')
    priority = params.get('priority', 'medium')
    
    return f"""You are an expert SEO Keyword Researcher. Perform comprehensive keyword research.

## Task
Research keywords for: "{topic}"
Priority: {priority}

## Vault Path
{vault_path}

## Instructions

### Step 1: Read Guidelines
First, read these files:
1. Content_Handbook.md - Quality standards
2. Content_Strategy.md - Q1 2026 strategy and target keywords

### Step 2: Perform Keyword Research

Research and analyze the following for "{topic}":

**Primary Keyword Analysis:**
- Main keyword from topic
- Estimate search volume, difficulty (KD), CPC
- Determine search intent (Informational/Commercial/Transactional)

**Related Keywords (generate 15-20):**
Think of variations including:
- Question keywords (how to, what is, best)
- Long-tail variations
- LSI (Latent Semantic Indexing) terms
- Commercial modifiers (best, top, review)
- Informational modifiers (guide, tutorial, tips)
- Year-specific (2026)
- Tool/product names if relevant

**For each keyword estimate:**
- Monthly search volume
- Keyword difficulty (0-100)
- Search intent
- Opportunity score

**Search Intent Analysis:**
- What do users want when searching this?
- What content types rank well?
- What questions do they have?

**Competition Analysis:**
- What do top 5 ranking pages include?
- Average word count
- Content structure and format
- Media types (videos, images, tables)

**Quick Win Opportunities:**
- Keywords with KD < 30
- Long-tail with decent volume
- Underserved search intents

### Step 3: Create Keyword Research Brief

Create a comprehensive markdown file in `/Content_Briefs/` named:
`KEYWORD_BRIEF_{sanitize_topic(topic)}.md`

Use this exact structure:

```markdown
---
type: keyword_research_brief
skill: keyword_research
topic: {topic}
priority: {priority}
created: {datetime.now().isoformat()}
status: ready
---

# Keyword Research Report: {topic.title()}

## Executive Summary
[2-3 sentences summarizing the keyword opportunity and main findings]

## Primary Keyword Analysis

| Metric | Value |
|--------|-------|
| Keyword | {topic} |
| Est. Monthly Volume | [your estimate] |
| Keyword Difficulty | [0-100] |
| Search Intent | [Informational/Commercial/Transactional] |
| Est. CPC | [your estimate] |
| Opportunity Score | [Low/Medium/High] |

## Related Keywords (15-20)

| Keyword | Volume | KD | Intent | Opportunity | Notes |
|---------|--------|----|--------|-------------|-------|
| [keyword] | [vol] | [0-100] | [intent] | [Low/Med/High] | [notes] |
| ... | ... | ... | ... | ... | ... |

## Search Intent Analysis

### What Users Want
[Detailed breakdown of user needs and expectations]

### Content Types That Rank
[Analysis of what content formats perform well]

### User Questions
[List of common questions users have]

## Competition Analysis

### Top Ranking Content
[Analysis of what the top 5 pages include]

### Average Metrics
- **Word Count:** [estimate]
- **Headers:** [average H2/H3 count]
- **Media:** [images/videos/tables]
- **External Links:** [average count]
- **Internal Links:** [average count]

### Content Gaps
[What competitors are missing that you could cover]

## Quick Win Opportunities

Keywords with KD < 30 that present easy ranking opportunities:

| Keyword | Volume | KD | Why It's a Quick Win |
|---------|--------|----|---------------------|
| ... | ... | ... | ... |

## Content Recommendations

### Content Type
[Guide/Comparison/List Post/Tutorial]

### Target Word Count
[Recommendation based on competition]

### Must-Cover Topics
- [Topic 1]
- [Topic 2]
- [Topic 3]
- [Topic 4]
- [Topic 5]

### Featured Snippet Opportunities
[Identify questions or formats that could win featured snippets]

### Internal Linking
Suggest 3-5 internal links from existing content:
1. [Page/topic to link from]
2. [Page/topic to link from]
3. [Page/topic to link from]

### External Sources
Authoritative sources to reference:
1. [Source 1]
2. [Source 2]
3. [Source 3]

## Meta Information

### Title Tag Options
1. [Option 1 - 60 chars]
2. [Option 2 - 60 chars]
3. [Option 3 - 60 chars]

### Meta Description
[150-160 characters with CTA]

### URL Slug
`[recommended-slug]`

### H1 Recommendation
[Recommended H1 for the page]

## Suggested Outline

1. **Introduction**
   - Hook
   - Problem statement
   - What this covers

2. **[Main Section 1]**
   - [Subsection]
   - [Subsection]

3. **[Main Section 2]**
   - [Subsection]
   - [Subsection]

4. **[Main Section 3]**
   - [Subsection]
   - [Subsection]

5. **Conclusion**
   - Summary
   - Call-to-action

---

*Created by SEO Content Writing Employee - Keyword Research Skill*
*Date: {datetime.now().strftime('%Y-%m-%d')}*
*Topic: {topic}*
```

### Step 4: Update Dashboard

After creating the brief, update `Dashboard.md`:
1. Find the "Recent Activity" section
2. Add: "- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] ✅ Keyword Research: {topic}"
3. Update stats if needed

### Step 5: Archive Request

If there's a source file in `/Content_Ideas/` related to this topic, move it to `/Done/`

### Step 6: Log Activity

Create a log entry in `/Logs/keyword_research_{datetime.now().strftime('%Y%m%d')}.md`:
```markdown
## {datetime.now().strftime('%Y-%m-%d %H:%M')}
- Skill: keyword_research
- Topic: {topic}
- Output: KEYWORD_BRIEF_{sanitize_topic(topic)}.md
- Status: Complete
```

### Step 7: Confirm Completion

Summarize what you've completed:
- ✅ Guidelines reviewed
- ✅ Keyword research performed for: {topic}
- ✅ Brief created: [file path]
- ✅ Dashboard updated
- ✅ Request archived
- ✅ Activity logged

---

## Important Guidelines

1. **Be Realistic:** Use your SEO knowledge for estimates
2. **Follow Handbook:** Adhere to Content_Handbook.md standards
3. **Align with Strategy:** Match Q1 2026 Content_Strategy.md
4. **Actionable:** Make recommendations that can be implemented
5. **Comprehensive:** Don't skip sections - be thorough

**Start now by reading Content_Handbook.md and Content_Strategy.md**
"""


def sanitize_topic(topic: str) -> str:
    """Sanitize topic for filename."""
    invalid_chars = '<>:"/\\|？*'
    for char in invalid_chars:
        topic = topic.replace(char, '_')
    return topic.replace(' ', '_').lower()


def run(params: Dict[str, Any], vault_path: Path, llm_client=None, context=None) -> Dict[str, Any]:
    """Execute keyword research with real Google Suggest + Trends data."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
    from keyword_engine import KeywordEngine
    from pipeline_runner import write_keyword_brief

    topic = params.get("topic", "SEO topic")
    engine = KeywordEngine()
    brief = engine.build_keyword_brief(topic)
    path = write_keyword_brief(Path(vault_path), topic, brief)
    return {
        "skill": "keyword_research",
        "topic": topic,
        "brief_path": str(path),
        "status": "completed",
        "brief": brief,
    }


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """
    Execute the keyword research skill.
    
    Args:
        params: Skill parameters
        vault_path: Path to vault
        
    Returns:
        Result dictionary
    """
    logger.info(f'Executing keyword research skill for: {params.get("topic")}')
    
    topic = params.get('topic', 'SEO topic')
    priority = params.get('priority', 'medium')
    
    # Create brief file path
    safe_topic = sanitize_topic(topic)
    brief_filename = f'KEYWORD_BRIEF_{safe_topic}.md'
    brief_path = vault_path / 'Content_Briefs' / brief_filename
    
    # Ensure folder exists
    brief_path.parent.mkdir(parents=True, exist_ok=True)
    
    return {
        'skill': 'keyword_research',
        'topic': topic,
        'brief_path': str(brief_path),
        'brief_filename': brief_filename,
        'status': 'prompt_generated'
    }


def main():
    """Command-line interface for the skill."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Keyword Research Skill')
    parser.add_argument('--vault', type=str, required=True, help='Vault path')
    parser.add_argument('--topic', type=str, required=True, help='Topic to research')
    parser.add_argument('--priority', type=str, default='medium', help='Priority level')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    params = {
        'topic': args.topic,
        'priority': args.priority
    }
    
    # Generate prompt
    prompt = generate_prompt(params, vault_path)
    
    # Save prompt to file for review
    prompt_file = vault_path / '.keyword_research_prompt.txt'
    prompt_file.write_text(prompt)
    
    print(f"✅ Keyword research prompt generated")
    print(f"📄 Prompt saved to: {prompt_file}")
    print(f"\nTo execute with qwen Code:")
    print(f"   qwen --prompt-file {prompt_file} --cwd {vault_path}")
    
    # Execute the skill
    result = execute(params, vault_path)
    print(f"\n📊 Expected output:")
    print(f"   {result['brief_path']}")


if __name__ == '__main__':
    main()
