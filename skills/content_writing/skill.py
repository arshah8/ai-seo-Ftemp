"""
Content Writing Skill for SEO Content Writing Employee

Creates SEO-optimized content from briefs.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """
    Generate a specialized prompt for content writing.
    
    Args:
        params: Skill parameters
        vault_path: Path to vault
        
    Returns:
        Prompt string for qwen Code
    """
    topic = params.get('topic', 'SEO topic')
    brief_file = params.get('brief_file', '')
    serp_report = params.get('serp_report', '')
    word_count = params.get('word_count', 2000)
    tone = params.get('tone', 'professional but conversational')
    
    return f"""You are an expert SEO Content Writer. Create comprehensive, optimized content that outperforms the competition.

## Task
Write content about: "{topic}"
Target Word Count: {word_count} words
Tone: {tone}

## Vault Path
{vault_path}

## Instructions

### Step 1: Read Guidelines, Brief, and SERP Analysis
First, read these files:
1. Content_Handbook.md - Writing standards and guidelines
2. Content_Strategy.md - Q1 2026 strategy
3. {brief_file if brief_file else 'Find the relevant brief in Content_Briefs/'}
4. {serp_report if serp_report else 'Find the SERP analysis report in Content_Briefs/'}

### Step 2: Write SEO-Optimized Content

Create a comprehensive article that leverages insights from both the keyword research and SERP analysis:

**Competitive Differentiators:**
- Use the "Content Gaps" identified in the SERP Analysis Report to make this content unique.
- Follow the "Winning Content Structure" recommended in the SERP analysis.
- Ensure you cover all "Common Themes" but add extra value where competitors were weak.

Create a comprehensive article following the brief with these requirements:

**Structure Requirements:**
- Compelling title with target keyword
- Hook introduction (first 100 words must engage)
- Table of contents (for articles >1,500 words)
- Clear H2/H3 hierarchy
- Conclusion with call-to-action
- FAQ section (if applicable)

**SEO Requirements:**
- Target keyword in H1
- Target keyword in first 100 words
- Target keyword in at least one H2
- Related keywords naturally integrated
- Meta description (150-160 characters)
- URL slug recommendation
- Image alt text suggestions

**Content Quality:**
- Original insights and analysis
- Data-backed claims (cite sources)
- Actionable takeaways
- Clear examples
- Scannable formatting (bullets, numbers, tables)

**Linking:**
- 5+ internal link opportunities
- 3+ external authoritative sources
- Anchor text optimization

### Step 3: Create Content Draft

Create a markdown file in `/Drafts/` named:
`DRAFT_{sanitize_topic(topic)}.md`

Use this structure:

```markdown
---
type: content_draft
skill: content_writing
topic: {topic}
created: {datetime.now().isoformat()}
status: pending_review
word_count: [actual count]
---

# [Compelling Title with Keyword]

## Meta Information
- **Target Keyword:** [primary keyword]
- **Meta Description:** [150-160 characters]
- **URL Slug:** `/[recommended-slug]`
- **Word Count:** [actual]
- **Reading Time:** [estimate] minutes

---

## Table of Contents
1. [Section 1](#section-1)
2. [Section 2](#section-2)
3. [Section 3](#section-3)
...

---

## Introduction

[Hook that grabs attention in first sentence]

[Problem statement - what pain point does this address?]

[Promise - what will reader learn/gain?]

[Brief overview of what's covered]

---

## [Main Section 1]

[Content with 300-500 words]

### [Subsection if needed]
[Supporting content]

**Key Takeaway:** [Important point highlighted]

---

## [Main Section 2]

[Content with examples, data, or case studies]

> **Pro Tip:** [Helpful tip in blockquote]

---

## [Main Section 3]

[Continue with main content...]

---

## [Additional Sections as Needed]

---

## Conclusion

[Summary of main points]

[Reinforce the main takeaway]

[Call-to-action - what should reader do next?]

---

## FAQ

### [Common Question 1]?
[Clear, concise answer]

### [Common Question 2]?
[Clear, concise answer]

### [Common Question 3]?
[Clear, concise answer]

---

## References and Sources

1. [Authoritative Source 1](URL)
2. [Authoritative Source 2](URL)
3. [Authoritative Source 3](URL)

---

## Internal Linking Opportunities

Suggested internal links to add when publishing:
1. [Anchor text] → [Related article/page]
2. [Anchor text] → [Related article/page]
3. [Anchor text] → [Related article/page]
4. [Anchor text] → [Related article/page]
5. [Anchor text] → [Related article/page]

---

## Image Recommendations

| Section | Image Type | Alt Text | Description |
|---------|-----------|----------|-------------|
| Intro | Featured image | [keyword-rich alt] | [description] |
| Section 2 | Screenshot/Diagram | [alt text] | [what to show] |
| Section 3 | Infographic | [alt text] | [data visualization] |

---

*Created by SEO Content Writing Employee - Content Writing Skill*
*Date: {datetime.now().strftime('%Y-%m-%d')}*
*Topic: {topic}*
*Status: Pending Review*
```

### Step 4: Self-Review

Before saving, review your content:

**SEO Checklist:**
- [ ] Target keyword in title
- [ ] Target keyword in first 100 words
- [ ] Target keyword in H2
- [ ] Meta description optimized
- [ ] Internal links suggested (5+)
- [ ] External links included (3+)
- [ ] Image alt text suggested

**Quality Checklist:**
- [ ] Introduction hooks reader
- [ ] Clear H2/H3 structure
- [ ] Actionable takeaways
- [ ] Data and examples included
- [ ] Conclusion with CTA
- [ ] FAQ section (if applicable)
- [ ] Meets word count target

