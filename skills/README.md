# Skills Directory

Agent skills for the AI SEO Content Agent v2 pipeline.

## Flow

```
Email (allowlisted) → Content_Ideas → pipeline_runner
  → keyword_engine → serp_scraper → nlp_engine
  → ContentWritingPipeline (7 LLM steps)
  → content_scorer → Drafts / Pending_Approval
  → Approved → DOCX + Gmail
```

## Setup

1. Copy `.env.example` to `.env` and fill API keys
2. Set `ALLOWED_EMAILS`
3. Run `pip install -r requirements.txt`
4. `pm2 start ecosystem.config.js`

## User Template

[EMAIL_REQUEST_TEMPLATE.md](../SEO_Employee_Vault/EMAIL_REQUEST_TEMPLATE.md)
