# 🎯 Agent Skills for SEO Content Writing Employee

## Overview

**Agent Skills** are reusable, modular capabilities that make your SEO Content Writing Employee intelligent and versatile. Each skill is a specialized workflow that qwen Code can execute to perform specific SEO tasks.

## 📚 Available Skills

### 1. Keyword Research Skill
**Purpose:** Comprehensive keyword analysis and opportunity identification

**Use when:** You need to research keywords for a new content piece

**Input:**
- Topic/primary keyword
- Priority level
- Target audience (optional)

**Output:**
- Primary keyword metrics
- 15+ related keywords with volume/difficulty
- Search intent analysis
- Competition analysis
- Quick win opportunities (KD < 30)
- Content recommendations

**Command:**
```bash
python skills/keyword_research/skill.py \
  --vault /path/to/vault \
  --topic "AI SEO tools 2026" \
  --priority high
```

---

### 2. Content Writing Skill
**Purpose:** Create SEO-optimized content from briefs

**Use when:** You have a content brief and need a full article draft

**Input:**
- Content brief file
- Topic
- Target word count
- Tone preference

**Output:**
- Full article draft (1500-3000 words)
- Optimized H1/H2/H3 structure
- Meta tags (title, description)
- Internal/external linking suggestions
- Image recommendations
- FAQ section

**Command:**
```bash
python skills/content_writing/skill.py \
  --vault /path/to/vault \
  --topic "Local SEO Tips" \
  --brief "Content_Briefs/KEYWORD_BRIEF_local_seo.md" \
  --word-count 2500
```

---

### 3. Content Optimization Skill
**Purpose:** Improve existing content for better SEO

**Use when:** You have content that needs SEO improvements

**Input:**
- Content text or file path
- Target keyword
- Current performance data (optional)

**Output:**
- SEO audit score
- Critical issues list
- Specific recommendations
- Before/after examples
- Priority action items

**Command:**
```bash
python skills/content_optimization/skill.py \
  --vault /path/to/vault \
  --target-keyword "SEO checklist" \
  --content "Drafts/my_article.md"
```

---

### 4. SEO Audit Skill
**Purpose:** Comprehensive technical SEO audit

**Use when:** You need to audit a page or content for SEO issues

**Input:**
- URL or content
- Audit type (onpage/technical/content)
- Target keywords

**Output:**
- Overall SEO score (0-100)
- Technical issues
- On-page SEO analysis
- Content quality assessment
- Priority fix list

**Command:**
```bash
python skills/seo_audit/skill.py \
  --vault /path/to/vault \
  --url "https://example.com/page" \
  --audit-type onpage
```

---

## 🔄 How Skills Work

### Architecture

```
┌─────────────────┐
│   Orchestrator  │
│                 │
│  Detects Type   │
│  Routes to Skill│
└────────┬────────┘
         │
    ┌────▼────┐
    │  Skill  │
    │ Executor│
    └────┬────┘
         │
    ┌────▼─────────────────┐
    │  Specific Skill      │
    │  - Keyword Research  │
    │  - Content Writing   │
    │  - Optimization      │
    │  - SEO Audit         │
    └──────────────────────┘
```

### Execution Flow

1. **Trigger**: Email arrives or file dropped in `/Inbox`
2. **Detect**: Orchestrator detects content type
3. **Route**: Routes to appropriate skill
4. **Execute**: Skill runs with specialized prompt
5. **Output**: Creates structured output in vault
6. **Log**: Activity logged for audit trail

---

## 💡 Using Skills

### Method 1: Command Line

```bash
# List available skills
python skills/skill_loader.py --vault /path/to/vault --list

# Execute a skill
python skills/keyword_research/skill.py \
  --vault /path/to/vault \
  --topic "best CRM software"
```

### Method 2: Python API

```python
from skills.skill_loader import SkillExecutor

# Initialize
executor = SkillExecutor(vault_path='/path/to/vault')

# List skills
skills = executor.list_skills()
print(f'Available: {skills}')

# Execute skill
result = executor.execute('keyword_research', {
    'topic': 'AI SEO tools 2026',
    'priority': 'high'
})

print(f'Result: {result}')
```

### Method 3: With qwen Code

