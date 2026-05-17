#!/bin/bash
# Script to create a clean deployment zip file

ZIP_NAME="deploy_ai_seo.zip"

echo "🧹 Cleaning up old zip if exists..."
rm -f $ZIP_NAME

echo "📦 Creating clean zip file: $ZIP_NAME"
# Zip the essential files and folders, while ignoring dev/junk files
zip -r $ZIP_NAME . \
  -x "venv/*" \
  -x ".git/*" \
  -x "logs/*" \
  -x "*/__pycache__/*" \
  -x "*.DS_Store" \
  -x ".cursor/*" \
  -x ".vscode/*" \
  -x "SEO_Employee_Vault/Drafts/*" \
  -x "SEO_Employee_Vault/Approved/*" \
  -x "SEO_Employee_Vault/Published/*" \
  -x "SEO_Employee_Vault/Inbox/*" \
  -x "SEO_Employee_Vault/Content_Ideas/*" \
  -x ".env*" \
  -x "*.json" \
  -x "*credentials*" \
  -x "token*"

echo "✅ Done! You can now upload '$ZIP_NAME' to your Linode."
