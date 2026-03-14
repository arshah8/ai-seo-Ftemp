# 📧 Email Sending Setup Guide

## ❓ Why Didn't I Receive an Email?

Good question! The reason is simple: **The system was only configured to READ emails, not SEND them.**

When we set up Gmail integration initially, we only requested **readonly** permission:
```python
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']  # Read only
```

To send emails, we need to add the **send** permission and re-authenticate.

---

## 🔧 How to Enable Email Sending

### Step 1: Re-authenticate with Send Permissions

Run this script to update your Gmail permissions:

```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python auth_gmail_send.py
```

**What this does:**
- Deletes your old readonly token
- Opens browser for authentication
- Requests both READ and SEND permissions
- Saves new token with full permissions

**Important:** When you see "App not verified" warning:
- This is normal for personal apps
- Click "Advanced" → "Go to ... (unsafe)"
- It's your own app, so it's safe

### Step 2: Test Email Sending

Test with a simple email:

```bash
python skills/email_send/skill.py \
  --vault SEO_Employee_Vault \
  --to YOUR_EMAIL@gmail.com \
  --subject "Test Email" \
  --body "This is a test from SEO Content Writing Employee" \
  --test
```

The `--test` flag shows what would be sent without actually sending.

### Step 3: Send the Content Completion Email

Now send the actual content notification:

```bash
python skills/email_send/skill.py \
  --vault SEO_Employee_Vault \
  --to YOUR_EMAIL@gmail.com \
  --subject "✅ Content Complete: Best AI SEO Tools 2026" \
  --body-file "Email_Outbound/CONTENT_COMPLETE_ai_seo_tools_guide.md"
```

Replace `YOUR_EMAIL@gmail.com` with your actual Gmail address.

---

## 📋 What Was Created (But Not Sent)

The email content was created and is waiting in your vault:

**File:** `SEO_Employee_Vault/Email_Outbound/CONTENT_COMPLETE_ai_seo_tools_guide.md`

This contains the complete email that I prepared earlier, including:
- Content summary
- Links to all created files
- Review instructions
- Performance predictions
- Next steps

You can read this file directly in Obsidian or your file editor.

---

## 🎯 Complete Email Workflow

Once email sending is enabled, the workflow becomes:

```
1. Content Request (Email/File Drop)
   ↓
2. Keyword Research (Skill)
   ↓
3. Content Writing (Skill)
   ↓
4. Approval Request Created
   ↓
5. You Approve (Move to /Approved/)
   ↓
6. Content Published (WordPress MCP)
   ↓
7. Email Sent to You (Email Send Skill) ⭐ NEW
   ↓
8. Social Posts Created (Optional)
```

---

## 🔐 Security Notes

### What Permissions Are Needed?

| Permission | Why Needed | Risk Level |
|------------|-----------|------------|
| `gmail.readonly` | Read content requests | Low |
| `gmail.send` | Send completion notifications | Low |

### Is This Safe?

✅ **Yes**, because:
- It's your own Google account
- You control the credentials
- All emails are sent from YOUR account
- You can revoke access anytime

⚠️ **Best Practices:**
- Never share your `gmail-credentials.json`
- Never commit `token.json` to git
- Review emails before sending (use approval workflow)
- Use a dedicated email for automation if concerned

---

## 🧪 Testing Email Sending

### Test 1: Simple Test
```bash
python skills/email_send/skill.py \
  --vault SEO_Employee_Vault \
  --to YOUR_EMAIL@gmail.com \
  --subject "Test 1" \
  --body "Hello from SEO Employee!" \
  --test
```

### Test 2: Actual Send
```bash
python skills/email_send/skill.py \
  --vault SEO_Employee_Vault \
  --to YOUR_EMAIL@gmail.com \
  --subject "Test 2 - Real Email" \
  --body "This is a real test email"
```

### Test 3: Send File Content
```bash
python skills/email_send/skill.py \
  --vault SEO_Employee_Vault \
  --to YOUR_EMAIL@gmail.com \
  --subject "Content Ready" \
  --body-file "Email_Outbound/CONTENT_COMPLETE_ai_seo_tools_guide.md"
```

---

## 📊 Email Sending Logs

After sending, check the logs:

```bash
# View today's email log
cat SEO_Employee_Vault/Logs/email_sent_2026-03-14.md

# View all email activity
ls -la SEO_Employee_Vault/Logs/
```

---

## 🎯 Quick Start (TL;DR)

**To actually receive the content email:**

1. **Re-authenticate:**
   ```bash
   python auth_gmail_send.py
   ```

2. **Send the email:**
   ```bash
   python skills/email_send/skill.py \
     --vault SEO_Employee_Vault \
     --to YOUR_EMAIL@gmail.com \
     --subject "Content Complete: Best AI SEO Tools 2026" \
     --body-file "Email_Outbound/CONTENT_COMPLETE_ai_seo_tools_guide.md"
   ```

3. **Check your Gmail** - You should receive the email within 30 seconds!

---

## 📁 Files Created for Email Sending

| File | Purpose |
|------|---------|
| `skills/email_send/SKILL.md` | Email skill documentation |
| `skills/email_send/skill.py` | Email sending implementation |
| `auth_gmail_send.py` | Re-authentication script |
| `Email_Outbound/CONTENT_COMPLETE_...md` | Prepared email content |

---

## ❓ FAQ

### Q: Will this send emails automatically?
**A:** No, not without approval. The workflow requires your approval before sending any emails.

### Q: Can I review emails before they're sent?
**A:** Yes! Emails are created as drafts first. You can review in `/Email_Outbound/` before sending.

### Q: Can I disable email sending?
**A:** Yes, just don't run the `auth_gmail_send.py` script. The system works fine without email sending.

### Q: What if I get an error?
**A:** Check:
- Gmail API is enabled in Google Cloud Console
- Credentials file exists and is valid
- Token file was created successfully
- Your Gmail account allows app access

### Q: Can it send attachments?
**A:** Yes! Use `--attachments file1.pdf file2.md` to attach files.

---

## 🎉 Next Steps

1. **Re-authenticate** with send permissions
2. **Test email sending** with a simple message
3. **Send the content completion email**
4. **Set up automatic notifications** for future content

---

**Need Help?** Check:
- `GMAIL_SETUP.md` - Original Gmail setup
- `skills/README.md` - Skills documentation
- `skills/email_send/SKILL.md` - Email skill details