**Content Handbook Compliance:**
- [ ] Follows tone guidelines
- [ ] Meets quality standards
- [ ] Aligned with Content_Strategy.md

### Step 5: Save and Move to Approval

1. Save draft in `/Drafts/`
2. Create approval request in `/Pending_Approval/`:

```markdown
---
type: approval_request
action: review_content
title: [Article Title]
draft_file: DRAFT_{sanitize_topic(topic)}.md
word_count: [count]
created: {datetime.now().isoformat()}
status: pending
---

# Content Ready for Review

## Details
- **Title:** [Article title]
- **Topic:** {topic}
- **Word Count:** [actual]
- **SEO Score:** [self-assessed 0-100]
- **Status:** Ready for review

## To Approve
Move this file to `/Approved/` folder

## To Request Changes
Move to `/Rejected/` with specific comments

## Quick Review Checklist
- [ ] Content is accurate and helpful
- [ ] Tone matches brand voice
- [ ] SEO optimization is adequate
- [ ] Ready to publish

---
*Ready for your review*
```

### Step 6: Update Dashboard

Update `Dashboard.md`:
- Add: "- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] ✍️ Content Draft Created: {topic}"
- Update "Drafts in Progress" count

### Step 7: Log Activity

Create log entry in `/Logs/content_writing_{datetime.now().strftime('%Y%m%d')}.md`

---

## Writing Best Practices

1. **Hook First:** First sentence must grab attention
2. **Show Don't Tell:** Use examples and data
3. **Be Specific:** Avoid vague statements
4. **Stay on Topic:** Each paragraph should support main point
5. **Use Active Voice:** "We created" not "It was created"
6. **Vary Sentence Length:** Mix short and long sentences
7. **Break Up Text:** Use bullets, numbers, whitespace
8. **End Strong:** Memorable conclusion with clear CTA

**Start by reading the brief and Content_Handbook.md**
"""


def sanitize_topic(topic: str) -> str:
    """Sanitize topic for filename."""
    invalid_chars = '<>:"/\\|？*'
    for char in invalid_chars:
        topic = topic.replace(char, '_')
    return topic.replace(' ', '_').lower()


def run(params: Dict[str, Any], vault_path: Path, llm_client=None, context=None) -> Dict[str, Any]:
    """Execute divided content writing pipeline via OpenRouter."""
    import asyncio
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
    from llm_client import LLMClient
    from skills.content_writing.pipeline import ArticleContext, ContentWritingPipeline
    from pipeline_runner import save_draft, save_pending_approval
    from content_scorer import ContentScorer

    llm = llm_client or LLMClient()
    ctx_data = context or {}
    ctx = ArticleContext(
        topic=params.get("topic", "SEO topic"),
        content_type=params.get("content_type", "informational"),
        tone=params.get("tone", "professional"),
        word_count=params.get("word_count", 2000),
        keyword_brief=ctx_data.get("keyword_brief", {}),
        serp_data=ctx_data.get("serp_data", {}),
        required_entities=ctx_data.get("required_entities", []),
        tfidf_gaps=ctx_data.get("tfidf_gaps", []),
        external_links=params.get("external_links", []),
        batch_context=ctx_data.get("batch_context", ""),
        user_instructions=params.get("instructions", ""),
    )
    pipeline = ContentWritingPipeline(llm)
    draft = asyncio.run(pipeline.run(ctx))
    scorer = ContentScorer()
    score = scorer.score(draft, ctx.topic, ctx.required_entities, target_word_count=ctx.word_count)
    draft_path = save_draft(Path(vault_path), ctx.topic, draft, score)
    approval_path = save_pending_approval(
        Path(vault_path), ctx.topic, draft_path, score,
        {"email": params.get("email", "")},
    )
    return {
        "skill": "content_writing",
        "draft_path": str(draft_path),
        "approval_path": str(approval_path),
        "score": score,
        "status": "completed",
    }


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """Execute the content writing skill."""
    logger.info(f'Executing content writing skill for: {params.get("topic")}')
    
    topic = params.get('topic', 'SEO topic')
    safe_topic = sanitize_topic(topic)
    
    draft_path = vault_path / 'Drafts' / f'DRAFT_{safe_topic}.md'
    approval_path = vault_path / 'Pending_Approval' / f'REVIEW_{safe_topic}.md'
    
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    approval_path.parent.mkdir(parents=True, exist_ok=True)
    
    return {
        'skill': 'content_writing',
        'topic': topic,
        'draft_path': str(draft_path),
        'approval_path': str(approval_path),
        'status': 'prompt_generated'
    }


def main():
    """Command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Content Writing Skill')
    parser.add_argument('--vault', type=str, required=True, help='Vault path')
    parser.add_argument('--topic', type=str, required=True, help='Content topic')
    parser.add_argument('--brief', type=str, help='Brief file path')
    parser.add_argument('--word-count', type=int, default=2000, help='Target word count')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    params = {
        'topic': args.topic,
        'brief_file': args.brief,
        'word_count': args.word_count
    }
    
    prompt = generate_prompt(params, vault_path)
    prompt_file = vault_path / '.content_writing_prompt.txt'
    prompt_file.write_text(prompt)
    
    print(f"✅ Content writing prompt generated")
    print(f"📄 Prompt saved to: {prompt_file}")
    print(f"\nTo execute with qwen Code:")
    print(f"   qwen --prompt-file {prompt_file} --cwd {vault_path}")
    
    result = execute(params, vault_path)
    print(f"\n📝 Expected output:")
    print(f"   Draft: {result['draft_path']}")
    print(f"   Approval: {result['approval_path']}")


if __name__ == '__main__':
    main()
