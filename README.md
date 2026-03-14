# SEO Content Writing Employee

Your autonomous SEO content creation employee powered by qwen Code and Obsidian.

## 🚀 Quick Start

### Prerequisites

Ensure you have installed:
- ✅ Obsidian
- ✅ Python 3.9+
- ✅ Node.js
- ✅ qwen Code (`npm install -g @anthropic/qwen-code`)

### Setup Steps

#### 1. Activate Python Environment

```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
```

#### 2. Add Gmail Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download the JSON file
6. Save as `gmail-credentials.json` in the project root

```bash
# Your credentials file should be at:
# /Users/arshah/Documents/GitHub/ai-seo-fte/gmail-credentials.json
```

#### 3. Configure Environment Variables

Edit the `.env` file with your paths:

```bash
VAULT_PATH=/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault
GMAIL_CREDENTIALS_PATH=/Users/arshah/Documents/GitHub/ai-seo-fte/gmail-credentials.json
```

#### 4. Open Vault in Obsidian

Open Obsidian and select the vault folder:
```
/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault
```

#### 5. Start the Watchers

In separate terminal windows, run:

**Terminal 1 - File System Watcher:**
```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python src/filesystem_watcher.py
```

**Terminal 2 - Orchestrator:**
```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python src/orchestrator.py
```

**Terminal 3 - Gmail Watcher (Optional):**
```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python src/gmail_watcher.py
```

## 📁 Project Structure

```
ai-seo-fte/
├── SEO_Employee_Vault/       # Obsidian vault
│   ├── Dashboard.md          # Main dashboard
│   ├── Content_Handbook.md   # Content guidelines
│   ├── Content_Strategy.md   # Q1 2026 strategy
│   ├── Content_Ideas/        # New content opportunities
│   ├── Content_Briefs/       # Research and outlines
│   ├── Drafts/               # In-progress content
│   ├── Pending_Approval/     # Awaiting review
│   ├── Approved/             # Ready to publish
│   ├── Published/            # Live content
│   └── Done/                 # Completed tasks
├── src/                      # Python scripts
│   ├── base_watcher.py
│   ├── gmail_watcher.py
│   ├── filesystem_watcher.py
│   └── orchestrator.py
├── .env                      # Environment variables
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🎯 How It Works

### 1. Watchers Monitor for Opportunities

- **File System Watcher**: Monitors `/Inbox` folder for new topic files
- **Gmail Watcher**: Monitors Gmail for content-related emails
- **Search Console Watcher** (coming soon): Monitors ranking opportunities

### 2. Orchestrator Processes Ideas

When a new content idea is detected:
1. Orchestrator reads the idea from `/Content_Ideas`
2. Triggers qwen Code to analyze and create a brief
3. qwen Code creates content brief in `/Content_Briefs`
4. Dashboard is updated with activity

### 3. Content Creation Workflow

```
Content Idea → Content Brief → Draft → Approval → Publish
```

### 4. Human-in-the-Loop

All content requires approval before publishing:
- Content in `/Pending_Approval` needs your review
- Move to `/Approved` to publish
- Move to `/Rejected` with comments for changes

## 🧪 Testing the System

### Test with File Drop

1. Create a new file in the Inbox folder:

```bash
echo "Write an article about AI SEO tools in 2026" > "/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault/Inbox/test_topic.txt"
```

2. The File System Watcher should detect it
3. An action file will be created in `/Content_Ideas`
4. The Orchestrator will trigger qwen Code to process it

### Test with qwen Code Manually

Open qwen Code in the vault directory:

```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault
qwen
```

Then ask:
```
Read the Content_Handbook.md and Content_Strategy.md. Then check the /Content_Ideas folder for any pending items and process them.
```

## 🔧 Troubleshooting

### qwen Code Not Found

```bash
npm install -g @anthropic/qwen-code
```

### Gmail Authentication Error

1. Make sure `gmail-credentials.json` exists
2. Delete `token.json` if it exists
3. Run the Gmail watcher again to re-authenticate

### Watcher Not Detecting Files

1. Check that the file has a `.txt` or `.md` extension
2. Ensure the file is in the `/Inbox` folder
3. Check the watcher logs for errors

### Orchestrator Not Processing

1. Check that qwen Code is installed
2. Verify the vault path in `.env` is correct
3. Check `orchestrator.log` for errors

## 📊 Next Steps

### Phase 1 (Current)
- ✅ Basic vault structure
- ✅ File system watcher
- ✅ Gmail watcher
- ✅ Orchestrator
- ⏳ qwen Code integration

### Phase 2 (Coming Soon)
- [ ] Google Search Console integration
- [ ] WordPress MCP for publishing
- [ ] Google Analytics integration
- [ ] Weekly content briefings

### Phase 3 (Advanced)
- [ ] Ahrefs/SEMrush integration
- [ ] Cloud deployment
- [ ] Multi-agent collaboration

## 📝 Important Files

- **Dashboard.md**: Your main view into the AI employee
- **Content_Handbook.md**: Rules and guidelines for content
- **Content_Strategy.md**: Q1 2026 content strategy
- **.env**: Your configuration (never commit!)

## 🆘 Getting Help

1. Check the logs: `orchestrator.log`, `watcher.log`
2. Review the Dashboard.md for status
3. Run watchers with `--debug` flag for verbose output

## 📚 Resources

- [qwen Code Documentation](https://qwen.com/product/qwen-code)
- [Obsidian Help](https://help.obsidian.md/)
- [Gmail API Setup](https://developers.google.com/gmail/api/quickstart/python)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Version:** 0.1.0  
**Created:** 2026-01-14  
**Last Updated:** 2026-01-14
