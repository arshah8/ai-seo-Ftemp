# SERP Checking Skill

## 🎯 Purpose

Analyze Google Search results for a given topic to understand the competitive landscape, identify content gaps, and extract high-ranking structures.

## 📥 Input

- `topic`: The primary keyword or topic to research
- `keyword_brief`: Path to the existing keyword research brief (optional)
- `priority`: Priority level (high/medium/low)

## 📤 Output

Creates a SERP analysis report in `/Content_Briefs/` named `SERP_ANALYSIS_[topic].md` with:
- Top 10 ranking competitors analysis
- Common themes and structures across top results
- High-performing content formats (lists, guides, videos)
- Average word count and media rich-ness
- Specific content gaps and opportunities to differentiate
- Recommended heading structure based on SERP analysis

## 🔄 Workflow

1.  **Search**: Perform a search for the `topic`.
2.  **Analyze SERP**: Look at the top 10 results, their titles, and snippets.
3.  **Analyze Competitors**: Browse 3-5 top competitors to understand their depth, structure, and tone.
4.  **Identify Patterns**: Note common sections, FAQs, and media used by all high-ranking pages.
5.  **Find the "Edge"**: Identify what competitors are missing or where they are outdated.
6.  **Synthesize**: Create the SERP Analysis Report.
7.  **Update Dashboard**: Log the completion of SERP analysis.

## 💡 Usage

**Python:**
```python
from skills.skill_loader import SkillExecutor

executor = SkillExecutor(vault_path)
result = executor.execute('serp_checking', {
    'topic': 'AI SEO Tools 2026',
    'keyword_brief': 'Content_Briefs/KEYWORD_BRIEF_ai_seo_tools.md'
})
```

**qwen Code:**
```bash
qwen --prompt "Execute serp_checking skill for topic: Best AI SEO Tools"
```

---

**Version:** 1.0.0
**Created:** 2026-03-14
