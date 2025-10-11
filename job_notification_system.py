#!/usr/bin/env python3
"""
Job Notification System for Melbourne Accounting Jobs

This module provides email notification capabilities for new job matches
and a web dashboard for tracking job applications and matches.

Author: Kilo Code
Date: 2025-10-11
"""

import os
import json
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import sqlite3
from typing import List, Dict, Optional
import webbrowser
import http.server
import socketserver
import threading
import urllib.parse
from pathlib import Path

import pandas as pd
from jinja2 import Template

import melbourne_accounting_jobs
from melbourne_accounting_jobs import JobMatch, UserProfile


class EmailNotifier:
    """Handles email notifications for new job matches"""

    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password

    def send_job_alert(self, user_email: str, matched_jobs: List[JobMatch], user_name: str = "User"):
        """Send email alert with new job matches"""
        if not matched_jobs:
            return False

        # Create email content
        subject = f"New Accounting Jobs in Melbourne - {len(matched_jobs)} matches found"

        html_content = self._create_email_html(matched_jobs, user_name)
        text_content = self._create_email_text(matched_jobs, user_name)

        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = self.username
        msg['To'] = user_email

        # Add text and HTML versions
        msg.attach(MIMEText(text_content, 'plain'))
        msg.attach(MIMEText(html_content, 'html'))

        # Send email
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    def _create_email_html(self, matched_jobs: List[JobMatch], user_name: str) -> str:
        """Create HTML email content"""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f4f4f4; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                .job-card {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .job-title {{ font-size: 18px; font-weight: bold; color: #333; margin-bottom: 5px; }}
                .job-company {{ font-size: 14px; color: #666; margin-bottom: 10px; }}
                .job-details {{ font-size: 14px; margin-bottom: 10px; }}
                .match-score {{ background-color: #4CAF50; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px; }}
                .footer {{ margin-top: 30px; padding: 20px; background-color: #f4f4f4; border-radius: 5px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>New Job Matches for {user_name}</h1>
                <p>Great news! We found {len(matched_jobs)} new accounting jobs in Melbourne that match your profile.</p>
            </div>

            <div class="jobs">
        """

        for job in matched_jobs[:10]:  # Limit to top 10 in email
            html += f"""
                <div class="job-card">
                    <div class="job-title">{job.title}</div>
                    <div class="job-company">{job.company} - {job.location}</div>
                    <div class="job-details">
                        <strong>Match Score:</strong> <span class="match-score">{job.match_score:.1%}</span><br>
                        <strong>Posted:</strong> {job.date_posted}<br>
                        {f'<strong>Salary:</strong> ${job.salary_min:,}-${job.salary_max:,} per year<br>' if job.salary_min and job.salary_max else ''}
                        {f'<strong>Contact:</strong> {", ".join(job.emails[:2])}<br>' if job.emails else ''}
                    </div>
                    <div class="job-details">
                        <strong>Matching Skills:</strong> {', '.join(job.matching_skills[:5]) if job.matching_skills else 'N/A'}<br>
                        <strong>Matching Qualifications:</strong> {', '.join(job.matching_qualifications) if job.matching_qualifications else 'N/A'}
                    </div>
                    <p><a href="{job.url}">View Job Posting</a></p>
                </div>
            """

        html += """
            </div>

            <div class="footer">
                <p>This email was sent by the Melbourne Accounting Jobs system.</p>
                <p>To unsubscribe or change your notification preferences, please contact the administrator.</p>
            </div>
        </body>
        </html>
        """

        return html

    def _create_email_text(self, matched_jobs: List[JobMatch], user_name: str) -> str:
        """Create plain text email content"""
        text = f"""
New Job Matches for {user_name}

Great news! We found {len(matched_jobs)} new accounting jobs in Melbourne that match your profile.

TOP MATCHES:
{'='*50}

"""

        for job in matched_jobs[:10]:  # Limit to top 10 in email
            text += f"""
{job.title}
{job.company} - {job.location}
Match Score: {job.match_score:.1%}
Posted: {job.date_posted}
{f'Salary: ${job.salary_min:,}-${job.salary_max:,} per year' if job.salary_min and job.salary_max else ''}
{f'Contact: {", ".join(job.emails[:2])}' if job.emails else ''}

Matching Skills: {', '.join(job.matching_skills[:5]) if job.matching_skills else 'N/A'}
Matching Qualifications: {', '.join(job.matching_qualifications) if job.matching_qualifications else 'N/A'}

View Job: {job.url}

{'-'*50}
"""

        text += """
This email was sent by the Melbourne Accounting Jobs system.
To unsubscribe or change your notification preferences, please contact the administrator.
"""

        return text


class JobDashboard:
    """Web dashboard for tracking job matches and applications"""

    def __init__(self, port: int = 8080):
        self.port = port
        self.db_path = 'jobs_dashboard.db'
        self._init_database()

    def _init_database(self):
        """Initialize SQLite database for tracking jobs and applications"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT UNIQUE,
                    title TEXT,
                    company TEXT,
                    location TEXT,
                    url TEXT,
                    description TEXT,
                    emails TEXT,
                    match_score REAL,
                    matching_skills TEXT,
                    matching_qualifications TEXT,
                    date_posted TEXT,
                    salary_min REAL,
                    salary_max REAL,
                    job_type TEXT,
                    status TEXT DEFAULT 'New',
                    applied BOOLEAN DEFAULT 0,
                    applied_date TEXT,
                    notes TEXT,
                    date_added TEXT
                )
            ''')

            conn.execute('''
                CREATE TABLE IF NOT EXISTS job_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT,
                    action TEXT,
                    timestamp TEXT,
                    details TEXT
                )
            ''')

    def add_jobs(self, matched_jobs: List[JobMatch]):
        """Add new jobs to the dashboard database"""
        with sqlite3.connect(self.db_path) as conn:
            for job in matched_jobs:
                try:
                    conn.execute('''
                        INSERT OR REPLACE INTO jobs
                        (job_id, title, company, location, url, description, emails,
                         match_score, matching_skills, matching_qualifications, date_posted,
                         salary_min, salary_max, job_type, status, date_added)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        job.job_id, job.title, job.company, job.location, job.url,
                        job.description, '|'.join(job.emails), job.match_score,
                        '|'.join(job.matching_skills), '|'.join(job.matching_qualifications),
                        job.date_posted, job.salary_min, job.salary_max, job.job_type,
                        'New', datetime.now().isoformat()
                    ))

                    # Log the addition
                    conn.execute('''
                        INSERT INTO job_history (job_id, action, timestamp, details)
                        VALUES (?, ?, ?, ?)
                    ''', (job.job_id, 'ADDED', datetime.now().isoformat(), f'Job added with match score {job.match_score:.3f}'))

                except sqlite3.IntegrityError:
                    # Job already exists, update it
                    conn.execute('''
                        UPDATE jobs SET
                        match_score = ?, matching_skills = ?, matching_qualifications = ?,
                        date_posted = ?, status = 'Updated'
                        WHERE job_id = ?
                    ''', (
                        job.match_score, '|'.join(job.matching_skills),
                        '|'.join(job.matching_qualifications), job.date_posted, job.job_id
                    ))

    def update_job_status(self, job_id: str, status: str, applied: bool = False, notes: str = None):
        """Update job application status"""
        with sqlite3.connect(self.db_path) as conn:
            update_fields = ['status = ?']
            values = [status]

            if applied:
                update_fields.append('applied = ?')
                update_fields.append('applied_date = ?')
                values.extend([True, datetime.now().isoformat()])

            if notes:
                update_fields.append('notes = ?')
                values.append(notes)

            values.append(job_id)

            query = f"UPDATE jobs SET {', '.join(update_fields)} WHERE job_id = ?"
            conn.execute(query, values)

            # Log the status change
            conn.execute('''
                INSERT INTO job_history (job_id, action, timestamp, details)
                VALUES (?, ?, ?, ?)
            ''', (job_id, 'STATUS_UPDATE', datetime.now().isoformat(), f'Status changed to {status}'))

    def get_jobs_summary(self) -> Dict:
        """Get summary statistics for the dashboard"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Total jobs
            cursor.execute("SELECT COUNT(*) FROM jobs")
            total_jobs = cursor.fetchone()[0]

            # Jobs by status
            cursor.execute("SELECT status, COUNT(*) FROM jobs GROUP BY status")
            status_counts = dict(cursor.fetchall())

            # Applied vs not applied
            cursor.execute("SELECT applied, COUNT(*) FROM jobs GROUP BY applied")
            applied_counts = dict(cursor.fetchall())

            # Average match score
            cursor.execute("SELECT AVG(match_score) FROM jobs")
            avg_score = cursor.fetchone()[0] or 0

            # Recent jobs (last 7 days)
            cursor.execute("""
                SELECT COUNT(*) FROM jobs
                WHERE date_added >= datetime('now', '-7 days')
            """)
            recent_jobs = cursor.fetchone()[0]

            return {
                'total_jobs': total_jobs,
                'status_counts': status_counts,
                'applied_count': applied_counts.get(1, 0),
                'not_applied_count': applied_counts.get(0, 0),
                'avg_match_score': round(avg_score, 3),
                'recent_jobs': recent_jobs
            }

    def get_jobs_dataframe(self) -> pd.DataFrame:
        """Get all jobs as a pandas DataFrame"""
        with sqlite3.connect(self.db_path) as conn:
            query = """
                SELECT job_id, title, company, location, match_score, status,
                       applied, date_posted, url, emails, notes
                FROM jobs
                ORDER BY match_score DESC, date_added DESC
            """
            return pd.read_sql_query(query, conn)

    def generate_html_dashboard(self) -> str:
        """Generate HTML dashboard content"""
        summary = self.get_jobs_summary()
        jobs_df = self.get_jobs_dataframe()

        # Create HTML dashboard
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Melbourne Accounting Jobs Dashboard</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
                .header { background-color: #2c3e50; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
                .summary-cards { display: flex; gap: 20px; margin-bottom: 30px; }
                .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); flex: 1; }
                .card h3 { margin: 0 0 10px 0; color: #2c3e50; }
                .card .number { font-size: 2em; font-weight: bold; color: #3498db; }
                .card .label { color: #7f8c8d; font-size: 0.9em; }
                .jobs-table { background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); overflow: hidden; }
                .jobs-table table { width: 100%; border-collapse: collapse; }
                .jobs-table th, .jobs-table td { padding: 12px; text-align: left; border-bottom: 1px solid #eee; }
                .jobs-table th { background-color: #f8f9fa; font-weight: bold; color: #2c3e50; }
                .jobs-table tr:hover { background-color: #f8f9fa; }
                .status-new { color: #e74c3c; }
                .status-applied { color: #27ae60; }
                .status-interviewing { color: #f39c12; }
                .status-offer { color: #9b59b6; }
                .status-rejected { color: #95a5a6; }
                .match-score { font-weight: bold; }
                .match-high { color: #27ae60; }
                .match-medium { color: #f39c12; }
                .match-low { color: #e74c3c; }
                .actions { margin-top: 20px; }
                .btn { padding: 10px 20px; margin: 5px; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; }
                .btn-primary { background-color: #3498db; color: white; }
                .btn-success { background-color: #27ae60; color: white; }
                .btn-warning { background-color: #f39c12; color: white; }
                .btn-danger { background-color: #e74c3c; color: white; }
                .btn:hover { opacity: 0.8; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🧮 Melbourne Accounting Jobs Dashboard</h1>
                <p>Track your job matches and application progress</p>
            </div>

            <div class="summary-cards">
                <div class="card">
                    <h3>Total Jobs</h3>
                    <div class="number">{summary['total_jobs']}</div>
                    <div class="label">All time matches</div>
                </div>
                <div class="card">
                    <h3>Applied</h3>
                    <div class="number">{summary['applied_count']}</div>
                    <div class="label">Jobs you've applied to</div>
                </div>
                <div class="card">
                    <h3>Avg Match Score</h3>
                    <div class="number">{summary['avg_match_score']:.1%}</div>
                    <div class="label">Average compatibility</div>
                </div>
                <div class="card">
                    <h3>New This Week</h3>
                    <div class="number">{summary['recent_jobs']}</div>
                    <div class="label">Jobs added recently</div>
                </div>
            </div>

            <div class="jobs-table">
                <table>
                    <thead>
                        <tr>
                            <th>Job Title</th>
                            <th>Company</th>
                            <th>Location</th>
                            <th>Match Score</th>
                            <th>Status</th>
                            <th>Applied</th>
                            <th>Date Posted</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
        """

        for _, job in jobs_df.iterrows():
            # Determine match score class
            score = job['match_score']
            if score >= 0.7:
                score_class = 'match-high'
            elif score >= 0.4:
                score_class = 'match-medium'
            else:
                score_class = 'match-low'

            # Determine status class
            status = job['status'] or 'New'
            status_class = f"status-{status.lower().replace(' ', '-')}"

            html += f"""
                        <tr>
                            <td>
                                <strong>{job['title']}</strong><br>
                                <small style="color: #666;">{job['job_id']}</small>
                            </td>
                            <td>{job['company']}</td>
                            <td>{job['location']}</td>
                            <td><span class="match-score {score_class}">{score:.1%}</span></td>
                            <td><span class="{status_class}">{status}</span></td>
                            <td>{'✅' if job['applied'] else '❌'}</td>
                            <td>{job['date_posted']}</td>
                            <td>
                                <a href="{job['url']}" target="_blank" class="btn btn-primary">View</a>
                                <button onclick="updateStatus('{job['job_id']}', 'Applied')" class="btn btn-success">Mark Applied</button>
                            </td>
                        </tr>
            """

        html += """
                    </tbody>
                </table>
            </div>

            <div class="actions">
                <h3>Quick Actions</h3>
                <button onclick="refreshDashboard()" class="btn btn-primary">Refresh Dashboard</button>
                <button onclick="exportToCSV()" class="btn btn-warning">Export to CSV</button>
                <a href="/api/jobs" class="btn btn-primary">API Access</a>
            </div>

            <script>
                function updateStatus(jobId, newStatus) {
                    fetch('/api/update_status', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            job_id: jobId,
                            status: newStatus,
                            applied: newStatus === 'Applied'
                        })
                    }).then(response => {
                        if (response.ok) {
                            location.reload();
                        } else {
                            alert('Failed to update job status');
                        }
                    });
                }

                function refreshDashboard() {
                    location.reload();
                }

                function exportToCSV() {
                    window.open('/api/export_csv', '_blank');
                }
            </script>
        </body>
        </html>
        """

        return html

    def run_dashboard_server(self):
        """Run the web dashboard server"""
        class DashboardHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, dashboard_instance=None, **kwargs):
                self.dashboard = dashboard_instance
                super().__init__(*args, **kwargs)

            def do_GET(self):
                if self.path == '/':
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    self.wfile.write(self.dashboard.generate_html_dashboard().encode())
                elif self.path == '/api/jobs':
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    jobs_df = self.dashboard.get_jobs_dataframe()
                    self.wfile.write(jobs_df.to_json(orient='records').encode())
                elif self.path == '/api/export_csv':
                    self.send_response(200)
                    self.send_header('Content-type', 'text/csv')
                    self.send_header('Content-Disposition', 'attachment; filename="jobs.csv"')
                    self.end_headers()
                    jobs_df = self.dashboard.get_jobs_dataframe()
                    self.wfile.write(jobs_df.to_csv(index=False).encode())
                else:
                    super().do_GET()

            def do_POST(self):
                if self.path == '/api/update_status':
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()

                    content_length = int(self.headers['Content-Length'])
                    post_data = self.rfile.read(content_length)
                    data = json.loads(post_data.decode())

                    job_id = data.get('job_id')
                    status = data.get('status', 'New')
                    applied = data.get('applied', False)

                    self.dashboard.update_job_status(job_id, status, applied)

                    self.wfile.write(json.dumps({'success': True}).encode())
                else:
                    self.send_response(404)
                    self.end_headers()

        # Create server
        with socketserver.TCPServer(("", self.port), lambda *args, **kwargs: DashboardHandler(*args, dashboard_instance=self, **kwargs)) as httpd:
            print(f"Dashboard running at http://localhost:{self.port}")
            print("Press Ctrl+C to stop the server")
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\nDashboard server stopped.")


def setup_notification_system():
    """Set up email notification system with environment variables"""
    # Get email configuration from environment variables
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    username = os.getenv('SMTP_USERNAME')
    password = os.getenv('SMTP_PASSWORD')
    user_email = os.getenv('USER_EMAIL')

    if not all([username, password, user_email]):
        print("Email notification not configured. Set SMTP_USERNAME, SMTP_PASSWORD, and USER_EMAIL environment variables.")
        return None

    return EmailNotifier(smtp_server, smtp_port, username, password)


def main():
    """Main function to run the notification system and dashboard"""
    print("Melbourne Accounting Jobs - Notification System & Dashboard")
    print("=" * 60)

    # Set up notification system
    email_notifier = setup_notification_system()

    # Initialize dashboard
    dashboard = JobDashboard()

    # Load user profile
    user_profile = UserProfile()

    # Run job scraper
    scraper = melbourne_accounting_jobs.MelbourneAccountingJobScraper(user_profile)

    print("Scraping for new jobs...")
    matched_jobs = scraper.run_full_scraping_pipeline(max_results=100)

    if matched_jobs:
        # Add jobs to dashboard
        dashboard.add_jobs(matched_jobs)
        print(f"Added {len(matched_jobs)} jobs to dashboard")

        # Send email notification if configured
        if email_notifier:
            user_email = os.getenv('USER_EMAIL')
            user_name = os.getenv('USER_NAME', 'Professional')

            if email_notifier.send_job_alert(user_email, matched_jobs, user_name):
                print(f"Email notification sent to {user_email}")
            else:
                print("Failed to send email notification")
    else:
        print("No new matching jobs found")

    # Start dashboard server
    print("\nStarting dashboard server...")
    dashboard.run_dashboard_server()


if __name__ == "__main__":
    main()