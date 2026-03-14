# 📧 How to Send Content Requests via Email

## ❗ Important: Which Email Address to Use

The Gmail Watcher checks **YOUR authenticated Gmail account** for incoming emails.

### ✅ Correct Way:

Send email TO: **The Gmail account you authenticated with OAuth**

This is the same Gmail account where you granted permissions when you ran:
```bash
python auth_gmail_send.py
```

### ❌ Wrong Way:

Sending to random addresses like `developmentemail76@gmail.com` won't work unless:
- That account has Gmail API enabled
- You've authenticated that specific account
- The watcher is configured to check that account

---

## 🔍 How to Find Your Authenticated Gmail

Run this command:

```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python -c "
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from pathlib import Path

creds = Credentials.from_authorized_user_file(Path('token.json'))
service = build('gmail', 'v1', credentials=creds)
profile = service.users().getProfile().execute()
print(f'Authenticated Gmail: {profile[\"emailAddress\"]}')
"
```

**Send content requests to THIS email address!**

---

## 📧 How to Send Content Requests

### Step 1: Find Your Authenticated Email

Run the command above to see which Gmail is authenticated.

### Step 2: Send Email

From any email account, send to your authenticated Gmail:

**To:** your-authenticated-gmail@gmail.com  
**Subject:** Write an article about AI SEO tools  
**Body:**
```
Please create a comprehensive guide about AI SEO tools for 2026.

Requirements:
- Target keyword: "best AI SEO tools 2026"
- Word count: 2,500-3,000 words
- Include tool comparisons and pricing
```

### Step 3: Wait for Processing

The Gmail Watcher checks every 5 minutes:
1. Detects your email
2. Creates file in `Content_Ideas/`
3. Orchestrator processes it
4. Content is created!

---

## 🎯 Example Email Requests

### Example 1: Keyword Research

**To:** your-gmail@gmail.com  
**Subject:** Keyword research for "local SEO tips 2026"  
**Body:**
```
I need comprehensive keyword research for "local SEO tips 2026".

Please find:
- Related keywords with search volume
- Keyword difficulty scores
- Quick win opportunities (KD < 30)
- Content recommendations
```

### Example 2: Content Writing

**To:** your-gmail@gmail.com  
**Subject:** Write an article about technical SEO checklist  
**Body:**
```
Please write a comprehensive technical SEO checklist for 2026.

Include:
- Site speed optimization
- Mobile-friendliness
- Schema markup
- Core Web Vitals
- Crawlability

Target: 2,000-2,500 words
```

### Example 3: Content Optimization

**To:** your-gmail@gmail.com  
**Subject:** Optimize my content about on-page SEO  
**Body:**
```
I have an article about on-page SEO that needs optimization.

Please analyze and provide:
- SEO audit score
- Title and meta description improvements
- Header structure recommendations
- Keyword placement suggestions
```

---

## ⚙️ How Gmail Watcher Works

```
Your Gmail Inbox
    ↓
Gmail Watcher (checks every 5 min)
    ↓
Detects content-related keywords in subject/body
    ↓
Creates file in Content_Ideas/
    ↓
Orchestrator picks it up
    ↓
Processes with appropriate skill
    ↓
Content created!
```

---

## 🔧 Troubleshooting

### Email Not Being Detected

**Check:**
1. Are you sending to the CORRECT Gmail address?
   - The one you authenticated with OAuth
   - NOT developmentemail76@gmail.com (unless that's your authenticated account)

2. Is Gmail Watcher running?
   ```bash
   python src/gmail_watcher.py
   ```

3. Is the email unread?
   - Watcher only checks unread emails
   - Mark as unread if needed

4. Does email have content-related keywords?
   - Subject should include: content, article, write, SEO, keyword, etc.

### Want to Use developmentemail76@gmail.com?

To use a different Gmail account:

1. **Authenticate that account:**
   ```bash
   # Delete current token
   rm token.json
   
   # Re-authenticate with developmentemail76@gmail.com
   python auth_gmail_send.py
   ```

2. **Send emails to developmentemail76@gmail.com**

3. **Watcher will now check that account**

---

## 📊 Current Setup

**Authenticated Account:** Check with command above  
**Watcher Status:** Needs to be running  
**Check Interval:** Every 5 minutes

---

## 🎯 Quick Test

1. **Find your authenticated Gmail** (run command above)

2. **Send test email** to that address:
   - Subject: `Test content request: Write about AI`
   - Body: `Please create content about AI tools`

3. **Run watcher:**
   ```bash
   python src/gmail_watcher.py
   ```

4. **Check Content_Ideas/ folder** in Obsidian

5. **You should see a new file created!**

---

## 💡 Pro Tips

1. **Use clear subjects:**
   - ✅ "Write an article about SEO"
   - ✅ "Content request: AI tools guide"
   - ❌ "Quick question"

2. **Include keywords:**
   - content, article, blog, write, SEO, keyword, guide, tutorial

3. **Keep it simple:**
   - Watcher extracts topic from subject
   - Details in body are optional

4. **Run watcher in background:**
   ```bash
   # Use a terminal multiplexer like tmux or screen
   # Or run orchestrator which includes watcher functionality
   ```

---

**Remember:** The Gmail Watcher checks YOUR authenticated Gmail account, not arbitrary email addresses!
