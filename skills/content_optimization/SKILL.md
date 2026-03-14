# Content Optimization Skill

## 🎯 Purpose

Analyze and optimize existing content for better SEO performance.

## 📥 Input

- `content`: Content text or file path
- `target_keyword`: Primary keyword to optimize for
- `url`: Content URL (optional)
- `current_ranking`: Current position (optional)

## 📤 Output

Creates optimization report in `/Content_Briefs/` with:
- SEO audit score
- Critical issues
- Warning items
- Specific recommendations
- Priority action list
- Before/after examples

## 🔄 Workflow

1. Read content and guidelines
2. Analyze on-page SEO factors
3. Check keyword placement and density
4. Review meta tags
5. Analyze header structure
6. Check internal/external linking
7. Assess readability
8. Generate recommendations
9. Create optimization report
10. Save to vault

## 💡 Usage

```bash
python skills/content_optimization/skill.py \
  --vault /path/to/vault \
  --content "path/to/article.md" \
  --target-keyword "SEO tips"
```

---

**Version:** 1.0.0  
**Created:** 2026-01-14
