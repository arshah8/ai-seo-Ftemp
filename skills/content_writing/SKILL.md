# Content Writing Skill

## 🎯 Purpose

Create SEO-optimized content from a content brief.

## 📥 Input

- `brief_file`: Path to content brief file
- `topic`: Content topic
- `target_keyword`: Primary target keyword
- `word_count`: Target word count
- `tone`: Writing tone (professional/conversational/etc.)

## 📤 Output

Creates a content draft in `/Drafts/` with:
- Full article content
- Optimized H1/H2/H3 structure
- Keyword placement throughout
- Internal/external link suggestions
- Meta tags
- Image recommendations

## 🔄 Workflow

1. Read content brief
2. Research topic if needed
3. Write introduction (hook + problem + promise)
4. Write main content sections
5. Add conclusion with CTA
6. Optimize for SEO (keyword placement, meta tags)
7. Add internal/external linking suggestions
8. Save draft to vault
9. Move to Pending_Approval
10. Update dashboard

## 📋 Template

Output follows the template in `templates/article_template.md`

## 💡 Usage

**Command Line:**
```bash
python skills/content_writing/skill.py \
  --vault /path/to/vault \
  --brief "Content_Briefs/KEYWORD_BRIEF_topic.md" \
  --topic "AI SEO Tools"
```

**Python:**
```python
from skills.skill_loader import SkillExecutor

executor = SkillExecutor(vault_path)
result = executor.execute('content_writing', {
    'brief_file': 'KEYWORD_BRIEF_ai_seo_tools.md',
    'topic': 'AI SEO Tools 2026',
    'word_count': 2500
})
```

---

**Version:** 1.0.0  
**Created:** 2026-01-14