```bash
# Execute skill via qwen Code
python skills/skill_loader.py \
  --vault /path/to/vault \
  --skill keyword_research \
  --params topic="AI SEO tools" priority=high
```

### Method 4: Automated (Orchestrator)

The orchestrator automatically uses skills when processing content ideas:

```bash
python src/orchestrator.py
```

---

## 🛠️ Creating New Skills

### Step 1: Create Folder Structure

```bash
mkdir -p skills/your_skill_name/templates
```

### Step 2: Add SKILL.md

```markdown
# Your Skill Name

## Purpose
[What does this skill do?]

## Input
- parameter1: Description
- parameter2: Description

## Output
[What does it create?]

## Workflow
1. Step 1
2. Step 2
3. Step 3
```

### Step 3: Implement skill.py

```python
"""Your Skill Description"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """Generate specialized prompt for qwen Code."""
    return f"""
    Your specialized prompt here...
    """


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """Execute the skill."""
    # Implementation
    return {
        'skill': 'your_skill',
        'status': 'success'
    }


def main():
    """Command-line interface."""
    pass


if __name__ == '__main__':
    main()
```

### Step 4: Test Your Skill

```bash
python skills/your_skill_name/skill.py \
  --vault /path/to/vault \
  --param1 value1
```

---

## 📊 Skill Output Examples

### Keyword Research Output

Location: `/Content_Briefs/KEYWORD_BRIEF_topic.md`

```markdown
---
type: keyword_research_brief
topic: AI SEO tools 2026
---

# Keyword Research Report: AI SEO Tools 2026

## Primary Keyword Analysis
| Metric | Value |
|--------|-------|
| Volume | 2,400 |
| KD | 42 |
| Intent | Commercial |

## Related Keywords (15+)
| Keyword | Volume | KD | Intent |
|---------|--------|----|--------|
| ... | ... | ... | ... |
```

### Content Writing Output

Location: `/Drafts/DRAFT_topic.md`

```markdown
---
type: content_draft
topic: AI SEO Tools
word_count: 2500
---

# Best AI SEO Tools for 2026

## Introduction
[Engaging hook...]

## Main Content
[Optimized sections...]

## Conclusion
[Call-to-action...]
```

---

## 🎯 Best Practices

### 1. Use Right Skill for Task
- **New topic?** → Keyword Research
- **Have brief?** → Content Writing
- **Existing content?** → Content Optimization
- **Need audit?** → SEO Audit

### 2. Provide Clear Parameters
```bash
# ❌ Vague
--topic "SEO"

# ✅ Specific
--topic "best AI SEO tools for small businesses 2026"
```

### 3. Review Skill Output
- Check accuracy of keyword metrics
- Verify content aligns with strategy
- Ensure recommendations are actionable

### 4. Iterate and Improve
- Update skills based on results
- Add new templates as needed
- Refine prompts for better output

---

## 🔧 Troubleshooting

### Skill Not Found
```bash
# Check skill exists
ls skills/

# Verify skill.py present
ls skills/keyword_research/skill.py
```

### Skill Execution Failed
```bash
# Check logs
tail orchestrator.log

# Test skill directly
python skills/keyword_research/skill.py \
  --vault /path/to/vault \
  --topic "test"
```

### qwen Code Timeout
- Increase timeout in skill_loader.py
- Break large tasks into smaller chunks
- Use specific, focused topics

---

## 📈 Performance Metrics

Track these metrics for each skill:

| Metric | Target |
|--------|--------|
| Keyword Research Time | < 5 minutes |
| Content Draft Time | < 15 minutes |
| Optimization Report | < 10 minutes |
| SEO Audit | < 10 minutes |
| Output Quality Score | > 85/100 |

---

## 🚀 Future Enhancements

### Planned Skills
- [ ] Link Building Skill
- [ ] Meta Tag Generator
- [ ] Content Calendar Planner
- [ ] Competitor Analysis
- [ ] Rank Tracking
- [ ] Social Media Content

### Planned Features
- [ ] Skill chaining (combine multiple skills)
- [ ] Skill templates library
- [ ] Performance analytics
- [ ] A/B testing for content
- [ ] Multi-language support

---

**Version:** 1.0.0  
**Created:** 2026-01-14  
**Skills Available:** 4 core skills  
**Status:** ✅ Production Ready
