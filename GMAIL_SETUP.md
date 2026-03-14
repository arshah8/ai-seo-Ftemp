# Gmail API Setup Guide

## Step-by-Step Instructions

### 1. Go to Google Cloud Console
Open: https://console.cloud.google.com/

### 2. Create a New Project
1. Click the project dropdown at the top of the page
2. Click "NEW PROJECT"
3. Project name: `SEO Content Employee`
4. Click "CREATE"

### 3. Enable Gmail API
1. In the navigation menu, go to: **APIs & Services** → **Library**
2. Search for "Gmail API"
3. Click on "Gmail API"
4. Click **ENABLE**

### 4. Create OAuth Credentials
1. Go to: **APIs & Services** → **Credentials**
2. Click **+ CREATE CREDENTIALS** at the top
3. Select **OAuth client ID**

   *If you see a prompt about "OAuth consent screen":*
   - Click "CONFIGURE CONSENT SCREEN"
   - Select **External** user type
   - Click "CREATE"
   - App name: `SEO Content Employee`
   - User support email: Your email
   - Developer contact: Your email
   - Click "SAVE AND CONTINUE"
   - Skip "Scopes" (click SAVE AND CONTINUE)
   - Skip "Test users" (click SAVE AND CONTINUE)

4. Now create the OAuth client ID:
   - Application type: **Desktop app**
   - Name: `SEO Employee Gmail`
   - Click **CREATE**

### 5. Download Credentials
1. A popup will appear with your Client ID and Secret
2. Click **DOWNLOAD JSON**
3. Save the file as: `gmail-credentials.json`
4. Move it to: `/Users/arshah/Documents/GitHub/ai-seo-fte/gmail-credentials.json`

### 6. Run Authentication
```bash
cd /Users/arshah/Documents/GitHub/ai-seo-fte
source venv/bin/activate
python auth_gmail.py
```

A browser window will open:
1. Sign in with your Google account
2. Click "Continue" (you may see "Google hasn't verified this app" - that's OK, it's your app)
3. Grant the permissions
4. You'll see "Authentication successful!"

### 7. Test Gmail Watcher
```bash
python src/gmail_watcher.py
```

You should see:
- "Starting GmailWatcher"
- "Successfully authenticated with Gmail API"
- "Gmail Watcher is running..."

---

## Troubleshooting

### Error: "gmail-credentials.json not found"
Make sure the file is in the correct location:
```bash
ls -la /Users/arshah/Documents/GitHub/ai-seo-fte/gmail-credentials.json
```

### Error: "Gmail API not enabled"
Go back to Google Cloud Console and make sure you enabled the Gmail API (Step 3)

### Error: "Token expired"
Delete the token file and re-authenticate:
```bash
rm token.json
python auth_gmail.py
```

### Error: "Redirect URI mismatch"
Make sure you selected "Desktop app" when creating OAuth credentials (not "Web application")

---

## Testing Gmail Integration

After setup, send yourself a test email with one of these subjects:
- "Guest post opportunity"
- "Interview request"
- "Content idea: SEO trends 2026"
- "Topic suggestion: AI in SEO"

The Gmail Watcher will detect it and create a content idea file!

---

**Next:** After Gmail is set up, we'll test the complete workflow where you send an email and qwen Code processes it automatically.
