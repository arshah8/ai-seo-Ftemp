# SEO Audit Skill

## 🎯 Purpose

Perform comprehensive technical SEO audit of a page or content.

## 📥 Input

- `url`: Page URL to audit (or content text)
- `audit_type`: Type of audit (onpage/technical/content)
- `target_keywords`: Keywords to check rankings for

## 📤 Output

Creates audit report in `/Content_Briefs/` with:
- Overall SEO score
- Technical issues
- On-page SEO analysis
- Content quality assessment
- Priority fix list
- Actionable recommendations

## 🔄 Workflow

1. Crawl/analyze the page
2. Check technical SEO factors
3. Analyze on-page elements
4. Assess content quality
5. Review internal/external links
6. Check mobile-friendliness
7. Assess page speed factors
8. Generate comprehensive report
9. Save to vault
10. Update dashboard

## 💡 Usage

```bash
python skills/seo_audit/skill.py \
  --vault /path/to/vault \
  --url "https://example.com/page" \
  --audit-type onpage
```

---

**Version:** 1.0.0  
**Created:** 2026-01-14
