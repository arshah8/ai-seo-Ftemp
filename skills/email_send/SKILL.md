# Email Sending Skill for SEO Content Writing Employee

## 🎯 Purpose

Send emails via Gmail API to deliver completed content, notifications, and reports.

## 📥 Input

- `to`: Recipient email address
- `subject`: Email subject
- `body`: Email content (markdown or HTML)
- `attachments`: Optional file paths to attach

## 📤 Output

- Email sent confirmation
- Message ID
- Timestamp

## 🔐 Required Setup

### Gmail API Scopes Needed

Update your Gmail credentials to include sending scope:

```python
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',  # Read emails
    'https://www.googleapis.com/auth/gmail.send'       # Send emails
]
```

### Re-authenticate with New Scopes

```bash
# Delete old token
rm token.json

# Re-authenticate with send scope
python auth_gmail.py
```

## 💡 Usage

### Command Line
```bash
python skills/email_send/skill.py \
  --vault /path/to/vault \
  --to "user@example.com" \
  --subject "Content Complete" \
  --body-file "Email_Outbound/email.md"
```

### Python API
```python
from skills.skill_loader import SkillExecutor

executor = SkillExecutor(vault_path)
result = executor.execute('email_send', {
    'to': 'user@example.com',
    'subject': 'Content Ready',
    'body': 'Email content here',
    'attachments': ['path/to/file.pdf']
})
```

### Workflow Integration

Automatically send when content is approved:
```
Content Approved → Email Skill → Send to User
```

---

**Version:** 1.0.0  
**Created:** 2026-01-14
