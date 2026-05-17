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
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Rethink+Sans:ital,wght@0,400..800;1,400..800&display=swap" rel="stylesheet">
    <!-- Bootstrap 5 CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        :root {{
            --brand-dark: #0F1B2D;
            --brand-blue: #0d6efd;
            --brand-cyan: #0dcaf0;
            --text-light: #e9ecef;
            --text-muted: #adb5bd;
        }}
        
        body {{
            font-family: 'Rethink Sans', sans-serif;
            background-color: var(--brand-dark);
            color: var(--text-light);
            min-height: 100vh;
            padding: 2rem 0;
            position: relative;
        }}

        /* Glow Effects */
        .glow-blob {{
            position: fixed;
            width: 400px;
            height: 400px;
            background: radial-gradient(circle, rgba(13,202,240,0.1) 0%, rgba(15,27,45,0) 70%);
            border-radius: 50%;
            z-index: -1;
            top: 10%;
            left: -10%;
            filter: blur(40px);
        }}
        .glow-blob.right {{
            top: 40%;
            left: auto;
            right: -10%;
        }}
        
        .glass-card {{
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 2rem;
        }}
        
        .header h1 {{
            font-weight: 800;
            background: linear-gradient(90deg, #fff, #a5b4fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }}
        
        .header p {{
            color: var(--text-muted);
        }}
        
        .timestamp {{
            color: var(--text-muted);
            font-size: 0.85em;
            opacity: 0.8;
        }}
        
        h2 {{
            color: #fff;
            font-size: 1.25rem;
            font-weight: 700;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .stat-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1rem;
        }}
        
        .stat-item {{
            background: rgba(13, 202, 240, 0.05);
            border: 1px solid rgba(13, 202, 240, 0.2);
            border-radius: 12px;
            padding: 1.5rem 1rem;
            text-align: center;
        }}
        
        .stat-number {{
            font-size: 2.5rem;
            font-weight: 800;
            color: var(--brand-cyan);
            line-height: 1;
            margin-bottom: 0.5rem;
        }}
        
        .stat-label {{
            font-size: 0.85rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .folder-list {{
            list-style: none;
            padding: 0;
            margin: 0;
        }}
        
        .folder-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.8rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }}
        
        .folder-item:last-child {{
            border-bottom: none;
        }}
        
        .folder-name {{
            color: var(--text-light);
            font-weight: 500;
        }}
        
        .folder-count {{
            background: rgba(13, 202, 240, 0.1);
            color: var(--brand-cyan);
            padding: 0.2rem 0.8rem;
            border-radius: 20px;
            font-weight: 700;
            font-size: 0.9rem;
            border: 1px solid rgba(13, 202, 240, 0.3);
        }}
        
        .service-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.8rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }}
        
        .service-name {{
            color: var(--text-light);
            font-weight: 500;
        }}
        
        .status-badge {{
            padding: 0.2rem 0.8rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 700;
        }}
        
        .status-running {{
            background: rgba(32, 201, 151, 0.1);
            color: var(--brand-teal);
            border: 1px solid rgba(32, 201, 151, 0.3);
        }}
        
        .status-stopped {{
            background: rgba(220, 53, 69, 0.1);
            color: #ff6b6b;
            border: 1px solid rgba(220, 53, 69, 0.3);
        }}
        
        .activity-list {{
            max-height: 300px;
            overflow-y: auto;
        }}
        
        /* Custom Scrollbar for activity list */
        .activity-list::-webkit-scrollbar {{
            width: 6px;
        }}
        .activity-list::-webkit-scrollbar-track {{
            background: rgba(255, 255, 255, 0.05);
            border-radius: 10px;
        }}
        .activity-list::-webkit-scrollbar-thumb {{
            background: rgba(13, 202, 240, 0.3);
            border-radius: 10px;
        }}
        
        .activity-item {{
            padding: 0.8rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            display: flex;
            gap: 1rem;
        }}
        
        .activity-time {{
            color: var(--brand-cyan);
            font-size: 0.85rem;
            min-width: 70px;
            font-weight: 600;
        }}
        
        .activity-message {{
            color: var(--text-muted);
            font-size: 0.9rem;
            flex: 1;
        }}
        
        .alert-warning-glass {{
            background: rgba(255, 193, 7, 0.1);
            border: 1px solid rgba(255, 193, 7, 0.3);
            color: #ffc107;
            padding: 1rem;
            border-radius: 12px;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .btn-outline-glow {{
            color: var(--brand-cyan);
            border: 1px solid rgba(13, 202, 240, 0.5);
            background: rgba(13, 202, 240, 0.05);
            border-radius: 50px;
            padding: 0.5rem 1.5rem;
            text-decoration: none;
            transition: all 0.3s ease;
            font-weight: 500;
        }}
        
        .btn-outline-glow:hover {{
            background: rgba(13, 202, 240, 0.15);
            color: #fff;
            box-shadow: 0 0 15px rgba(13, 202, 240, 0.3);
        }}
    </style>
</head>
<body>
    <div class="glow-blob"></div>
    <div class="glow-blob right"></div>

    <div class="container" style="max-width: 1200px;">
        
        <div class="d-flex justify-content-between align-items-center mb-4">
            <a href="index.html" class="btn-outline-glow">← Back to Home</a>
        </div>

        <div class="header glass-card">
            <h1>Engine Live Stats</h1>
            <p>Real-time telemetry for the REO Rank Agent</p>
            <div class="timestamp">Last Updated: {{timestamp}}</div>
        </div>

        {{'<div class="alert-warning-glass">⚠️ <b>Action Required:</b> ' + str(drafts_waiting) + ' draft(s) need your review in the Drafts folder.</div>' if drafts_waiting > 0 else ''}}

        <div class="row">
            <div class="col-lg-8">
                <div class="glass-card h-100">
                    <h2>📈 Overview</h2>
                    <div class="stat-grid mb-4">
                        <div class="stat-item">
                            <div class="stat-number">{{total_files}}</div>
                            <div class="stat-label">Total Files Processed</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-number">{{stats.get('Published', 0)}}</div>
                            <div class="stat-label">Successfully Published</div>
                        </div>
                    </div>
                    
                    <h2 class="mt-4">📁 Pipeline Status</h2>
                    <ul class="folder-list">
                        <li class="folder-item">
                            <span class="folder-name">📥 Inbox (Pending)</span>
                            <span class="folder-count">{{stats.get('Inbox', 0)}}</span>
                        </li>
                        <li class="folder-item">
                            <span class="folder-name">💡 Content Ideas (Backlog)</span>
                            <span class="folder-count">{{stats.get('Content_Ideas', 0)}}</span>
                        </li>
                        <li class="folder-item">
                            <span class="folder-name">✏️ Drafts (Needs Review)</span>
                            <span class="folder-count">{{stats.get('Drafts', 0)}}</span>
                        </li>
                        <li class="folder-item">
                            <span class="folder-name">⏳ Approved (Processing)</span>
                            <span class="folder-count">{{stats.get('Approved', 0)}}</span>
                        </li>
                    </ul>
                </div>
            </div>
            
            <div class="col-lg-4">
                <div class="glass-card mb-4">
                    <h2>🔧 Services</h2>
                    {{services_html}}
                </div>
                
                <div class="glass-card h-100">
                    <h2>⚡ Live Activity</h2>
                    <div class="activity-list">
                        {{activity_html}}
                    </div>
                </div>
            </div>
        </div>
    </div>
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
