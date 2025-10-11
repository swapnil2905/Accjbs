# Melbourne Accounting & Finance Job Scraper and Recommendation System

A comprehensive job scraping, filtering, and recommendation system specifically designed for accounting and finance professionals in Melbourne, Australia. This system automatically finds, scores, and tracks job opportunities that match your professional profile.

## 🚀 Features

### Core Functionality
- **Intelligent Job Scraping**: Scrapes from multiple job portals (Indeed, LinkedIn, Google) for accounting/finance roles in Melbourne
- **Smart Profile Matching**: Scores jobs based on your experience, skills, qualifications, and preferences
- **Email Extraction**: Automatically extracts contact emails from job descriptions
- **Deduplication**: Prevents duplicate job entries across multiple runs
- **Airtable Integration**: Seamlessly stores and tracks jobs in Airtable
- **Email Notifications**: Get notified when new matching jobs are found
- **Web Dashboard**: Interactive dashboard for tracking applications and job matches

### Advanced Matching Algorithm
- **Skills-based Matching**: Matches your key skills (tax planning, auditing, compliance, etc.)
- **Qualification Matching**: Prioritizes jobs mentioning CPA, CA, Chartered Accountant credentials
- **Industry Alignment**: Focuses on public practice, professional services, and corporate roles
- **Experience Level Matching**: Targets senior and mid-level positions appropriate for 5+ years experience
- **Location Optimization**: Melbourne-focused with VIC-wide opportunities

## 📋 User Profile Matching

The system is optimized for professionals with:
- **5+ years experience** in financial accounting, auditing, tax planning, and compliance
- **CPA Australia membership** and Chartered Accountant qualifications
- **Key skills** in financial analysis, reporting, budgeting, ERP implementation
- **Preferred job titles** like Business Services Accountant, Tax Accountant, Senior Accountant
- **Industry preferences** for public practice and professional services firms

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Airtable account (optional, for cloud storage)
- SMTP email account (optional, for notifications)

### Installation Steps

1. **Clone or download the project files**
   ```bash
   # Ensure you have all required files:
   # - melbourne_accounting_jobs.py
   # - job_notification_system.py
   # - requirements.txt
   # - README.md
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (optional, for enhanced features)

   Create a `.env` file in the project directory:
   ```bash
   # Airtable Integration (Optional)
   AIRTABLE_API_KEY=your_airtable_api_key_here
   AIRTABLE_BASE_ID=your_airtable_base_id_here

   # Email Notifications (Optional)
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_app_password_here
   USER_EMAIL=your_email@gmail.com
   USER_NAME=Your Name

   # Dashboard Configuration (Optional)
   DASHBOARD_PORT=8080
   ```

## 📖 Usage

### Basic Usage

1. **Run the job scraper**
   ```bash
   python melbourne_accounting_jobs.py
   ```

   This will:
   - Scrape accounting/finance jobs from multiple sources
   - Filter and score jobs based on your profile
   - Save results to `melbourne_accounting_jobs.csv`
   - Optionally save to Airtable if configured

2. **View results**
   - Check `melbourne_accounting_jobs.csv` for all matching jobs
   - Jobs are sorted by match score (highest first)
   - Includes contact emails, salary information, and matching criteria

### Advanced Usage with Notifications and Dashboard

1. **Run the complete system**
   ```bash
   python job_notification_system.py
   ```

   This will:
   - Scrape for new jobs
   - Send email notifications (if configured)
   - Launch the web dashboard
   - Track application status

2. **Access the dashboard**
   - Open your browser and go to `http://localhost:8080`
   - View job matches, application status, and statistics
   - Mark jobs as applied, update status, export data

## 📊 Job Matching Algorithm

### Scoring Criteria

Jobs are scored on a scale of 0-1 based on:

1. **Job Title Match (30% weight)**
   - Exact title matches: 1.0
   - Partial title matches: 0.7
   - Related titles: 0.5

2. **Skills Match (25% weight)**
   - Financial accounting, auditing, tax planning: 1.5x weight
   - Compliance, BAS, GST: 1.3x weight
   - General skills: 1.0x weight

3. **Qualifications Match (20% weight)**
   - CPA, CA, Chartered Accountant mentions
   - Weighted by relevance to your profile

4. **Industry Match (15% weight)**
   - Public practice, professional services focus
   - Corporate and consulting opportunities

5. **Experience Level Match (10% weight)**
   - Senior, experienced, 5+ years indicators

### Minimum Match Threshold
- Only jobs with 30%+ match score are included
- Top matches typically score 70%+

## 🎯 Supported Job Titles

The system searches for these specific titles:
- Business Services Accountant
- Tax Accountant
- Senior Accountant
- Financial Accountant
- Assistant Accountant
- Management Accountant
- Public Practice Accountant
- BAS Accountant
- Compliance Accountant
- Client Services Accountant
- Tax Consultant
- Audit Associate
- Graduate Accountant
- Payroll Accountant
- GST Specialist

## 🔧 Configuration

### Customizing Your Profile

Edit the `UserProfile` class in `melbourne_accounting_jobs.py`:

```python
user_profile = UserProfile(
    experience_years=5,
    key_skills=[
        'financial accounting', 'auditing', 'tax planning', 'compliance',
        'financial analysis', 'financial reporting', 'budgeting', 'forecasting',
        'accounts payable', 'accounts receivable', 'general ledger', 'month-end close',
        'ERP implementation', 'client relationship management'
    ],
    qualifications=['CPA', 'CA', 'Chartered Accountant', 'CPA Australia'],
    preferred_titles=[
        'Business Services Accountant', 'Tax Accountant', 'Senior Accountant',
        'Financial Accountant', 'Assistant Accountant', 'Management Accountant',
        'Public Practice Accountant', 'BAS Accountant', 'Compliance Accountant',
        'Client Services Accountant'
    ],
    industries=[
        'public practice', 'professional services', 'accounting firm',
        'financial services', 'consulting', 'corporate'
    ]
)
```

