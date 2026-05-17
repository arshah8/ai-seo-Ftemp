# AI Content Agent Email Request Template

To request an article from the AI Content Agent, send an email to the designated inbox (e.g., `app.reorank@gmail.com`) using the exact format below.

## Subject Line Requirement
**CRITICAL:** The subject line of your email **must contain** the phrase `Article Request` somewhere in it. For example:
- `Article Request: Best SEO Tools`
- `New Article Request for Q3 Campaign`

## Email Body Template

Copy and paste the template below into your email body. Modify the values as needed.

```text
---
word_count: 1500
content_type: informational
tone: professional and engaging
target_country: us
target_language: en
---

Topic: Best SEO Tools for 2026

Instructions:
Please ensure you cover the top 10 tools, compare pricing models, and include a section on how AI is impacting search rankings. Avoid mentioning [Competitor Name].

External Links:
Include these specific contextual backlinks naturally within the text:
- [Best SEO Tools Comparison](https://yourwebsite.com/seo-tools)
- [How AI is Changing Search](https://yourwebsite.com/ai-search-guide)
```

## Field Explanations

### Frontmatter (The lines between `---`)
- **word_count**: The target length of the article. Note that the QA system enforces a publish-ready range (e.g., 1200-1500 words).
- **content_type**: Options are `informational`, `listicle`, or `promotional`.
- **tone**: A brief description of the desired voice (e.g., "professional", "conversational", "authoritative").
- **target_country / target_language**: ISO codes used to gather accurate SERP and Keyword data for your location (e.g., `us`/`en`, `uk`/`en`).

### Main Body
- **Topic**: (Required) The primary subject or keyword for the article.
- **Instructions**: Any specific notes, boundaries, formatting requirements, or competitor sites to avoid.
- **External Links**: The system automatically reads Markdown-formatted links anywhere in your email to insert contextual backlinks in the generated article. Format them exactly like this:
  `[The exact anchor text you want](https://full-url.com/path)`
