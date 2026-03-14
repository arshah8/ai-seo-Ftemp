# 🎯 SIMPLE FLOW - How It Works

## 📧 STEP 1: Send Email

**To:** developmentemail76@gmail.com  
**Subject:** Write an article about [your topic]  

### Example Email:
```
To: developmentemail76@gmail.com
Subject: Write an article about AI SEO tools

Please create a comprehensive guide about AI SEO tools for 2026.

Requirements:
- Target keyword: "best AI SEO tools 2026"
- Word count: 2,500-3,000 words
- Include: Tool comparisons, pricing, features
```

---

## ⏱️ STEP 2: Wait 1-2 Minutes

The system checks every 30 seconds:

1. **Gmail Watcher** → Detects your email (30 sec)
2. **Creates file** → Content_Ideas/ folder
3. **Orchestrator** → Detects new file (30 sec)
4. **Runs qwen Code** → Creates content (1-2 min)

---

## 📂 STEP 3: Check Obsidian

Open Obsidian → Navigate to:
```
SEO_Employee_Vault → Content_Ideas/
```

You'll see a new file like:
```
GMAIL_20260314_123456_Write_an_article_about_AI_SEO_tools.md
```

---

## ✨ STEP 4: Content Gets Created

The system automatically:
1. Reads your email request
2. Runs keyword research
3. Creates content brief
4. Writes full article
5. Sends completion email back to you!

---

## 🔄 CONTINUOUS OPERATION

All services run 24/7 in background:

- ✅ Gmail Watcher: Checking every 30 seconds
- ✅ Orchestrator: Processing every 30 seconds
- ✅ Auto-restart if crashed
- ✅ Logs everything

---

## 📊 MONITORING

### Check if services are running:
```bash
pgrep -f gmail_email_processor.py && echo "✅ Gmail Watcher Running"
pgrep -f orchestrator.py && echo "✅ Orchestrator Running"
```

### View logs (real-time):
```bash
# In separate terminals:
tail -f logs/gmail_watcher.log
tail -f logs/orchestrator.log
```

### Restart if needed:
```bash
./start_247_system.sh
```

---

## 🎯 TEST IT NOW!

1. **Send email** to developmentemail76@gmail.com
2. **Subject:** Write an article about test content
3. **Wait 2 minutes**
4. **Check Obsidian** → Content_Ideas/ folder
5. **See the magic!** ✨

---

## 🛑 STOP SERVICES

```bash
pkill -f gmail_email_processor.py
pkill -f orchestrator.py
```

---

**System Status:** ✅ ONLINE 24/7  
**Email:** developmentemail76@gmail.com  
**Response Time:** 1-2 minutes  
**Status:** READY TO USE!
