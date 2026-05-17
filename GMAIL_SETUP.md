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
   - **Scopes:** Add these Gmail scopes (Edit app → Scopes → Add):
     - `https://www.googleapis.com/auth/gmail.readonly`
     - `https://www.googleapis.com/auth/gmail.send`
   - Click "SAVE AND CONTINUE"
   - **Test users (REQUIRED):** Click **+ ADD USERS** and add:
     - `app.reorank@gmail.com` (inbox account — must sign in with this)
     - Any other emails you use to send test requests
   - Click "SAVE AND CONTINUE"

4. Now create the OAuth client ID:
   - Application type: **Desktop app** (NOT Web application)
   - Name: `ReoRank SEO Agent`
   - Click **CREATE**
   - **Note:** Desktop apps do NOT use "Authorised JavaScript origins". If you see that field, you picked the wrong client type.

### 5. Download Credentials
1. A popup will appear with your Client ID and Secret
2. Click **DOWNLOAD JSON**
3. Save the file as: `gmail-credentials.json`
4. Move it to: `/Users/arshah/Documents/GitHub/ai-seo-fte/gmail-credentials.json`

### 6. Run Authentication
```bash
cd ai-seo-Ftemp
source venv/bin/activate
rm -f token.json
python auth_gmail_send.py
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

### Error: redirect_uri_mismatch
- Use **Desktop app** OAuth client (not Web).
- If stuck on Web client, add redirect URIs: `http://localhost:8080/` and `http://127.0.0.1:8080/`
- Re-run `python auth_gmail_send.py` (fixed port 8080).

### Error 403: access_denied — "app has not completed Google verification"

Your OAuth app (e.g. "AI writer") is in **Testing** mode. Only **Test users** may sign in.

1. [Google Cloud Console](https://console.cloud.google.com/) → **APIs & Services** → **OAuth consent screen**
2. Confirm **Publishing status** shows **Testing** (OK for now)
3. Scroll to **Test users** → **+ ADD USERS**
4. Add exactly: `app.reorank@gmail.com`
5. **Save** and wait 1–2 minutes
6. Run `python auth_gmail_send.py` again
7. Sign in with **app.reorank@gmail.com** (not a different Gmail)

If you are already a test user and still blocked:
- Remove and re-add the email under Test users
- Use an incognito window
- Confirm you are in the **same Google Cloud project** that owns the OAuth client in `gmail-credentials.json`

### "Authorised JavaScript origins missing"

This only applies to **Web application** clients. This project uses **Desktop app** OAuth.

- **Fix:** Create a new OAuth client → type **Desktop app** → download JSON → replace `gmail-credentials.json`
- Desktop clients do not need JavaScript origins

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
