# Gmail Setup Guide for Job Notifications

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
