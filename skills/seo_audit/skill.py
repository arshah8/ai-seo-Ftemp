"""
SEO Audit Skill for SEO Content Writing Employee

Performs comprehensive SEO audits.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


def generate_prompt(params: Dict[str, Any], vault_path: Path) -> str:
    """Generate prompt for SEO audit."""
    
    url = params.get('url', '')
    audit_type = params.get('audit_type', 'comprehensive')
    
    return f"""You are an expert SEO Auditor. Perform comprehensive SEO audit.

## Task
Audit Type: {audit_type}
URL/Content: {url if url else 'Content from vault'}

## Vault Path
{vault_path}

## Instructions

### Step 1: Read Standards
Read Content_Handbook.md for SEO quality standards

### Step 2: Perform SEO Audit

Analyze these areas based on audit type:

**Technical SEO:**
- Page load speed factors
- Mobile-friendliness
- HTTPS status
- URL structure
- Schema markup
- Canonical tags
- Robots.txt accessibility
- Sitemap presence

**On-Page SEO:**
- Title tag (length, keyword usage)
- Meta description (length, CTA, keyword)
- H1 heading (unique, keyword)
- H2/H3 structure (logical hierarchy)
- Keyword placement and density
- Image optimization (alt text, size)
- Internal linking
- External linking
- URL structure

**Content Quality:**
- Word count adequacy
- Readability score
- Depth of coverage
- Originality
- Accuracy
- Freshness (last updated)
- User intent match
- Featured snippet optimization

**User Experience:**
- Page structure
- Formatting (bullets, whitespace)
- Media usage
- Call-to-action clarity
- Navigation ease

### Step 3: Create Audit Report

Create in `/Content_Briefs/`:
`SEO_AUDIT_{sanitize_topic(url or audit_type)}.md`

```markdown
---
type: seo_audit_report
skill: seo_audit
audit_type: {audit_type}
url: {url}
created: {datetime.now().isoformat()}
status: ready
---

# SEO Audit Report

## Executive Summary

**Overall SEO Score:** [0-100]/100

| Category | Score | Issues |
|----------|-------|--------|
| Technical SEO | [0-100] | [count] |
| On-Page SEO | [0-100] | [count] |
| Content Quality | [0-100] | [count] |
| User Experience | [0-100] | [count] |

**Summary:** [2-3 sentences on overall state]

---

## Technical SEO Analysis

### Score: [0-100]

#### ✅ Passing Checks
- [Check 1]
- [Check 2]

#### ⚠️ Issues Found

**Critical:**
- [ ] [Issue 1]
  - Impact: [SEO impact]
  - Fix: [How to fix]

**Warnings:**
- [ ] [Issue 1]
  - Recommendation: [Action]

---

## On-Page SEO Analysis

### Score: [0-100]

### Title Tag
**Current:** [title]
**Length:** [X] characters
**Status:** [Good/Too Short/Too Long/Missing Keyword]
**Recommendation:** [optimized title]

### Meta Description
**Current:** [description or "Missing"]
**Length:** [X] characters
**Status:** [Good/Too Short/Too Long/Missing CTA]
**Recommendation:** [optimized description]

### Headings
**H1:** [current H1]
**Status:** [Good/Missing/Multiple/No Keyword]
**Recommendation:** [optimized H1]

**H2 Structure:**
1. [H2 1] - [status]
2. [H2 2] - [status]
3. [H2 3] - [status]

### Keyword Analysis
**Target Keyword:** [keyword]
**Density:** [X%]
**In Title:** [Yes/No]
**In H1:** [Yes/No]
**In First 100 Words:** [Yes/No]
**Total Mentions:** [count]
**Status:** [Good/Needs Improvement]

### Images
**Total Images:** [count]
**With Alt Text:** [count]
**Status:** [Good/Needs Improvement]
**Recommendations:** [specific fixes]

### Links
**Internal Links:** [count] - [status]
**External Links:** [count] - [status]
**Broken Links:** [count] - [status]

---

## Content Quality Analysis

### Score: [0-100]

### Word Count
**Current:** [X] words
**Recommended:** [Y] words
**Status:** [Good/Too Short/Too Long]

### Readability
**Grade Level:** [estimate]
**Status:** [Good/Too Complex/Too Simple]

### Depth
**Coverage:** [Shallow/Moderate/Comprehensive]
**Missing Topics:** [list]

### Freshness
**Last Updated:** [date or "Unknown"]
**Status:** [Current/Outdated]

---

## Priority Action List

### 🔴 Critical (Fix This Week)
1. [ ] [Action 1]
2. [ ] [Action 2]
3. [ ] [Action 3]

### 🟡 Important (Fix This Month)
1. [ ] [Action 1]
2. [ ] [Action 2]

### 🟢 Nice to Have (When Possible)
1. [ ] [Action 1]
2. [ ] [Action 2]

---

## Detailed Recommendations

### Quick Wins (High Impact, Low Effort)
1. [Recommendation 1]
2. [Recommendation 2]

### Major Projects (High Impact, High Effort)
1. [Project 1]
2. [Project 2]

---

## Monitoring Recommendations

Track these metrics after implementing changes:
- [Metric 1]
- [Metric 2]
- [Metric 3]

Review date: [30 days from now]

---

*Created by SEO Content Writing Employee - SEO Audit Skill*
*Date: {datetime.now().strftime('%Y-%m-%d')}*
*Audit Type: {audit_type}*
```

### Step 4: Update Dashboard
Add: "- [{timestamp}] 🔍 SEO Audit: {url or audit_type}"

### Step 5: Log Activity
Create entry in `/Logs/seo_audit_{date}.md`

---

**Start by reading Content_Handbook.md**
"""


def sanitize_topic(topic: str) -> str:
    """Sanitize topic for filename."""
    invalid_chars = '<>:"/\\|？*'
    for char in invalid_chars:
        topic = topic.replace(char, '_')
    # Extract domain from URL if present
    if topic.startswith('http'):
        topic = topic.replace('https://', '').replace('http://', '').split('/')[0]
    return topic.replace(' ', '_').lower()[:50]


def execute(params: Dict[str, Any], vault_path: Path) -> Dict[str, Any]:
    """Execute the SEO audit skill."""
    logger.info(f'Executing SEO audit: {params.get("audit_type")}')
    
    audit_type = params.get('audit_type', 'comprehensive')
    url = params.get('url', '')
    safe_name = sanitize_topic(url or audit_type)
    
    report_path = vault_path / 'Content_Briefs' / f'SEO_AUDIT_{safe_name}.md'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    return {
        'skill': 'seo_audit',
        'audit_type': audit_type,
        'url': url,
        'report_path': str(report_path),
        'status': 'prompt_generated'
    }


def main():
    """Command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='SEO Audit Skill')
    parser.add_argument('--vault', type=str, required=True, help='Vault path')
    parser.add_argument('--audit-type', type=str, default='comprehensive', help='Audit type')
    parser.add_argument('--url', type=str, help='URL to audit')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    params = {
        'audit_type': args.audit_type,
        'url': args.url
    }
    
    prompt = generate_prompt(params, vault_path)
    prompt_file = vault_path / '.seo_audit_prompt.txt'
    prompt_file.write_text(prompt)
    
    print(f"✅ SEO audit prompt generated")
    print(f"📄 Saved to: {prompt_file}")
    
    result = execute(params, vault_path)
    print(f"\n📊 Report will be: {result['report_path']}")


if __name__ == '__main__':
    main()
