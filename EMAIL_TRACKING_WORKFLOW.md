# 📧 Email Tracking System

## 🎯 How It Works Now

### WITH GMAIL ID TRACKING:

```
1. Email arrives at developmentemail76@gmail.com
   ↓
2. Gmail Watcher detects (checks Gmail API)
   ↓
3. Saves Gmail ID to tracking file
   ↓
4. Creates plain text in Inbox/
   ↓
5. Creates markdown in Content_Ideas/
   ↓
6. Orchestrator processes
   ↓
7. qwen Code writes content → Drafts/
   ↓
8. Automatically sends email → arshahdev08@gmail.com
   ↓
9. Moves to Published/ with status "DONE"
   ↓
10. Gmail ID marked as "processed" (won't process again!)
```

---

## 📁 FOLDER PURPOSES

### 📥 Inbox/
- **What:** Plain text copies of emails from Gmail
- **Format:** `.txt` files
- **Status:** Raw emails, just downloaded
- **Action:** Auto-created by Gmail Watcher

### 💡 Content_Ideas/
- **What:** Markdown files ready for processing
- **Format:** `.md` files with frontmatter
- **Status:** Waiting to be processed OR being processed
- **Action:** Orchestrator picks these up

### ✏️ Drafts/
- **What:** Content being written by qwen Code
- **Format:** `.md` files with full content
- **Status:** Content generation in progress
- **Action:** qwen Code writes here

### ⏳ Approved/ (OPTIONAL)
- **What:** Files ready for email sending
- **Format:** `.md` files
- **Status:** Ready to email (manual approval)
- **Action:** Orchestrator sends email automatically

### ✅ Published/
- **What:** Completed & emailed content
- **Format:** `.md` files
- **Status:** DONE - Email sent to you
- **Action:** Nothing (final state)

### ✅ Done/
- **What:** Processed email requests
- **Format:** `.md` files
- **Status:** COMPLETE
- **Action:** Archive

---

## 🆕 NEW: GMAIL ID TRACKING

### Tracking File: `.email_tracking.json`

```json
{
  "19ce9137dca48a4e": {
    "subject": "content writing",
    "received": "2026-03-14T02:21:22",
    "status": "published",
    "content_file": "DRAFT_20260314_024803_contnet_writing.md",
    "email_sent": true,
    "email_sent_at": "2026-03-14T03:21:37"
  },
  "19ce9070f2c5baf2": {
    "subject": "contnet writing",
    "received": "2026-03-14T02:07:48",
    "status": "published",
    "content_file": "DRAFT_20260314_024803_contnet_writing.md",
    "email_sent": true,
    "email_sent_at": "2026-03-14T03:13:11"
  }
}
```

### Status Values:
- `pending` - Just received, not processed yet
- `processing` - qwen Code is writing content
- `draft` - Content written, in Drafts folder
- `approved` - Moved to Approved (ready to email)
- `published` - Email sent, in Published folder ✅
- `done` - Complete, moved to Done folder

---

## 🔄 IMPROVED WORKFLOW

```
Email Received (Gmail API)
  ↓
Check if Gmail ID already tracked
  ↓
If NEW: Process it
If EXISTS: Skip (already processed!)
  ↓
Save to Inbox/ + Content_Ideas/
  ↓
Mark status: "pending"
  ↓
Orchestrator detects
  ↓
Mark status: "processing"
  ↓
qwen Code writes
  ↓
Mark status: "draft"
  ↓
Auto-send email
  ↓
Mark status: "published"
  ↓
Move to Published/
  ↓
Mark status: "done"
  ↓
Move to Done/
```

---

## ✅ BENEFITS

1. ✅ **No Duplicates** - Same email won't be processed twice
2. ✅ **Status Tracking** - Know exactly where each email is
3. ✅ **Email ID Tracking** - Track by Gmail message ID
4. ✅ **Clean Folders** - Files move through workflow
5. ✅ **Audit Trail** - Complete history of what happened

---

**This makes the system production-ready with proper tracking!**
