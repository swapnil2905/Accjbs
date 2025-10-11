#!/usr/bin/env python3
"""
Setup Configuration Script for Melbourne Accounting Jobs System

This script helps you configure email notifications and Airtable integration
for the Melbourne Accounting Jobs system.

Author: Kilo Code
Date: 2025-10-11
"""

import os
import sys
import json
from pathlib import Path


def create_env_template():
    """Create .env template file"""
    env_content = """# Melbourne Accounting Jobs System Configuration
# Copy this file to .env and fill in your actual values

# =============================================================================
# AIRTABLE INTEGRATION (Optional)
# =============================================================================
# Get these from https://airtable.com/api
AIRTABLE_API_KEY=your_airtable_api_key_here
AIRTABLE_BASE_ID=your_airtable_base_id_here

# =============================================================================
# EMAIL NOTIFICATIONS (Optional)
# =============================================================================
# Gmail Setup:
# 1. Enable 2-factor authentication on your Gmail account
# 2. Generate App Password: https://support.google.com/accounts/answer/185833
# 3. Use App Password (not regular password) below

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_16_character_app_password
USER_EMAIL=your_email@gmail.com
USER_NAME=Your Professional Name

# =============================================================================
# DASHBOARD CONFIGURATION (Optional)
# =============================================================================
DASHBOARD_PORT=8080

# =============================================================================
# JOB SEARCH PREFERENCES (Optional)
# =============================================================================
# Customize your job search terms (comma-separated)
CUSTOM_SEARCH_TERMS=accountant Melbourne,tax accountant Melbourne,CPA Melbourne,financial accountant Melbourne

# Maximum number of jobs to scrape per search term
MAX_JOBS_PER_SEARCH=50

# Minimum match score to include a job (0.0 to 1.0)
MIN_MATCH_SCORE=0.3
"""

    with open('.env.template', 'w') as f:
        f.write(env_content)

    print("✅ Created .env.template file")
    print("   Edit this file with your actual credentials")


def create_airtable_setup_guide():
    """Create Airtable setup guide"""
    guide_content = """# Airtable Setup Guide for Melbourne Accounting Jobs

## Step 1: Create Airtable Account
1. Go to https://airtable.com
2. Sign up for a free account

## Step 2: Create a New Base
1. Click "Add a base" → "Start from scratch"
2. Name it "Melbourne Accounting Jobs" or similar

## Step 3: Create Required Fields
Add these columns to your table:

| Field Name | Field Type | Notes |
|------------|------------|-------|
| Job ID | Single line text | Primary key for jobs |
| Title | Single line text | Job title |
| Company | Single line text | Company name |
| Location | Single line text | Job location |
| URL | URL | Link to job posting |
| Description | Long text | Job description |
| Emails | Long text | Contact emails |
| Match Score | Number | Decimal (e.g., 0.85) |
| Matching Skills | Long text | Comma-separated skills |
| Matching Qualifications | Long text | Comma-separated quals |
| Date Posted | Date | When job was posted |
| Salary Min | Number | Minimum salary |
| Salary Max | Number | Maximum salary |
| Job Type | Single line text | Full-time, Part-time, etc. |
| Status | Single select | New, Applied, Interviewing, Offer, Rejected |
| Applied | Checkbox | Whether you've applied |
| Date Added | Date | When added to system |
| Notes | Long text | Your notes |

## Step 4: Get API Credentials
1. Go to https://airtable.com/api
2. Select your base from the list
3. Copy your API Key and Base ID

## Step 5: Configure Environment Variables
Edit the .env file:
```
AIRTABLE_API_KEY=your_api_key_here
AIRTABLE_BASE_ID=your_base_id_here
```

## Step 6: Test Integration
Run the demo to test Airtable integration:
```bash
python demo.py
```

The system will automatically create records in your Airtable base!
"""

    with open('AIRTABLE_SETUP.md', 'w') as f:
        f.write(guide_content)

    print("✅ Created AIRTABLE_SETUP.md guide")


def create_gmail_setup_guide():
    """Create Gmail setup guide"""
    guide_content = """# Gmail Setup Guide for Job Notifications

## Step 1: Enable 2-Factor Authentication
1. Go to your Google Account settings
2. Navigate to Security → 2-Step Verification
3. Enable 2-factor authentication

## Step 2: Generate App Password
1. Go to Google Account settings → Security
2. Select "App passwords"
3. Generate a new app password for "Mail"
4. Copy the 16-character password (e.g., abcd-efgh-ijkl-mnop)

## Step 3: Configure Environment Variables
Edit the .env file:
```
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_16_character_app_password
USER_EMAIL=your_email@gmail.com
USER_NAME=Your Professional Name
```

## Step 4: Test Email Notifications
Run the notification system:
```bash
python job_notification_system.py
```

## Troubleshooting
- **Authentication failed**: Use App Password, not regular password
- **Less secure apps blocked**: Gmail requires App Password for security
- **Port issues**: Use port 587 for TLS, 465 for SSL

## Security Note
App Passwords are more secure than regular passwords for this use case.
"""

    with open('GMAIL_SETUP.md', 'w') as f:
        f.write(guide_content)

    print("✅ Created GMAIL_SETUP.md guide")


def create_config_summary():
    """Create configuration summary"""
    summary_content = """# Configuration Summary

## Files Created:
- ✅ .env.template (Edit this with your credentials)
- ✅ AIRTABLE_SETUP.md (Airtable setup guide)
- ✅ GMAIL_SETUP.md (Gmail setup guide)

## Quick Setup Commands:
```bash
# 1. Copy template to .env
cp .env.template .env

# 2. Edit .env with your credentials
nano .env  # or use your preferred editor

# 3. Test the system
python demo.py

# 4. Run full system with notifications
python job_notification_system.py
```

## Environment Variables Reference:

### Required for Basic Operation:
- None (CSV export works without configuration)

### Optional - For Email Notifications:
- SMTP_SERVER, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD
- USER_EMAIL, USER_NAME

### Optional - For Airtable Integration:
- AIRTABLE_API_KEY, AIRTABLE_BASE_ID

### Optional - For Dashboard:
- DASHBOARD_PORT (default: 8080)

## Next Steps:
1. Set up Airtable (recommended for job tracking)
2. Set up Gmail notifications (recommended for alerts)
3. Run the demo to test everything works
4. Schedule daily runs for continuous monitoring

Happy job hunting! 🎯
"""

    with open('CONFIG_SUMMARY.md', 'w') as f:
        f.write(summary_content)

    print("✅ Created CONFIG_SUMMARY.md")


def main():
    """Main setup function"""
    print("🔧 Melbourne Accounting Jobs - Setup Configuration")
    print("=" * 55)

    # Create configuration files
    create_env_template()
    create_airtable_setup_guide()
    create_gmail_setup_guide()
    create_config_summary()

    print("\n🎉 Setup files created successfully!")
    print("\n📋 Next Steps:")
    print("1. Edit .env.template → save as .env")
    print("2. Follow AIRTABLE_SETUP.md for cloud storage")
    print("3. Follow GMAIL_SETUP.md for email notifications")
    print("4. Run 'python demo.py' to test the system")
    print("5. Run 'python job_notification_system.py' for full features")

    print("\n💡 Tip: Start with just the basic CSV export,")
    print("   then add Airtable and email notifications as needed.")

    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)