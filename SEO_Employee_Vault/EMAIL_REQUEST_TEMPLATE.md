# Email Request Template

Send requests **to:** `app.reorank@gmail.com`  
Send **from:** an address listed in `.env` → `ALLOWED_EMAILS`

**Subject must include:** `Article Request` (anywhere in the subject line)

Example subject: `Article Request — Best CRM Tools 2026`

**Body:** article details, optional YAML block, instructions, and external links.

```
---
type: content_request
articles: 1
content_type: informational
word_count: 2000
tone: professional
target_country: us
target_language: en
---

Topic: Best Project Management Tools for Remote Teams in 2026

External Links:
- [Asana](https://asana.com) anchor: "project management platform"

Instructions:
- Focus on tools under $20/month
- Include comparison table
```

## What happens next

1. Gmail watcher accepts only allowlisted senders + `Article Request` in subject
2. System runs keyword + SERP + NLP + 7-step writing
3. **Automated QA** validates formatting, intent, links, EEAT, SERP uniqueness, AI patterns (up to 4 revision passes)
4. On pass → **DOCX emailed automatically** to your allowlisted address
5. On fail after max iterations → `Pending_Approval/` for manual review

## Fields

| Field | Values |
|-------|--------|
| articles | 1–10 |
| content_type | informational, listicle, promotional |
| word_count | 500–5000 |
