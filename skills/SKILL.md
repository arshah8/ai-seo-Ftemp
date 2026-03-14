# SEO Content Writing Employee - Agent Skills

## 📚 Skill Architecture

This system uses **reusable Agent Skills** - modular, specialized capabilities that qwen Code can invoke to perform specific SEO tasks.

### 🎯 Available Skills

| Skill | Purpose | Input | Output |
|-------|---------|-------|--------|
| **Keyword Research** | Comprehensive keyword analysis | Topic/keyword | Keyword brief with metrics |
| **Content Writing** | SEO-optimized content creation | Content brief | Full article draft |
| **Content Optimization** | Improve existing content | Content URL/text | Optimization recommendations |
| **SEO Audit** | Technical SEO analysis | Page/content | Audit report with issues |
| **Meta Generator** | Meta tags creation | Content/topic | Title + meta description |
| **Outline Builder** | Content structure | Topic + keywords | Detailed outline |

### 📁 Skill Structure

```
skills/
├── SKILL.md                    # This file - skill documentation
├── skill_loader.py             # Loads and executes skills
├── keyword_research/
│   ├── SKILL.md               # Keyword research skill docs
│   ├── skill.py               # Main skill implementation
│   └── templates/             # Output templates
├── content_writing/
│   ├── SKILL.md
│   ├── skill.py
│   └── templates/
├── content_optimization/
│   ├── SKILL.md
│   ├── skill.py
│   └── templates/
└── seo_audit/
    ├── SKILL.md
    ├── skill.py
    └── templates/
```

### 🔄 How Skills Work

1. **Trigger**: Orchestrator detects content type
2. **Load**: Skill loader imports the appropriate skill
3. **Execute**: Skill runs with specialized prompt
4. **Output**: Structured output saved to vault
5. **Log**: Action logged for audit trail

### 💡 Using Skills

**In qwen Code:**
```bash
qwen --prompt "Load and execute keyword_research skill for topic: AI SEO tools 2026"
```

**In Orchestrator:**
```python
from skills.skill_loader import SkillExecutor

executor = SkillExecutor(vault_path)
result = executor.execute('keyword_research', {
    'topic': 'AI SEO tools 2026',
    'priority': 'high'
})
```

**Manually:**
```bash
python skills/keyword_research/skill.py --topic "AI SEO tools 2026"
```

---

## 🎯 Skill Specifications

### Keyword Research Skill

**Purpose:** Comprehensive keyword analysis and opportunity identification

**Input:**
- Topic/primary keyword
- Target audience (optional)
- Content type (optional)

**Output:**
- Primary keyword metrics
- 15+ related keywords
- Search intent analysis
- Competition analysis
- Quick win opportunities
- Content recommendations

**Template:** `keyword_research/templates/brief_template.md`

### Content Writing Skill

**Purpose:** Create SEO-optimized content from brief

**Input:**
- Content brief
- Target keywords
- Outline
- Word count target

**Output:**
- Full article draft
- Optimized meta tags
- Internal linking suggestions
- Image recommendations

**Template:** `content_writing/templates/article_template.md`

### Content Optimization Skill

**Purpose:** Improve existing content for SEO

**Input:**
- Content URL or text
- Target keyword
- Current performance data (optional)

**Output:**
- SEO audit score
- Issue list (critical/warning/info)
- Specific recommendations
- Priority action items

**Template:** `content_optimization/templates/audit_template.md`

---

## 🚀 Creating New Skills

1. Create folder: `skills/new_skill/`
2. Add `SKILL.md` with documentation
3. Implement `skill.py` with Skill class
4. Add templates in `templates/`
5. Register in `skill_loader.py`

---

**Version:** 1.0.0  
**Created:** 2026-01-14  
**Skills Available:** 4 core skills
