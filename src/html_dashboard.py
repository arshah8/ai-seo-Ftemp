#!/usr/bin/env python
"""
HTML Dashboard Generator
Creates a beautiful, modern HTML dashboard with real-time updates
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict

class HTMLDashboardGenerator:
    """Generate beautiful HTML dashboard"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.dashboard_html = self.vault_path / 'Dashboard.html'
        self.dashboard_md = self.vault_path / 'Dashboard.md'
    
    def get_folder_stats(self) -> Dict:
        """Get file counts for each folder"""
        folders = ['Inbox', 'Content_Ideas', 'Drafts', 'Approved', 'Published']
        stats = {}

        for folder in folders:
            folder_path = self.vault_path / folder
            if folder_path.exists():
                files = list(folder_path.glob('*.md'))
                stats[folder] = len(files)
            else:
                stats[folder] = 0

        return stats
    
    def get_service_status(self) -> Dict:
        """Get running service status"""
        import subprocess
        
        services = {
            'Gmail Watcher': 'gmail_processor_tracked.py',
            'Orchestrator': 'orchestrator_tracked.py',
            'Dashboard Updater': 'update_dashboard.py'
        }
        
        status = {}
        for name, pattern in services.items():
            try:
                result = subprocess.run(
                    ['pgrep', '-f', pattern],
                    capture_output=True,
                    text=True
                )
                status[name] = result.returncode == 0
            except:
                status[name] = False
        
        return status
    
    def get_recent_activity(self) -> list:
        """Get recent activity from logs"""
        log_file = self.vault_path.parent / 'logs' / 'orchestrator.log'
        if not log_file.exists():
            return []
        
        try:
            content = log_file.read_text()
            lines = content.split('\n')[-20:]
            activity = []
            
            for line in lines:
                if 'INFO' in line and ('Processing' in line or 'Created' in line or 'Email' in line):
                    parts = line.split(' - ')
                    if len(parts) >= 3:
                        timestamp = parts[0]
                        message = parts[-1]
                        activity.append({
                            'timestamp': timestamp,
                            'message': message,
                            'type': 'info'
                        })
            
            return activity[-10:]
        except:
            return []
    
    def generate_html(self) -> str:
        """Generate complete HTML dashboard"""
        
        stats = self.get_folder_stats()
        services = self.get_service_status()
        activity = self.get_recent_activity()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Calculate totals
        total_files = sum(stats.values())
        drafts_waiting = stats.get('Drafts', 0)
        
        # Generate activity HTML
        activity_html = ''
        for item in activity[-5:]:
            activity_html += f'''
            <div class="activity-item">
                <span class="activity-time">{item['timestamp'].split(',')[0].split(' ')[-1]}</span>
                <span class="activity-message">{item['message']}</span>
            </div>
            '''
        
        if not activity:
            activity_html = '<div class="activity-item"><span class="activity-message">No recent activity</span></div>'
        
        # Generate services HTML
        services_html = ''
        for name, running in services.items():
            status_class = 'status-running' if running else 'status-stopped'
            status_text = '● Running' if running else '● Stopped'
            services_html += f'''
            <div class="service-item">
                <span class="service-name">{name}</span>
                <span class="status-badge {status_class}">
                    {status_text}
                </span>
            </div>
            '''
        
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="refresh" content="30">
    <title>SEO Content Writing Employee - Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .header {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }}
        
        .header h1 {{
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            color: #666;
            font-size: 1.1em;
        }}
        
        .timestamp {{
            color: #999;
            font-size: 0.9em;
            margin-top: 10px;
        }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .card {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            transition: transform 0.3s ease;
        }}
        
        .card:hover {{
            transform: translateY(-5px);
        }}
        
        .card h2 {{
            color: #667eea;
            font-size: 1.3em;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .stat-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
        }}
        
        .stat-item {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            display: block;
        }}
        
        .stat-label {{
            font-size: 0.9em;
            opacity: 0.9;
            margin-top: 5px;
            display: block;
        }}
        
        .folder-list {{
            list-style: none;
        }}
        
        .folder-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 0;
            border-bottom: 1px solid #eee;
        }}
        
        .folder-item:last-child {{
            border-bottom: none;
        }}
        
        .folder-name {{
            font-weight: 500;
            color: #333;
        }}
        
        .folder-count {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .service-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 0;
            border-bottom: 1px solid #eee;
        }}
        
        .service-name {{
            font-weight: 500;
        }}
        
        .status-badge {{
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }}
        
        .status-running {{
            background: #10b981;
            color: white;
        }}
        
        .status-stopped {{
            background: #ef4444;
            color: white;
        }}
        
        .activity-list {{
            max-height: 300px;
            overflow-y: auto;
        }}
        
        .activity-item {{
            padding: 10px 0;
            border-bottom: 1px solid #eee;
            display: flex;
            gap: 10px;
        }}
        
        .activity-time {{
            color: #999;
            font-size: 0.85em;
            min-width: 80px;
        }}
        
        .activity-message {{
            color: #333;
            flex: 1;
        }}
        
        .alert {{
            background: #fef3c7;
            border-left: 4px solid #f59e0b;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        
        .alert-title {{
            font-weight: bold;
            color: #92400e;
            margin-bottom: 5px;
        }}
        
        .alert-message {{
            color: #78350f;
        }}
        
        .quick-actions {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .action-btn {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 25px;
            border-radius: 10px;
            font-size: 1em;
            font-weight: 500;
            cursor: pointer;
            transition: transform 0.2s ease;
            text-decoration: none;
            display: inline-block;
            text-align: center;
        }}
        
        .action-btn:hover {{
            transform: scale(1.05);
        }}
        
        .progress-bar {{
            background: #e5e7eb;
            border-radius: 10px;
            height: 10px;
            margin-top: 10px;
            overflow: hidden;
        }}
        
        .progress-fill {{
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            transition: width 0.5s ease;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 SEO Content Writing Employee</h1>
            <p>Intelligent Email Processing & Content Creation System</p>
            <div class="timestamp">Last Updated: {timestamp}</div>
        </div>

        {'<div class="alert"><div class="alert-title">⚠️ Pending Actions</div><div class="alert-message">' +
         f'{drafts_waiting} draft(s) need your review</div></div>'
         if drafts_waiting > 0 else ''}

        <div class="grid">
            <div class="card">
                <h2>📊 Overview</h2>
                <div class="stat-grid">
                    <div class="stat-item">
                        <span class="stat-number">{total_files}</span>
                        <span class="stat-label">Total Files</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-number">{stats.get('Inbox', 0)}</span>
                        <span class="stat-label">Inbox Emails</span>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>📁 Folder Status</h2>
                <ul class="folder-list">
                    <li class="folder-item">
                        <span class="folder-name">📥 Inbox</span>
                        <span class="folder-count">{stats.get('Inbox', 0)}</span>
                    </li>
                    <li class="folder-item">
                        <span class="folder-name">💡 Content Ideas</span>
                        <span class="folder-count">{stats.get('Content_Ideas', 0)}</span>
                    </li>
                    <li class="folder-item">
                        <span class="folder-name">✏️ Drafts</span>
                        <span class="folder-count">{stats.get('Drafts', 0)}</span>
                    </li>
                    <li class="folder-item">
                        <span class="folder-name">⏳ Approved</span>
                        <span class="folder-count">{stats.get('Approved', 0)}</span>
                    </li>
                    <li class="folder-item">
                        <span class="folder-name">✅ Published</span>
                        <span class="folder-count">{stats.get('Published', 0)}</span>
                    </li>
                </ul>
            </div>
            
            <div class="card">
                <h2>🔧 Services</h2>
                {services_html}
            </div>
            
            <div class="card">
                <h2>📈 Recent Activity</h2>
                <div class="activity-list">
                    {activity_html}
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>⚡ Quick Actions</h2>
            <div class="quick-actions">
                <a href="Dashboard.md" class="action-btn">📄 View Markdown Dashboard</a>
                <a href="Content_Ideas/" class="action-btn">💡 Browse Content Ideas</a>
                <a href="Drafts/" class="action-btn">✏️ Review Drafts</a>
                <a href="../SIMPLE_WORKFLOW.md" class="action-btn">📖 Workflow Guide</a>
            </div>
        </div>
    </div>
    
    <script>
        // Auto-refresh every 30 seconds
        setTimeout(() => {{
            location.reload();
        }}, 30000);
        
        // Add smooth animations
        document.querySelectorAll('.card').forEach((card, index) => {{
            card.style.opacity = '0';
            card.style.transform = 'translateY(20px)';
            setTimeout(() => {{
                card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            }}, index * 100);
        }});
    </script>
</body>
</html>
'''
        
        return html
    
    def update(self):
        """Generate and save HTML dashboard"""
        html = self.generate_html()
        self.dashboard_html.write_text(html)
        print(f"✅ HTML Dashboard updated: {self.dashboard_html}")


if __name__ == '__main__':
    import sys
    vault_path = sys.argv[1] if len(sys.argv) > 1 else '/Users/arshah/Documents/GitHub/ai-seo-fte/SEO_Employee_Vault'
    
    generator = HTMLDashboardGenerator(vault_path)
    generator.update()
