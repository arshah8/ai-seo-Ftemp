# SEO Content Agent Skills (v2)

## Architecture

- **LLM:** OpenRouter `meta-llama/llama-3.3-70b-instruct:free` via `src/llm_client.py`
- **SERP:** ScrapingFish via `src/serp_scraper.py`
- **Keywords:** Google Suggest + pytrends via `src/keyword_engine.py`
- **NLP:** Flair `ner-fast` (lazy load) via `src/nlp_engine.py`
- **Orchestrator:** `src/orchestrator.py` + `src/pipeline_runner.py`

## Skills

| Skill | Module | Data Source |
|-------|--------|-------------|
| keyword_research | `keyword_research/skill.py` | Google Suggest, Trends |
| serp_checking | `serp_checking/skill.py` | ScrapingFish SERP |
| content_writing | `content_writing/skill.py` | 7-step OpenRouter pipeline |
| content_optimization | `content_optimization/skill.py` | NLP + content scorer |
| email_send | `email_send/skill.py` | Gmail API |

## Execution

Skills expose `run(params, vault_path, llm_client, context)` for real API execution.
`SkillExecutor.execute_with_llm()` is the entry point (qwen CLI deprecated).

## Email Requests

See `SEO_Employee_Vault/EMAIL_REQUEST_TEMPLATE.md`. Senders must be in `ALLOWED_EMAILS`.

## Vault Paths

- `Content_Briefs/` — keyword briefs, SERP reports
- `Drafts/` — generated articles
- `Pending_Approval/` — review queue
- `Approved/` — triggers DOCX email delivery