### Search Term Customization

Modify the `search_terms` list in `MelbourneAccountingJobScraper`:

```python
self.search_terms = [
    'accountant Melbourne', 'tax accountant Melbourne', 'CPA Melbourne',
    'chartered accountant Melbourne', 'financial accountant Melbourne',
    'business services accountant Melbourne', 'senior accountant Melbourne'
]
```

## 📧 Email Notifications Setup

### Gmail Setup
1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password: https://support.google.com/accounts/answer/185833
3. Use the App Password (not your regular password) in `SMTP_PASSWORD`

### Environment Variables
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_16_character_app_password
USER_EMAIL=your_email@gmail.com
USER_NAME=Your Professional Name
```

## 📋 Airtable Integration

1. **Create an Airtable account**: https://airtable.com
2. **Create a new base** for job tracking
3. **Get your API key**: https://airtable.com/api
4. **Get your Base ID** from the Airtable API documentation URL

### Required Airtable Fields
Create these columns in your Airtable base:
- Job ID (Single line text)
- Title (Single line text)
- Company (Single line text)
- Location (Single line text)
- URL (URL)
- Description (Long text)
- Emails (Long text)
- Match Score (Number)
- Matching Skills (Long text)
- Matching Qualifications (Long text)
- Date Posted (Date)
- Salary Min (Number)
- Salary Max (Number)
- Job Type (Single line text)
- Status (Single select: New, Applied, Interviewing, Offer, Rejected)
- Applied (Checkbox)
- Date Added (Date)
- Notes (Long text)

## 🖥️ Dashboard Features

The web dashboard provides:
- **Summary Statistics**: Total jobs, applied count, average match score
- **Job Listings**: Sortable table with all matching jobs
- **Status Tracking**: Mark jobs as applied, update status
- **Export Functionality**: Download jobs as CSV
- **API Access**: JSON API for integrations

### Dashboard API Endpoints
- `GET /` - Main dashboard page
- `GET /api/jobs` - JSON list of all jobs
- `GET /api/export_csv` - Download jobs as CSV
- `POST /api/update_status` - Update job application status

## 🔄 Automation

### Scheduled Running

**Linux/Mac:**
```bash
# Edit crontab
crontab -e

# Add daily job scraping (runs at 9 AM daily)
0 9 * * * cd /path/to/project && python melbourne_accounting_jobs.py

# Add weekly notification system (runs Sundays at 10 AM)
0 10 * * 0 cd /path/to/project && python job_notification_system.py
```

**Windows Task Scheduler:**
1. Create a new task in Task Scheduler
2. Set trigger for daily/weekly execution
3. Action: Start a program
4. Program: `python`
5. Arguments: `melbourne_accounting_jobs.py`
6. Start in: `/path/to/project`

## 🚨 Troubleshooting

### Common Issues

1. **No jobs found**
   - Check your internet connection
   - Verify job sites aren't blocking the scraper
   - Try reducing the `max_results` parameter

2. **Email notifications not working**
   - Verify SMTP credentials
   - Check if Gmail is blocking "less secure apps"
   - Use App Password instead of regular password

3. **Airtable integration failing**
   - Verify API key and Base ID
   - Check Airtable field names match exactly
   - Ensure Airtable base is not read-only

4. **Dashboard not loading**
   - Check if port 8080 is available
   - Verify Python path and dependencies
   - Check firewall settings

### Logging

The system creates detailed logs in `job_scraper.log`:
- `INFO` level: General progress and results
- `WARNING` level: Non-critical issues
- `ERROR` level: Failed operations

## 📈 Performance Tips

1. **Optimal Search Frequency**
   - Run daily for best results (new jobs are posted frequently)
   - Avoid running more than every 4 hours to prevent rate limiting

2. **Result Limits**
   - Start with `max_results=100` for comprehensive coverage
   - Increase to `max_results=200` if you want broader results

3. **Filtering Optimization**
   - The 30% match threshold filters out poor matches
   - Adjust threshold in `process_and_filter_jobs()` if needed

## 🔒 Privacy & Security

- **No Personal Data Storage**: System only stores job-related information
- **Secure Email**: Uses TLS encryption for email notifications
- **API Security**: Airtable API uses secure token-based authentication
- **Local Processing**: All job analysis happens locally on your machine

## 🤝 Contributing

To improve the system:

1. **Add New Job Sites**: Extend the `scrape_jobs()` function
2. **Enhance Matching Algorithm**: Improve scoring in `JobMatcher` class
3. **Add New Features**: Email templates, SMS notifications, etc.

## 📄 License

This project is created for educational and personal use. Please respect the terms of service of job websites and ensure compliance with applicable laws.

## 🆘 Support

For issues or questions:
1. Check the logs in `job_scraper.log`
2. Verify all environment variables are set correctly
3. Test individual components separately
4. Check if job sites have changed their structure

---

**Happy Job Hunting! 🎯**

This system will help you find the best accounting and finance opportunities in Melbourne that match your CPA-qualified, tax and compliance-focused background. The intelligent matching algorithm ensures you only see the most relevant positions, saving you time and helping you focus on the opportunities that matter most to your career progression.
