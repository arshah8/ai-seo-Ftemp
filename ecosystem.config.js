module.exports = {
  apps: [
    {
      name: 'gmail-processor',
      script: '/Users/arshah/Documents/GitHub/ai-seo-fte/venv/bin/python',
      args: './src/gmail_processor_tracked.py',
      cwd: '/Users/arshah/Documents/GitHub/ai-seo-fte',
      env: {
        PYTHONUNBUFFERED: '1',
        VAULT_PATH: '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault'
      },
      error_file: './logs/pm2-gmail-watcher-error.log',
      out_file: './logs/pm2-gmail-watcher-out.log',
      log_file: './logs/pm2-gmail-watcher-combined.log',
      time: true,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s'
    },
    {
      name: 'orchestrator',
      script: '/Users/arshah/Documents/GitHub/ai-seo-fte/venv/bin/python',
      args: './src/orchestrator.py',
      cwd: '/Users/arshah/Documents/GitHub/ai-seo-fte',
      env: {
        PYTHONUNBUFFERED: '1',
        VAULT_PATH: '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault'
      },
      error_file: './logs/pm2-orchestrator-error.log',
      out_file: './logs/pm2-orchestrator-out.log',
      log_file: './logs/pm2-orchestrator-combined.log',
      time: true,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s'
    },
    {
      name: 'dashboard-updater',
      script: '/Users/arshah/Documents/GitHub/ai-seo-fte/venv/bin/python',
      args: './src/update_dashboard.py',
      cwd: '/Users/arshah/Documents/GitHub/ai-seo-fte',
      env: {
        PYTHONUNBUFFERED: '1',
        VAULT_PATH: '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault'
      },
      error_file: './logs/pm2-dashboard-error.log',
      out_file: './logs/pm2-dashboard-out.log',
      log_file: './logs/pm2-dashboard-combined.log',
      time: true,
      autorestart: false,  // Don't auto-restart, only run on cron
      cron_restart: '0 * * * *'  // Run every hour instead
    }
  ]
};
