## **SEO Content Writing Employee Hackathon: Building Autonomous SEO FTEs in 2026**

**Tagline:** *Your SEO content empire on autopilot. Local-first, agent-driven, human-in-the-loop.*

This document serves as a comprehensive architectural blueprint and hackathon guide for building an **SEO Content Writing Digital FTE** (Full-Time Equivalent). It proposes a futuristic, local-first approach to automation where an AI agent—powered by **qwen Code** and **Obsidian**—proactively manages your SEO content creation, keyword research, content optimization, and publishing 24/7.

This hackathon takes the concept of a "Personal AI Employee" and specializes it for **SEO content operations**. The AI doesn't just wait for you to assign topics; it proactively researches keywords, creates content briefs, writes SEO-optimized articles, optimizes existing content, and publishes to your CMS—all while maintaining your brand voice and SEO standards using **qwen Code** as the executor and **Obsidian** as the management dashboard.

All our faculty members and students will build this SEO Content Writing Employee using qwen Code.

**Standout Idea:** The **"Monday Morning Content Briefing,"** where the AI autonomously audits content performance, identifies ranking opportunities, and presents a pipeline of optimized content ready for review—transforms the AI from a writing tool into a proactive SEO strategist.

**Architecture & Tech Stack:**

The proposed stack is robust, privacy-focused, and clever:

* **The Brain:** qwen Code acts as the reasoning engine. We add the Ralph Wiggum Stop hook to let the agent continuously iterate until the assigned task is complete.
* **The Memory/GUI:** Obsidian (local Markdown) is used as the dashboard, keeping data local and accessible.
* **The Senses (Watchers):** Lightweight Python scripts monitor Google Search Console, keyword rankings, competitor content, and content calendars to trigger the AI.
* **The Hands (MCP):** Model Context Protocol (MCP) servers handle external actions like publishing to WordPress, fetching analytics, and running SEO audits.

This architecture solves the "lazy agent" problem by using "Watchers" to wake the agent up rather than waiting for user input and "Ralph Wiggum" (a Stop hook pattern) to keep it working until done.

This is an exceptional technical hackathon project. It moves beyond "prompt engineering" into "agent engineering." It provides a complete, viable path to building a functional autonomous SEO content employee using tools available in 2026 (or today).

**Research and Show Case Meeting Every Wednesday:**
We will be holding a Research Meeting every Wednesday at 10:00 pm on Zoom all of you are welcome to join, the first meeting will be held on Wednesday, Jan 7th, 2026:

[https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)

* *Meeting ID:* 871 8870 7642
* *Passcode:* 744832

If the Zoom meeting is full, you may watch live or recording at:

