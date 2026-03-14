# Keyword Research Skill

## 🎯 Purpose

Perform comprehensive keyword research and analysis for SEO content planning.

## 📥 Input

- `topic`: Primary topic or keyword to research
- `priority`: Priority level (high/medium/low)
- `audience`: Target audience (optional)
- `content_type`: Type of content (blog/guide/comparison)

## 📤 Output

Creates a keyword research brief in `/Content_Briefs/` with:
- Primary keyword analysis
- 15+ related keywords with metrics
- Search intent analysis
- Competition analysis
- Quick win opportunities
- Content recommendations

## 🔄 Workflow

1. Read topic and parameters
2. Analyze search intent
3. Generate related keywords
4. Estimate metrics (volume, difficulty, CPC)
5. Analyze competition
6. Identify quick wins
7. Create content recommendations
8. Save brief to vault
9. Update dashboard
10. Log activity

## 📋 Template

Output follows the template in `templates/brief_template.md`

## 💡 Usage

**Command Line:**
```bash
python skills/keyword_research/skill.py \
  --vault /path/to/vault \
  --topic "AI SEO tools 2026" \
  --priority high
```

**Python:**
```python
from skills.skill_loader import SkillExecutor

executor = SkillExecutor(vault_path)
result = executor.execute('keyword_research', {
    'topic': 'AI SEO tools 2026',
    'priority': 'high'
})
```

**qwen Code:**
```bash
qwen --prompt "Execute keyword_research skill for topic: AI SEO tools 2026"
```

---

**Version:** 1.0.0  
**Created:** 2026-01-14
