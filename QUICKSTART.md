# 🚀 Quick Start Guide - SEO Content Writing Employee

## ✅ Setup Complete!

Your SEO Content Writing Employee has been successfully set up. Here's what's ready:

### 📁 Created Structure
```
SEO_Employee_Vault/
├── Dashboard.md              ← Open this in Obsidian
├── Content_Handbook.md       ← Content creation rules
├── Content_Strategy.md       ← Q1 2026 strategy
├── Content_Ideas/            ← New content opportunities (2 files ready!)
├── Content_Briefs/           ← Research and outlines
├── Drafts/                   ← In-progress content
├── Pending_Approval/         ← Awaiting your review
├── Approved/                 ← Ready to publish
├── Published/                ← Live content
└── Done/                     ← Completed tasks
```

### 🐍 Python Environment
- ✅ Virtual environment created
- ✅ All dependencies installed
- ✅ Watchers and orchestrator ready

### 🔧 Tools Installed
- ✅ qwen Code v0.12.3
- ✅ Python 3.9+
- ✅ Obsidian vault configured

---

## 📋 Next Steps

### Step 1: Open Vault in Obsidian

1. Open Obsidian
2. Click "Open folder as vault"
3. Select: `/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault`
4. Open `Dashboard.md` to see your main control panel

### Step 2: Test the Workflow

**Option A: Manual Processing (Recommended for first test)**

1. In Obsidian, navigate to `/Content_Ideas/` folder
2. Open one of the test files:
   - `TOPIC_20260314_012455_keyword_research_topic.md`
   - `TOPIC_20260314_012455_test_topic_20260314_012353.md`
3. Read the topic idea
4. Open qwen Code in the vault directory:
   ```bash
   cd /Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault
   qwen
   ```
5. Ask qwen Code:
   ```
   Read the Content_Handbook.md and Content_Strategy.md to understand our guidelines.
   Then process the content idea in [filename.md] and create a content brief.
   ```

**Option B: Automated Processing**

Run the orchestrator to automatically process content ideas:

```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python src/orchestrator.py
```

This will:
- Detect files in `/Content_Ideas`
- Trigger qwen Code to create content briefs
- Update the Dashboard
- Move processed files to `/Done`

### Step 3: Set Up Gmail Integration (Optional)

To enable Gmail monitoring for content opportunities:

1. **Get Gmail API Credentials:**
   - Go to https://console.cloud.google.com/
   - Create a new project
   - Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop app)
   - Download JSON file

2. **Save credentials:**
   ```bash
   # Save as: /Users/arshah/Documents/GitHub/ai-seo-fte/gmail-credentials.json
   ```

3. **Run authentication:**
   ```bash
   cd /Users/arshah/Documents/GitHub/ai-seo-fte
   source venv/bin/activate
   python auth_gmail.py
   ```

4. **Follow browser prompts** to grant permissions

5. **Start Gmail Watcher:**
   ```bash
   python src/gmail_watcher.py
   ```

### Step 4: Start the Full System

For full automation, run these in separate terminal windows:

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

**Terminal 3 - Gmail Watcher (if configured):**
```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python src/gmail_watcher.py
```

---

## 🎯 How to Use Daily

### Adding Content Ideas

**Method 1: Drop a file**
```bash
echo "Write about AI impact on SEO in 2026" > SEO_Employee_Vault/Inbox/ai_seo_topic.txt
```
The File System Watcher will automatically create an action file.

**Method 2: Create markdown directly**
Create a new file in `/Content_Ideas/` with your topic.

### Processing Content

The Orchestrator automatically:
1. Detects new files in `/Content_Ideas`
2. Triggers qwen Code to analyze and create briefs
3. Moves processed files to `/Done`
4. Updates Dashboard

### Reviewing Content

When content is ready:
1. Check `/Pending_Approval/` folder
2. Review the content
3. **Approve:** Move to `/Approved/`
4. **Reject:** Move to `/Rejected/` with comments

---

## 🔧 Troubleshooting

### qwen Code Not Found
```bash
npm install -g @anthropic/qwen-code
```

### Python Import Errors
```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
pip install -r requirements.txt
```

### Watcher Not Detecting Files
- Ensure file has `.txt` or `.md` extension
- Place in `/Inbox/` folder (not subfolders)
- Check watcher logs for errors

### Gmail Authentication Failed
- Delete `token.json` and re-run `python auth_gmail.py`
- Verify Gmail API is enabled in Google Cloud Console
- Check credentials JSON is valid

---

## 📚 Documentation

- **README.md** - Full project documentation
- **Dashboard.md** - Your main control panel
- **Content_Handbook.md** - Content creation guidelines
- **Content_Strategy.md** - Q1 2026 strategy

---

## 🎉 You're Ready!

Your SEO Content Writing Employee is set up and ready to create amazing content.

**Start by:**
1. Opening the vault in Obsidian
2. Reviewing the test content ideas
3. Running the orchestrator to process them
4. Watching your content pipeline come to life!

---

**Need Help?**
- Check logs: `orchestrator.log`, `watcher.log`
- Review Dashboard.md for status updates
- Run test script: `./test_workflow.sh`

**Version:** 0.1.0  
**Created:** 2026-01-14  
**Status:** ✅ Ready for Use
