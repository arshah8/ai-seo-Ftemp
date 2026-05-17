# AI Content Agent: Clean Linode Deployment Guide

This guide details the cleanest approach to deploying your agent into `/var/www/ai-seoftemp` on your Linode. We are using a tightly controlled `.zip` file so you don't accidentally upload unnecessary junk (like `venv`, `.git`, or old logs) to the server.

## 1. Local Preparation & Zipping
On your Mac, I have already generated the clean upload file for you! 
If you ever need to generate it again, just run:
```bash
bash create_zip.sh
```
This generates `deploy_ai_seo.zip`. 

**Files Included:**
- `src/` and `skills/` directories
- `.env`, `env.txt`
- `gmail-credentials.json` and `token.json`
- `ecosystem.config.js` and `requirements.txt`
- `start_all_services.sh`
*(Everything else like `venv` or `__pycache__` is safely ignored).*

## 2. Upload to Linode
Open a terminal on your Mac and upload the zip directly to your Linode:
```bash
# Upload the zip to the root folder of your Linode
scp deploy_ai_seo.zip root@YOUR_LINODE_IP_ADDRESS:/root/
```

## 3. Server Setup & Extract
SSH into your Linode server:
```bash
ssh root@YOUR_LINODE_IP_ADDRESS
```

Run these exact commands to prepare the server, setup the 2GB swap, and extract your files into `/var/www/ai-seoftemp`:

```bash
# Update the system & install dependencies
sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-venv python3-pip unzip curl -y

# Create a 2GB Swap file (CRITICAL to prevent Flair/Torch from crashing)
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Install Node.js & PM2
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install nodejs -y
sudo npm install -g pm2

# Create the deployment folder and extract
sudo mkdir -p /var/www/ai-seoftemp
cd /var/www/ai-seoftemp
sudo mv /root/deploy_ai_seo.zip .
sudo unzip deploy_ai_seo.zip
```

## 4. Final Environment Setup & Start
Now that your clean files are extracted in `/var/www/ai-seoftemp`, start the project:

```bash
# Set up the Python virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create the required missing Vault directories
mkdir -p SEO_Employee_Vault/Inbox SEO_Employee_Vault/Content_Ideas SEO_Employee_Vault/Drafts SEO_Employee_Vault/Approved SEO_Employee_Vault/Published

# Start the agent background services using PM2
pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

## Maintenance Commands
Whenever you need to check on your agent from the Linode server (make sure you are in `/var/www/ai-seoftemp`):
- `pm2 logs` (Watch live output)
- `pm2 status` (See running services)
- `pm2 restart all` (Restart after making code changes)

## 5. Domain & Dashboard Setup (Nginx)

To host your dashboard publicly at `writer.reorank.com`, run the following commands on your Linode:

```bash
# 1. Install Nginx and Certbot
sudo apt update
sudo apt install nginx certbot python3-certbot-nginx -y

# 2. Create the Nginx Configuration
sudo tee /etc/nginx/sites-available/writer.reorank.com > /dev/null << 'CONFIG'
server {
    listen 80;
    server_name writer.reorank.com;

    root /var/www/ai-seo-ftemp/SEO_Employee_Vault;
    index Dashboard.html;

    location / {
        try_files $uri $uri/ =404;
    }
}
CONFIG

# 3. Enable the site and restart Nginx
sudo ln -s /etc/nginx/sites-available/writer.reorank.com /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# 4. Secure with HTTPS (Make sure your DNS is pointed to the Linode IP first!)
sudo certbot --nginx -d writer.reorank.com
```