[https://www.youtube.com/@panaversity](https://www.youtube.com/@panaversity)

In these meetings we will be teaching each other how to build and enhance our first AI Employee.

# **Digital FTE: The New Unit of Value**

A Digital FTE (Full-Time Equivalent) is an AI agent that is built, "hired," and priced as if it were a human employee. This shifts the conversation from "software licenses" to "headcount budgets."

## **Human SEO Writer vs Digital SEO FTE**

| Feature | Human SEO Writer | Digital SEO FTE (Custom Agent) |
| ----- | ----- | ----- |
| Availability | 40 hours / week | 168 hours / week (24/7) |
| Monthly Cost | $3,000 – $6,000+ | $300 – $1,000 |
| Ramp-up Time | 2 – 4 Months | Instant (via SKILL.md) |
| Consistency | Variable (80–90% quality) | Predictable (95%+ consistency) |
| Scaling | Linear (Hire 10 for 10x content) | Exponential (Instant duplication) |
| Cost per Article | ~$100 – $300 | ~$5 – $15 |
| Annual Output | ~100 articles | ~2,000+ articles |
| Research Speed | 2–4 hours per article | 10–15 minutes per article |

**The 'Aha!' Moment: A Digital SEO FTE works nearly 9,000 hours a year vs a human's 2,000. The cost per article reduction (from ~$200 to ~$10) is a 95% cost saving—usually the threshold where a CEO approves a project without further debate.**

# **Prerequisites & Setup**

Before diving into building your SEO Content Writing Employee, ensure you have the following prerequisites in place. Estimated total setup time: 2-3 hours.

## **Required Software**

| Component | Requirement | Purpose |
| :---- | :---- | :---- |
| [qwen Code](https://qwen.com/product/qwen-code) | Active subscription (Pro or Use Free Gemini API with qwen Code Router) | Primary reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ (free) | Knowledge base & dashboard |
| [Python](https://www.python.org/downloads/) | 3.13 or higher | Sentinel scripts & orchestration |
| [Node.js](http://Node.js) | v24+ LTS | MCP servers & automation |
| [Github Desktop](https://desktop.github.com/download/) | Latest stable | Version control for your vault |

## **Hardware Requirements**

* Minimum: 8GB RAM, 4-core CPU, 20GB free disk space
* Recommended: 16GB RAM, 8-core CPU, SSD storage
* For always-on operation: Consider a dedicated mini-PC or cloud VM
* Stable internet connection for API calls (10+ Mbps recommended)

## **Skill Level Expectations**

This hackathon assumes intermediate technical proficiency:

* Comfortable with command-line interfaces (terminal/bash)
* Understanding of file systems and folder structures
* Familiarity with APIs (what they are, how to call them)
* No prior AI/ML experience required
* Able to use and prompt qwen Code
* Prompt qwen Code to convert AI functionality into [Agent Skills](https://platform.qwen.com/docs/en/agents-and-tools/agent-skills/overview)

## **Pre-Hackathon Checklist**

1. Install all required software listed above
2. Create a new Obsidian vault named "SEO_Employee_Vault"
3. Verify qwen Code works by running: `qwen --version`
4. Set up a UV Python project
5. Join the Wednesday Research Meeting Zoom link
6. Obtain API keys for: Google Search Console, WordPress (optional), Ahrefs/SEMrush (optional)

# **Hackathon Scope & Tiered Deliverables**

To accommodate varying skill levels and time availability, we define three achievement tiers. Choose your target based on your experience and ambition.

## **Bronze Tier: Foundation (Minimum Viable Deliverable)**

**Estimated time: 8-12 hours**

* Obsidian vault with `Dashboard.md` and `Content_Handbook.md`
* One working Watcher script (File system OR keyword tracking)
* qwen Code successfully reading from and writing to the vault
* Basic folder structure: `/Inbox`, `/Content_Ideas`, `/Drafts`, `/Pending_Review`, `/Published`
* One content type workflow (blog posts)
* All AI functionality should be implemented as [Agent Skills](https://platform.qwen.com/docs/en/agents-and-tools/agent-skills/overview)

## **Silver Tier: Functional SEO Assistant**

**Estimated time: 20-30 hours**

1. All Bronze requirements plus:
2. Two or more Watcher scripts (e.g., Google Search Console + File system)
3. Keyword research automation with competition analysis
4. qwen reasoning loop that creates `Content_Brief.md` and `SEO_Optimized_Draft.md` files
5. One working MCP server for external action (WordPress publishing)
6. Human-in-the-loop approval workflow for content before publishing
7. Basic scheduling via cron or Task Scheduler
8. Google Analytics integration for performance tracking
9. All AI functionality should be implemented as [Agent Skills](https://platform.qwen.com/docs/en/agents-and-tools/agent-skills/overview)

## **Gold Tier: Autonomous SEO Employee**

**Estimated time: 40+ hours**

1. All Silver requirements plus:
2. Full SEO workflow integration (Research → Write → Optimize → Publish → Track)
3. Google Search Console integration for query/ranking monitoring
4. Ahrefs/SEMrush integration for keyword research and competitor analysis
5. Multiple MCP servers for different action types (WordPress, Analytics, SEO tools)
6. Weekly Content Performance Audit with SEO Briefing generation
7. Content optimization recommendations for underperforming posts
8. Error recovery and graceful degradation
9. Comprehensive audit logging
10. Ralph Wiggum loop for autonomous multi-step content creation
11. Documentation of your architecture and lessons learned
12. All AI functionality should be implemented as [Agent Skills](https://platform.qwen.com/docs/en/agents-and-tools/agent-skills/overview)

## **Platinum Tier: Always-On Cloud + Local Executive (Production-ish SEO Employee)**

**Estimated time: 60+ hours**

All Gold requirements plus:

1. **Run the SEO Employee on Cloud 24/7** (always-on watchers + orchestrator + health monitoring). Deploy a Cloud VM (Oracle/AWS/etc.) - [Oracle Cloud Free VMs](https://www.oracle.com/cloud/free/) can be used for this.
2. **Work-Zone Specialization (domain ownership)**:
   1. **Cloud owns:** Keyword research, content drafting, SEO optimization, performance analysis (draft-only; requires Local approval before publish)
   2. **Local owns:** Final review, publishing approval, brand voice validation
3. **Delegation via Synced Vault (Phase 1)**:
   1. Agents communicate by **writing files** into: `/Content_Ideas/`, `/Drafts/`, `/Pending_Review/`, `/Approved/`
   2. Prevent double-work using: `/In_Progress/<agent>/` claim-by-move rule
   3. Cloud writes drafts to `/Drafts/`, Local reviews and moves to `/Approved/` for publishing
   4. For Vault sync (Phase 1) use Git (recommended) or Syncthing.
   5. **Claim-by-move rule:** first agent to move an item from `/Content_Ideas` to `/In_Progress/<agent>/` owns it; other agents must ignore it.
4. **Security rule:** Vault sync includes only markdown/state. Secrets never sync (.env, API tokens, OAuth credentials).
5. **Platinum demo (minimum passing gate):** Keyword opportunity detected while Local is offline → Cloud researches + writes optimized draft → when Local returns, user reviews → Local approves → Cloud publishes via WordPress MCP → logs → moves task to `/Published`.

# **1. The "Foundational Layer" (Local Engine)**

* **The Nerve Center (Obsidian):** Acts as the **GUI (Graphical User Interface)** and **Long-Term Memory**.
  * **Dashboard.md:** Real-time summary of content pipeline, keyword rankings, and publishing status.
  * **Content_Handbook.md:** Contains your "Content Rules" (e.g., "Always write in conversational tone," "Target 1500+ words for pillar content," "Flag any keyword with KD < 30 for immediate content creation").
* **The Muscle (qwen Code):** Runs in your terminal, pointed at your Obsidian vault. It uses its **File System tools** to read your content briefs and write drafts. The Ralph Wiggum loop (a Stop hook) keeps qwen iterating until content is complete.

# **2. Architecture: Perception → Reasoning → Action**

## **A. Perception (The "Watchers")**

Since qwen Code can't "listen" to the internet 24/7, you use lightweight **Python Sentinel Scripts** running in the background:

* **Search Console Watcher:** Monitors Google Search Console for new ranking opportunities, dropping queries, and indexing issues.
* **Keyword Watcher:** Tracks target keyword rankings and alerts when new opportunities emerge.
* **Competitor Watcher:** Monitors competitor content for gaps and opportunities.
* **Calendar Watcher:** Checks your content calendar for scheduled topics and deadlines.

# **Watcher Architecture**

The Watcher layer is your SEO Employee's sensory system. These lightweight Python scripts run continuously, monitoring various inputs and creating actionable files for qwen to process.

## **Core Watcher Pattern**

All Watchers follow this structure:

```python
# base_watcher.py - Template for all watchers
import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod

class BaseWatcher(ABC):
    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.content_ideas = self.vault_path / 'Content_Ideas'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)

    @abstractmethod
    def check_for_updates(self) -> list:
        '''Return list of new items to process'''
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        '''Create .md file in Content_Ideas folder'''
        pass

    def run(self):
        self.logger.info(f'Starting {self.__class__.__name__}')
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    self.create_action_file(item)
            except Exception as e:
                self.logger.error(f'Error: {e}')
            time.sleep(self.check_interval)
```

## **Google Search Console Watcher Implementation**

```python
# search_console_watcher.py
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from base_watcher import BaseWatcher
from datetime import datetime, timedelta

class SearchConsoleWatcher(BaseWatcher):
    def __init__(self, vault_path: str, credentials_path: str, site_url: str):
        super().__init__(vault_path, check_interval=3600)  # Check hourly
        self.creds = Credentials.from_authorized_user_file(credentials_path)
        self.service = build('searchconsole', 'v1', credentials=self.creds)
        self.site_url = site_url
        self.processed_queries = set()

    def check_for_updates(self) -> list:
        # Get search analytics for last 7 days
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        request = {
            'startDate': start_date,
            'endDate': end_date,
            'dimensions': ['query'],
            'rowLimit': 100,
            'startRow': 0
        }
        
        response = self.service.searchanalytics().query(
            siteUrl=self.site_url, 
            body=request
        ).execute()
        
        opportunities = []
        for row in response.get('rows', []):
            query = row['keys'][0]
            impressions = row.get('impressions', 0)
            ctr = row.get('ctr', 0)
            position = row.get('position', 0)
            
            # Identify opportunities: high impressions, low position (4-10)
            if impressions > 100 and 4 <= position <= 10 and query not in self.processed_queries:
                opportunities.append({
                    'query': query,
                    'impressions': impressions,
                    'ctr': ctr,
                    'position': position,
                    'type': 'ranking_opportunity'
                })
        
        return opportunities

    def create_action_file(self, item) -> Path:
        content = f'''---
type: content_opportunity
source: google_search_console
query: {item['query']}
impressions: {item['impressions']}
ctr: {item['ctr']:.2%}
position: {item['position']:.1f}
created: {datetime.now().isoformat()}
priority: high
status: pending
---

# Content Opportunity: {item['query']}

## Search Performance
- **Impressions (7 days):** {item['impressions']:,}
- **CTR:** {item['ctr']:.2%}
- **Average Position:** {item['position']:.1f}

## Opportunity Analysis
This query has high impressions but we're ranking on page 1-2.
Creating optimized content could push us to top 3.

## Suggested Actions
- [ ] Research keyword difficulty and search intent
- [ ] Create content brief with target keywords
- [ ] Write SEO-optimized article (1500+ words)
- [ ] Optimize for featured snippet
- [ ] Add internal linking strategy
'''
        filepath = self.content_ideas / f'GSC_{item["query"].replace(" ", "_")[:50]}.md'
        filepath.write_text(content)
        self.processed_queries.add(item['query'])
        return filepath
```

## **Keyword Tracker Watcher**

```python
# keyword_watcher.py
import requests
from base_watcher import BaseWatcher
from datetime import datetime

class KeywordWatcher(BaseWatcher):
    def __init__(self, vault_path: str, ahrefs_api_key: str):
        super().__init__(vault_path, check_interval=7200)  # Check every 2 hours
        self.api_key = ahrefs_api_key
        self.tracked_keywords = self.load_tracked_keywords()

    def load_tracked_keywords(self) -> list:
        # Load from /Vault/Keyword_Strategy.md
        keyword_file = self.vault_path / 'Keyword_Strategy.md'
        if keyword_file.exists():
            content = keyword_file.read_text()
            # Parse keywords from markdown
            return self.parse_keywords(content)
        return []

    def check_for_updates(self) -> list:
        opportunities = []
        for keyword in self.tracked_keywords:
            # Call Ahrefs API for keyword data
            response = requests.get(
                'https://api.ahrefs.com/v3/keywords',
                params={'keyword': keyword, 'token': self.api_key}
            )
            data = response.json()
            
            # Check for low competition, high volume opportunities
            if data.get('kd', 100) < 30 and data.get('volume', 0) > 500:
                opportunities.append({
                    'keyword': keyword,
                    'volume': data.get('volume', 0),
                    'difficulty': data.get('kd', 100),
                    'cpc': data.get('cpc', 0),
                    'type': 'keyword_opportunity'
                })
        
        return opportunities

    def create_action_file(self, item) -> Path:
        content = f'''---
type: keyword_opportunity
source: ahrefs
keyword: {item['keyword']}
volume: {item['volume']}
difficulty: {item['difficulty']}
cpc: ${item['cpc']:.2f}
created: {datetime.now().isoformat()}
priority: medium
status: pending
---

# Keyword Opportunity: {item['keyword']}

## Keyword Metrics
- **Search Volume:** {item['volume']:,}/month
- **Keyword Difficulty:** {item['difficulty']}/100 (Low Competition!)
- **CPC:** ${item['cpc']:.2f}

## Content Strategy
This keyword has low competition and decent volume.
Quick win opportunity for new content.

## Suggested Actions
- [ ] Analyze search intent (informational/commercial/transactional)
- [ ] Review top 10 ranking pages
- [ ] Create content brief with outline
- [ ] Write comprehensive article targeting this keyword
- [ ] Plan internal and external links
'''
        filepath = self.content_ideas / f'KW_{item["keyword"].replace(" ", "_")[:50]}.md'
        filepath.write_text(content)
        return filepath
```

## **File System Watcher (for Content Drops)**

```python
# filesystem_watcher.py
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil

class ContentDropHandler(FileSystemEventHandler):
    def __init__(self, vault_path: str):
        self.content_ideas = Path(vault_path) / 'Content_Ideas'

    def on_created(self, event):
        if event.is_directory:
            return
        source = Path(event.src_path)
        dest = self.content_ideas / f'TOPIC_{source.name}'
        shutil.copy2(source, dest)
        self.create_metadata(source, dest)

    def create_metadata(self, source: Path, dest: Path):
        meta_path = dest.with_suffix('.md')
        meta_path.write_text(f'''---
type: topic_drop
original_name: {source.name}
size: {source.stat().st_size}
created: {datetime.now().isoformat()}
---

New topic dropped for content creation.
''')
```

## **B. Reasoning (qwen Code)**

When the **Watcher** detects a change, it triggers a qwen command:

1. **Read:** "Check `/Content_Ideas` and `/Keyword_Strategy`."
2. **Think:** "I see a Search Console opportunity for 'best SEO tools' with 500 impressions at position 7, and an Ahrefs keyword alert for 'content marketing' with KD=25."
3. **Plan:** qwen creates a `Content_Brief.md` in Obsidian with:
   - Target keyword and related terms
   - Search intent analysis
   - Competitor outline analysis
   - Suggested word count
   - Internal linking opportunities
   - Meta description draft

## **C. Action (The "Hands")**

Model Context Protocol (MCP) servers are qwen Code's hands for interacting with external systems. Each MCP server exposes specific capabilities that qwen can invoke.

qwen uses custom **MCP (Model Context Protocol)** servers to act:

* **WordPress MCP:** To publish content, update posts, manage categories/tags.
* **Google Analytics MCP:** To fetch traffic data, engagement metrics, conversion data.
* **SEO Tools MCP:** To run content audits, check keyword density, analyze backlinks.
* **Human-in-the-Loop (HITL):** qwen writes a file: `APPROVAL_REQUIRED_Publish_Post_Title.md`. It **will not** publish until you move that file to the `/Approved` folder.

## **Recommended MCP Servers**

| Server | Capabilities | Use Case |
| :---- | :---- | :---- |
| filesystem | Read, write, list files | Built-in, use for vault |
| wordpress-mcp | Create, update, publish posts | WordPress publishing |
| analytics-mcp | Fetch GA4 metrics, reports | Performance tracking |
| searchconsole-mcp | Query search analytics | Ranking monitoring |
| seo-audit-mcp | Content SEO scoring | On-page optimization |

## **qwen Code Configuration**

Configure MCP servers in your qwen Code settings:

```json
// ~/.config/qwen-code/mcp.json
{
  "servers": [
    {
      "name": "wordpress",
      "command": "node",
      "args": ["/path/to/wordpress-mcp/index.js"],
      "env": {
        "WORDPRESS_URL": "https://your-site.com",
        "WORDPRESS_USERNAME": "your_username",
        "WORDPRESS_APP_PASSWORD": "your_app_password"
      }
    },
    {
      "name": "analytics",
      "command": "node",
      "args": ["/path/to/analytics-mcp/index.js"],
      "env": {
        "GA4_PROPERTY_ID": "G-XXXXXXXXXX",
        "GA4_CREDENTIALS": "/path/to/ga4-credentials.json"
      }
    }
  ]
}
```

## **Human-in-the-Loop Pattern**

For publishing actions, qwen writes an approval request file instead of acting directly:

```markdown
# When qwen detects content ready for publishing:
# 1. Create approval request file

# /Vault/Pending_Approval/PUBLISH_Best_SEO_Tools_2026.md
---
type: approval_request
action: publish_post
title: Best SEO Tools for 2026: Complete Guide
url_slug: best-seo-tools-2026
category: SEO Tools
tags: [seo, tools, marketing]
word_count: 2450
created: 2026-01-07T10:30:00Z
expires: 2026-01-08T10:30:00Z
status: pending
---

# Content Ready for Publishing

## Post Details
- **Title:** Best SEO Tools for 2026: Complete Guide
- **Target Keyword:** best SEO tools
- **Word Count:** 2,450
- **SEO Score:** 92/100
- **Category:** SEO Tools
- **Tags:** seo, tools, marketing

## SEO Checklist
- [x] Target keyword in title
- [x] Meta description optimized (155 chars)
- [x] H1, H2, H3 structure complete
- [x] Internal links added (5)
- [x] External authoritative links (3)
- [x] Images with alt text (4)
- [x] Readability score: Good

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder with comments.
```

The Orchestrator watches the `/Approved` folder and triggers the WordPress MCP action when files appear.

## **D. Persistence (The "Ralph Wiggum" Loop)**

qwen Code runs in interactive mode - after processing a prompt, it waits for more input.
To keep your SEO Employee working autonomously until a task is complete, use the
**Ralph Wiggum pattern**: a Stop hook that intercepts qwen's exit and feeds the prompt back.

**How Does It Work?**

1. Orchestrator creates state file with prompt
2. qwen works on content creation task
3. qwen tries to exit
4. Stop hook checks: Is content file in `/Published`?
5. YES → Allow exit (complete)
6. NO → Block exit, re-inject prompt, and allow qwen to see its own previous output (loop continues)
7. Repeat until complete or max iterations

**Usage**

```bash
# Start a Ralph loop
/ralph-loop "Create SEO-optimized article from /Content_Ideas, move to /Published when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

**Two Completion Strategies:**

1. **Promise-based (simple):** qwen outputs `<promise>TASK_COMPLETE</promise>`
2. **File movement (advanced - Gold tier):** Stop hook detects when content file moves to `/Published`
   - More reliable (completion is natural part of workflow)
   - Orchestrator creates state file programmatically
   - See reference implementation for details

Reference: [https://github.com/anthropics/qwen-code/tree/main/.qwen/plugins/ralph-wiggum](https://github.com/anthropics/qwen-code/tree/main/.qwen/plugins/ralph-wiggum)

# **3. Continuous vs. Scheduled Operations**

| Operation Type | Example Task | Local Trigger |
| :---- | :---- | :---- |
| **Scheduled** | **Daily Content Briefing:** Summarize rankings and opportunities at 8:00 AM. | cron (Mac/Linux) or Task Scheduler (Win) calls qwen. |
| **Continuous** | **Keyword Alerts:** Watch Ahrefs for low-KD keywords matching your topics. | Python watchdog script monitoring keyword API. |
| **Project-Based** | **Pillar Content Creation:** Write 5,000-word ultimate guide on core topic. | Manual topic drop into `/Content_Ideas/Pillar/` folder. |

# **4. Key Hackathon Feature: The "Monday Morning Content Briefing"**

One of the coolest features you can add is the **Autonomous Content Performance Audit**:

1. **The Trigger:** A scheduled task runs every Monday at 7:00 AM.
2. **The Process:** qwen Code reads your `Content_Strategy.md`, checks `/Published` folder for recent posts, queries Google Search Console and Analytics for performance data.
3. **The Deliverable:** It writes a "Monday Morning Content Briefing" in Obsidian, highlighting:
   - **Top Performers:** Articles with highest traffic and rankings
   - **Dropping Content:** Posts losing rankings that need refresh
   - **Quick Wins:** Keywords at position 4-10 that could reach top 3 with optimization
   - **Proactive Suggestion:** "I noticed 'SEO checklist' dropped from position 3 to 7. Shall I update the content with 2026 trends?"

# **Content Briefing Templates**

The Content Briefing feature transforms your SEO Employee from reactive to proactive. Here are the required templates with explicit schemas.

## **Content_Strategy.md Template**

```markdown
# /Vault/Content_Strategy.md
---
last_updated: 2026-01-07
review_frequency: weekly
---

# Q1 2026 Content Strategy

## Content Pillars
1. SEO Fundamentals
2. Technical SEO
3. Content Marketing
4. Link Building
5. Local SEO

## Target Keywords (Priority Tier)
| Keyword | Volume | Difficulty | Priority |
|---------|--------|------------|----------|
| SEO checklist 2026 | 5,400 | 45 | High |
| content optimization | 3,200 | 38 | High |
| local SEO tips | 1,800 | 25 | Medium |

## Content Rules
- Minimum word count: 1,500 for pillar content
- Always include: Table of contents, FAQ section, internal links (5+)
- Tone: Professional but conversational
- Always fact-check with authoritative sources

## Performance Thresholds
Alert if:
- Post drops >3 positions in 7 days
- CTR falls below 2% for top 10 keywords
- No ranking improvement after 30 days

## Publishing Schedule
- Monday: New pillar content
- Wednesday: Update/refresh existing content
- Friday: Quick wins and optimizations
```

## **Weekly Content Audit Logic**

qwen uses pattern matching to identify content needing attention:

```python
# content_audit_logic.py
def analyze_content_performance(post_data):
    alerts = []
    
    # Check for ranking drops
    if post_data['position_change'] < -3:
        alerts.append({
            'type': 'ranking_drop',
            'severity': 'high',
            'action': 'content_refresh_needed'
        })
    
    # Check for CTR issues
    if post_data['ctr'] < 0.02 and post_data['position'] <= 10:
        alerts.append({
            'type': 'low_ctr',
            'severity': 'medium',
            'action': 'meta_description_optimization'
        })
    
    # Check for stagnation
    if post_data['days_published'] > 30 and post_data['position'] > 20:
        alerts.append({
            'type': 'stagnant_content',
            'severity': 'medium',
            'action': 'complete_rewrite_consideration'
        })
    
    return alerts
```

## **Content Briefing Template (Generated Output)**

```markdown
# /Vault/Briefings/2026-01-06_Monday_Content_Briefing.md
---
generated: 2026-01-06T07:00:00Z
period: 2025-12-30 to 2026-01-05
---

# Monday Morning Content Briefing

## Executive Summary
Strong week with 3 articles ranking in top 3. Two posts need immediate attention.

## Top Performers
| Article | Keyword | Position | Traffic | Change |
|---------|---------|----------|---------|--------|
| SEO Checklist 2026 | SEO checklist | #2 | 1,240 | +1 ↑ |
| Content Optimization Guide | content optimization | #3 | 890 | - |
| Local SEO Tips | local SEO tips | #5 | 620 | +2 ↑ |

## Dropping Content (Needs Refresh)
| Article | Keyword | Old Position | New Position | Drop |
|---------|---------|--------------|--------------|------|
| Link Building 2025 | link building strategies | #3 | #8 | -5 ↓ |
| Technical SEO Audit | technical SEO checklist | #5 | #11 | -6 ↓ |

## Quick Wins (Position 4-10)
| Article | Keyword | Current Position | Impressions | Opportunity |
|---------|---------|------------------|-------------|-------------|
| Best SEO Tools | best SEO tools | #7 | 2,340 | Optimize for featured snippet |
| Keyword Research Guide | keyword research | #6 | 1,890 | Add video content |
| On-Page SEO | on-page SEO factors | #9 | 1,560 | Update with 2026 examples |

## Proactive Suggestions

### Content Refresh Needed
- **Link Building 2025**: Dropped 5 positions. Competitors published newer guides.
  - [ACTION] Update with 2026 strategies and case studies? Move to `/Pending_Review`

### Meta Description Optimization
- **Best SEO Tools**: CTR at 1.2% despite #7 position.
  - [ACTION] Rewrite meta description to be more compelling?

### New Content Opportunities
- Identified 5 low-KD keywords (<30) with 1000+ volume
  - [ACTION] Create content briefs for priority keywords?

## This Week's Publishing Plan
- **Monday:** Publish "AI SEO Tools Review" (in `/Approved`)
- **Wednesday:** Refresh "Link Building 2025" → "Link Building 2026"
- **Friday:** Optimize top 3 quick win articles

---
*Generated by SEO Content Employee v0.1*
```

# **5. Complete System Flow**

```
External Sources → Watchers → Obsidian Vault → qwen Code → MCP Servers → Actions
     ↓                                              ↓
(GSC, Ahrefs,                                   (Human Approval)
 WordPress, GA4)                                       ↓
                                                (Publish/Refresh)
```

* **Knowledge Base:** Obsidian (Local Markdown)
* **Logic Engine:** qwen Code (running qwen-4-5-opus or any other LLM using qwen Code Router)
* **External Integration:** **MCP Servers** (Local Node.js/Python scripts) for WordPress, Google Search Console, Google Analytics, Ahrefs/SEMrush
* **Automation Glue:** A master `Orchestrator.py` that handles the timing and folder watching

# **6. Security & Privacy Architecture**

Security is non-negotiable when building an autonomous system that handles API credentials and publishing access. This section outlines required security measures.

## **6.1 Credential Management**

Never store credentials in plain text or in your Obsidian vault.

* Use environment variables for API keys: `export GSC_API_KEY="your-key"`
* For OAuth tokens, use a dedicated secrets manager (e.g., macOS Keychain, Windows Credential Manager, or 1Password CLI)
* Create a `.env` file (add to `.gitignore` immediately) for local development
* Rotate credentials monthly and after any suspected breach

Example `.env` structure:

```bash
# .env - NEVER commit this file
WORDPRESS_URL=https://your-site.com
WORDPRESS_APP_PASSWORD=your_app_password
GSC_CREDENTIALS=/secure/path/gsc-credentials.json
GA4_PROPERTY_ID=G-XXXXXXXXXX
AHREFS_API_KEY=your_ahrefs_key
```

## **6.2 Sandboxing & Isolation**

Protect against unintended actions during development:

* **Development Mode:** Create a `DEV_MODE` flag that prevents any real publishing actions
* **Draft Mode:** All publishing scripts should support a `--draft-only` flag that creates posts as drafts without publishing
* **Separate Accounts:** Use staging/development WordPress instances during development
* **Rate Limiting:** Implement maximum actions per hour (e.g., max 5 posts published, max 20 API calls)

Example draft-only implementation:

```python
# In any publishing script
DRAFT_ONLY = os.getenv('DRAFT_ONLY', 'true').lower() == 'true'

def publish_post(title, content, categories):
    if DRAFT_ONLY:
        logger.info(f'[DRAFT ONLY] Would publish: {title}')
        return {'status': 'draft', 'message': 'Draft mode enabled'}
    # Actual publish logic here
```

## **6.3 Audit Logging**

Every action the AI takes must be logged for review:

```json
{
  "timestamp": "2026-01-07T10:30:00Z",
  "action_type": "content_publish",
  "actor": "qwen_code",
  "target": "Best SEO Tools 2026",
  "parameters": {"word_count": 2450, "category": "SEO Tools"},
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success",
  "url": "https://your-site.com/best-seo-tools-2026"
}
```

Store logs in `/Vault/Logs/YYYY-MM-DD.json` and retain for a minimum 90 days.

## **6.4 Permission Boundaries**

| Action Category | Auto-Approve Threshold | Always Require Approval |
| :---- | :---- | :---- |
| Content drafting | Always auto | N/A |
| SEO optimization | Score > 80 | Score < 80 |
| WordPress publishing | Draft posts only | Published posts |
| Content refresh | Minor edits (<10%) | Major rewrites (>30%) |
| Meta description | Auto-generate | Manual review |

# **7. Error States & Recovery**

Autonomous systems will fail. Plan for it. This section covers common failure modes and recovery strategies.

## **7.1 Error Categories**

| Category | Examples | Recovery Strategy |
| :---- | :---- | :---- |
| Transient | API timeout, rate limit | Exponential backoff retry |
| Authentication | Expired token, revoked API key | Alert human, pause operations |
| Content | qwen generates poor quality | Human review queue |
| Data | Corrupted file, missing field | Quarantine + alert |
| System | Orchestrator crash, disk full | Watchdog + auto-restart |

## **7.2 Retry Logic**

```python
# retry_handler.py
import time
from functools import wraps

def with_retry(max_attempts=3, base_delay=1, max_delay=60):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except TransientError as e:
                    if attempt == max_attempts - 1:
                        raise
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    logger.warning(f'Attempt {attempt+1} failed, retrying in {delay}s')
                    time.sleep(delay)
        return wrapper
    return decorator
```

## **7.3 Graceful Degradation**

When components fail, the system should degrade gracefully:

* **WordPress API down:** Queue posts locally as drafts, publish when restored
* **GSC API timeout:** Never retry aggressively, respect rate limits, cache last known data
* **qwen Code unavailable:** Watchers continue collecting, content ideas queue grows for later processing
* **Obsidian vault locked:** Write to temporary folder, sync when available

## **7.4 Watchdog Process**

```python
# watchdog.py - Monitor and restart critical processes
import subprocess
import time
from pathlib import Path

PROCESSES = {
    'orchestrator': 'python orchestrator.py',
    'gsc_watcher': 'python search_console_watcher.py',
    'keyword_watcher': 'python keyword_watcher.py',
    'file_watcher': 'python filesystem_watcher.py'
}

def check_and_restart():
    for name, cmd in PROCESSES.items():
        pid_file = Path(f'/tmp/{name}.pid')
        if not is_process_running(pid_file):
            logger.warning(f'{name} not running, restarting...')
            proc = subprocess.Popen(cmd.split())
            pid_file.write_text(str(proc.pid))
            notify_human(f'{name} was restarted')

while True:
    check_and_restart()
    time.sleep(60)
```

# **Learning Material To Get Started**

These resources provide a foundational guide on how to integrate qwen Code agentic capabilities with local tools and file systems, which is the exact "foundation layer" required for your SEO content employee project.

## **Prerequisites (Complete Before Hackathon)**

| Topic | Resource | Time |
| :---- | :---- | :---- |
| Presentation | [Google Slides](https://docs.google.com/presentation/d/1UGvCUk1-O8m5i-aTWQNxzg8EXoKzPa8fgcwfNh8vRjQ/edit?usp=sharing) | 2 hours |
| qwen Code Fundamentals | [Agent Factory Docs](https://agentfactory.panaversity.org/docs/AI-Tool-Landscape/qwen-code-features-and-workflows) | 3 hours |
| Obsidian Fundamentals | [Obsidian Help](https://help.obsidian.md/Getting+started) | 30 min |
| Python File I/O | [Real Python](https://realpython.com/read-write-files-python) | 1 hour |
| MCP Introduction | [MCP Docs](https://modelcontextprotocol.io/introduction) | 1 hour |
| Agent Skills | [qwen Skills](https://platform.qwen.com/docs/en/agents-and-tools/agent-skills/overview) | 2 hours |
| WordPress REST API | [WordPress API Docs](https://developer.wordpress.org/rest-api/) | 2 hours |
| Google Search Console API | [GSC API Guide](https://developers.google.com/search/apis/searchconsole) | 2 hours |

## **Core Learning (During Hackathon)**

| Topic | Resource | Type |
| :---- | :---- | :---- |
| qwen + Obsidian Integration | [YouTube](https://www.youtube.com/watch?v=sCIS05Qt79Y) | Video |
| Building MCP Servers | [MCP Quickstart](https://modelcontextprotocol.io/quickstart) | Tutorial |
| qwen Agent Teams | [YouTube](https://www.youtube.com/watch?v=0J2_YGuNrDo) | Video |
| WordPress MCP Server | [GitHub Examples](https://github.com/search?q=wordpress+mcp) | Code |
| SEO Content Best Practices | [Ahrefs Blog](https://ahrefs.com/blog/seo-content-writing/) | Article |

## **Deep Dives (Post-Hackathon)**

* MCP Server Development: [github.com/anthropics/mcp-servers](https://github.com/anthropics/mcp-servers) (reference implementations)
* Production Automation: "Automate the Boring Stuff with Python" (free online book)
* Security Best Practices: OWASP API Security Top 10
* Agent Architecture: "Building LLM-Powered Applications" by Anthropic
* SEO Automation: [Search Engine Journal Automation Guide](https://www.searchenginejournal.com/seo-automation/)

# **Hackathon Rules & Judging Criteria**

## **Participation Rules**

1. Individual or teams of 2-3
2. All code must be original or properly attributed open-source
3. Must use qwen Code as the primary reasoning engine
4. Projects must include documentation and a demo video
5. Must demonstrate at least one working Watcher + MCP integration

## **Judging Criteria**

| Criterion | Weight | Description |
| :---- | :---- | :---- |
| Functionality | 30% | Does it work? Are core SEO features complete? |
| Innovation | 25% | Creative solutions, novel integrations |
| Practicality | 20% | Would you actually use this for content creation? |
| Security | 15% | Proper credential handling, HITL safeguards |
| Documentation | 10% | Clear README, setup instructions, demo |

## **Submission Requirements**

* GitHub repository (public or private with judge access)
* README.md with setup instructions and architecture overview
* Demo video (5-10 minutes) showing key features
* Security disclosure: How credentials are handled
* Tier declaration: Bronze, Silver, Gold, or Platinum
* Submit Form: [Hackathon Submission Form](https://forms.gle/JR9T1SJq5rmQyGkGA)

# **Example: End-to-End Content Creation Flow**

This walkthrough demonstrates a complete flow from keyword opportunity to published content, showing how all components work together.

## **Scenario**

Google Search Console shows a query "best SEO tools 2026" getting 500 impressions at position 7. The AI Employee should: (1) detect the opportunity, (2) research and create content brief, (3) write SEO-optimized article, (4) submit for approval, (5) publish to WordPress.

## **Step 1: Detection (Search Console Watcher)**

The Search Console Watcher detects a ranking opportunity:

```python
# Detected opportunity:
# Query: "best SEO tools 2026"
# Impressions: 523 (7 days)
# Position: 7.2
# CTR: 1.8%

# Watcher creates:
# /Vault/Content_Ideas/GSC_best_SEO_tools_2026.md
```

## **Step 2: Reasoning (qwen Code)**

The Orchestrator triggers qwen to process the Content_Ideas folder:

```markdown
# qwen reads the file and creates:
# /Vault/Content_Briefs/BRIEF_best_SEO_tools_2026.md

---
created: 2026-01-07T10:30:00Z
status: brief_ready
target_keyword: best SEO tools 2026
---

# Content Brief: Best SEO Tools 2026

## Keyword Analysis
- **Target:** best SEO tools 2026
- **Volume:** 2,400/month
- **Difficulty:** 42/100
- **Intent:** Commercial investigation

## Search Intent
Users want a comprehensive, up-to-date comparison of SEO tools with pricing and features.

## Competitor Analysis
Top 3 results average 2,800 words, include comparison tables, and have video content.

## Content Requirements
- **Word Count:** 2,500-3,000
- **Sections:** Introduction, Tool Reviews (10+), Comparison Table, Pricing Guide, FAQ
- **Media:** Comparison table, screenshots, affiliate links
- **Internal Links:** Link to /seo-checklist-2026, /keyword-research-guide

## SEO Checklist
- [ ] Target keyword in H1 and first 100 words
- [ ] Related keywords: SEO software, best SEO platforms, SEO tool comparison
- [ ] Meta description: 155 characters with CTA
- [ ] Schema markup: Product/Review schema for tools

## Outline
1. Introduction (Why trust us, How we tested)
2. Quick Comparison Table
3. Detailed Reviews (Ahrefs, SEMrush, Moz, etc.)
4. Pricing Comparison
5. Which Tool Should You Choose?
6. FAQ
7. Conclusion

---
Ready for content creation. Move to `/In_Progress` to begin writing.
```

## **Step 3: Content Creation (qwen Code with Ralph Wiggum Loop)**

qwen enters Ralph Wiggum loop to write the full article:

```markdown
# qwen creates:
# /Vault/Drafts/DRAFT_best_SEO_tools_2026.md

# Writes full 2,800-word article with:
- Optimized title and meta description
- H1, H2, H3 structure
- Keyword placement throughout
- Internal and external links
- Comparison tables
- FAQ section with schema

# After completion, creates approval request:
# /Vault/Pending_Approval/PUBLISH_best_SEO_tools_2026.md
```

## **Step 4: Approval (Human-in-the-Loop)**

qwen creates an approval request:

```markdown
# /Vault/Pending_Approval/PUBLISH_best_SEO_tools_2026.md
---
action: publish_post
title: Best SEO Tools for 2026: Tested and Compared
url_slug: best-seo-tools-2026
category: SEO Tools
tags: [seo, tools, software, comparison]
word_count: 2847
seo_score: 94/100
created: 2026-01-07T11:45:00Z
status: pending
---

# Content Ready for Publishing

## Post Details
- **Title:** Best SEO Tools for 2026: Tested and Compared
- **Target Keyword:** best SEO tools 2026
- **Word Count:** 2,847
- **SEO Score:** 94/100
- **Category:** SEO Tools
- **Tags:** seo, tools, software, comparison

## SEO Checklist
- [x] Target keyword in title and H1
- [x] Meta description optimized (154 chars)
- [x] H1, H2, H3 structure complete
- [x] Internal links added (6)
- [x] External authoritative links (5)
- [x] Comparison table with schema
- [x] FAQ section with schema
- [x] Readability score: Excellent

## To Approve
Move this file to /Approved folder.

## To Request Changes
Move to /Rejected with comments.
```

You review the content and move the file to `/Approved`.

## **Step 5: Action (WordPress MCP)**

The Orchestrator detects the approved file and calls the WordPress MCP:

```python
# MCP call (simplified)
await wordpress_mcp.create_post({
    title: 'Best SEO Tools for 2026: Tested and Compared',
    content: full_article_content,
    status: 'publish',  # or 'draft' if DRAFT_ONLY=true
    categories: ['SEO Tools'],
    tags: ['seo', 'tools', 'software', 'comparison'],
    yoast_seo: {
        focus_keyword: 'best SEO tools 2026',
        meta_description: 'Discover the best SEO tools for 2026...'
    }
})

# Result logged to /Vault/Logs/2026-01-07.json
# Article URL: https://your-site.com/best-seo-tools-2026
```

## **Step 6: Completion**

qwen updates the Dashboard and moves files to Done:

```markdown
# /Vault/Dashboard.md updated:
## Recent Activity
- [2026-01-07 12:00] Published "Best SEO Tools for 2026" (Position target: Top 3)

# Files moved:
# /Content_Ideas/GSC_... → /Done/
# /Content_Briefs/BRIEF_... → /Done/
# /Drafts/DRAFT_... → /Done/
# /Approved/PUBLISH_... → /Done/
```

# **Troubleshooting FAQ**

## **Setup Issues**

**Q: qwen Code says "command not found"**

A: Ensure qwen Code is installed globally and your PATH is configured. Run: `npm install -g @anthropic/qwen-code`, then restart your terminal.

**Q: Obsidian vault isn't being read by qwen**

A: Check that you're running qwen Code from the vault directory, or using the `--cwd` flag to point to it. Verify file permissions allow read access.

**Q: Google Search Console API returns 403 Forbidden**

A: Your OAuth consent screen may need verification, or you haven't enabled the Search Console API in Google Cloud Console. Check the project settings and ensure your account has access to the property.

**Q: WordPress MCP returns authentication errors**

A: Verify you're using an Application Password (not your regular password). Generate one in WordPress Admin → Users → Profile → Application Passwords.

## **Runtime Issues**

**Q: Watcher scripts stop running overnight**

A: Use a process manager like PM2 (Node.js) or supervisord (Python) to keep them alive. Alternatively, implement the Watchdog pattern from Section 7.

**Q: qwen is generating low-quality content**

A: Review your `Content_Handbook.md` rules. Add more specific examples and style guidelines. Consider lowering autonomy thresholds so more content requires approval before publishing.

**Q: MCP server won't connect**

A: Check that the server process is running (`ps aux | grep mcp`). Verify the path in `mcp.json` is absolute. Check qwen Code logs for connection errors.

**Q: Content ideas queue is growing but not being processed**

A: Check if the Orchestrator is running. Verify the Ralph Wiggum loop hasn't hit max iterations. Review logs for error messages.

## **Security Concerns**

**Q: How do I know my API credentials are safe?**

A: Never commit `.env` files. Use environment variables. Regularly rotate API keys. Implement the audit logging from Section 6 to track all access.

**Q: What if qwen publishes incorrect information?**

A: That's why HITL is critical for publishing. All content should be reviewed before going live. Never auto-publish without approval during the initial deployment phase.

# **Ethics & Responsible Automation**

With great automation comes great responsibility. Consider these principles as you build.

## **When Should AI NOT Act Autonomously?**

* **YMYL Topics:** Your Money Your Life content (health, finance, legal) requires expert review
* **Breaking News:** Time-sensitive content may need human fact-checking
* **Opinion Pieces:** Personal brand voice and perspective should remain human
* **Controversial Topics:** Sensitive subjects require human judgment
* **Client Work:** Always get approval before publishing client-facing content

## **Transparency Principles**

* **Disclose AI involvement:** Consider adding an "AI-assisted" note for transparency
* **Maintain audit trails:** All content decisions should be logged and reviewable
* **Human oversight:** Schedule weekly content reviews to catch quality drift
* **Fact-checking:** Implement verification steps for statistics and claims

## **Quality Control**

* **Plagiarism checks:** Run all content through plagiarism detection before publishing
* **Fact verification:** Cross-reference statistics with primary sources
* **Brand voice alignment:** Regular audits to ensure content matches your tone
* **SEO best practices:** Stay updated with Google algorithm changes

## **The Human Remains Accountable**

Remember: You are responsible for your AI Employee's actions. The content publishes under your name, on your site, affecting your reputation. Regular oversight isn't optional—it's essential.

Suggested oversight schedule:

1. **Daily:** 2-minute dashboard check
2. **Weekly:** 15-minute content review (all published posts)
3. **Monthly:** 1-hour comprehensive quality audit
4. **Quarterly:** Full strategy and performance review

# **Architecture Diagram**

The following ASCII diagram illustrates the complete system architecture:

```
┌─────────────────────────────────────────────────────────────────┐
│                    SEO CONTENT AI EMPLOYEE                      │
│                      SYSTEM ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SOURCES                           │
├─────────────────┬─────────────────┬─────────────────┬───────────┤
│  Google Search  │   Ahrefs/       │   WordPress    │  Google   │
│    Console      │   SEMrush       │     CMS        │ Analytics │
└────────┬────────┴────────┬────────┴─────────┬──────┴─────┬─────┘
         │                 │                  │            │
         ▼                 ▼                  ▼            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER                             │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │ GSC Watcher  │ │Keyword Watcher│ │File Watcher │            │
│  │  (Python)    │ │   (Python)    │ │  (Python)   │            │
│  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘            │
└─────────┼────────────────┼────────────────┼────────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Local)                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ /Content_Ideas/ │ /Content_Briefs/ │ /Drafts/ │ /Done/   │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ Dashboard.md    │ Content_Handbook.md │ Content_Strategy.md│  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ /Pending_Approval/  │  /Approved/  │  /Rejected/         │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REASONING LAYER                              │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                      qwen CODE                          │ │
│  │   Read → Think → Plan → Write → Request Approval          │ │
│  └───────────────────────────────────────────────────────────┘ │
└────────────────────────────────┬────────────────────────────────┘
                                 │
              ┌──────────────────┴───────────────────┐
              ▼                                      ▼
┌────────────────────────────┐    ┌────────────────────────────────┐
│    HUMAN-IN-THE-LOOP       │    │         ACTION LAYER           │
│  ┌──────────────────────┐  │    │  ┌─────────────────────────┐   │
│  │ Review Content Files │──┼───▶│  │    MCP SERVERS          │   │
│  │ Move to /Approved    │  │    │  │  ┌────────┐ ┌────────┐  │   │
│  └──────────────────────┘  │    │  │  │WordPress│ │Analytics│  │   │
│                            │    │  │  │  MCP   │ │  MCP   │  │   │
└────────────────────────────┘    │  │  └───┬────┘ └───┬────┘  │   │
                                  │  └─────┼──────────┼────────┘   │
                                  └────────┼──────────┼────────────┘
                                           │          │
                                           ▼          ▼
                                  ┌────────────────────────────────┐
                                  │     EXTERNAL ACTIONS           │
                                  │  Publish Post │ Fetch Metrics  │
                                  │  Update Post  │ Run SEO Audit  │
                                  └────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Orchestrator.py (Master Process)             │ │
│  │   Scheduling │ Folder Watching │ Process Management       │ │
│  └───────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Watchdog.py (Health Monitor)                 │ │
│  │   Restart Failed Processes │ Alert on Errors              │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

**Core Strengths:**

**Local-First:** Privacy-centric architecture using Obsidian.

**HITL Safety:** Sophisticated file-based approval system prevents AI publishing accidents.

**SEO-Focused:** Built specifically for content creation workflows with GSC, Ahrefs, and WordPress integrations.

# **Note for Developers: Why "Watchers" Need Process Management**

In the proposed architecture, your "Watchers" (GSC, Keyword listeners) are essentially **daemon processes**. They are designed to run indefinitely to poll for events.

However, standard Python scripts invoked via terminal (e.g., `python watcher.py`) are fragile:

* They terminate if the TTY/SSH session closes.
* They crash on unhandled exceptions (e.g., transient API timeouts).
* They do not auto-recover after a system reboot.

**"Process Management"** solves this by wrapping your scripts in a supervisor that ensures state persistence.

## **The Problem: Script Fragility**

If you run `python search_console_watcher.py` and your internet blips for 5 seconds, the script throws an exception and exits. Your SEO employee is now "dead" until you manually restart it.

## **The Solution: A Process Manager (PM)**

A PM (like **PM2**, **supervisord**, or **Systemd**) acts as a watchdog. It daemonizes your script and monitors its PID.

* **Auto-Restart:** If the process exits with a non-zero code (crash), the PM immediately restarts it.
* **Startup Persistence:** It hooks into the OS init system (e.g., systemd on Linux) to launch the script on boot.
* **Logging:** It captures stdout/stderr to log files, which is critical for debugging silent failures over long periods.

Quick Recommendation:
For this hackathon, PM2 is often the easiest developer-friendly tool (originally for Node, but handles Python perfectly):

```bash
# Install PM2
npm install -g pm2

# Start your watcher and keep it alive forever
pm2 start search_console_watcher.py --interpreter python3

# Freeze this list to start on reboot
pm2 save
pm2 startup
```

Alternatively, the hackathon document suggests writing a custom Python "Watchdog" script that loops and checks PIDs, effectively building a primitive process manager yourself.

# **Next Steps**

Once you have built this local SEO Content Employee, you can:

1. **Scale to Multiple Sites:** Run parallel instances for different websites/niches
2. **Add More Integrations:** Connect to SurferSEO, Clearscope, or Frase for content optimization
3. **Build a Team:** Create specialized agents for research, writing, and optimization
4. **Cloud Deployment:** Move to always-on cloud infrastructure for 24/7 operation

**Good luck with your SEO Content Writing Employee Hackathon!**
