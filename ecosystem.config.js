const path = require('path');
const projectRoot = __dirname;
const venvPython = path.join(projectRoot, 'venv', 'bin', 'python');

module.exports = {
  apps: [
    {
      name: 'gmail-processor',
      script: venvPython,
      args: './src/gmail_processor_tracked.py',
      cwd: projectRoot,
      env: {
        PYTHONUNBUFFERED: '1',
        VAULT_PATH: path.join(projectRoot, 'SEO_Employee_Vault'),
      },
      error_file: './logs/pm2-gmail-watcher-error.log',
      out_file: './logs/pm2-gmail-watcher-out.log',
      log_file: './logs/pm2-gmail-watcher-combined.log',
      time: true,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
    },
    {
      name: 'orchestrator',
      script: venvPython,
      args: './src/orchestrator.py',
      cwd: projectRoot,
      env: {
        PYTHONUNBUFFERED: '1',
        VAULT_PATH: path.join(projectRoot, 'SEO_Employee_Vault'),
      },
      error_file: './logs/pm2-orchestrator-error.log',
      out_file: './logs/pm2-orchestrator-out.log',
      log_file: './logs/pm2-orchestrator-combined.log',
      time: true,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
    },
    {
      name: 'dashboard-updater',
      script: venvPython,
      args: './src/update_dashboard.py',
      cwd: projectRoot,
      env: {
        PYTHONUNBUFFERED: '1',
        VAULT_PATH: path.join(projectRoot, 'SEO_Employee_Vault'),
      },
      error_file: './logs/pm2-dashboard-error.log',
      out_file: './logs/pm2-dashboard-out.log',
      log_file: './logs/pm2-dashboard-combined.log',
      time: true,
      autorestart: false,
      cron_restart: '0 * * * *',
    },
  ],
};

// Linode 2GB: enable 1G swap before first Flair model load:
// sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile
// sudo mkswap /swapfile && sudo swapon /swapfile
