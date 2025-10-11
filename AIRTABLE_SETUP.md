# Airtable Setup Guide for Melbourne Accounting Jobs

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
