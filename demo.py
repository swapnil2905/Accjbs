#!/usr/bin/env python3
"""
Demo script for Melbourne Accounting Jobs System

This script demonstrates how to use the job scraping and recommendation system.
Run this to see the system in action with a smaller dataset for testing.

SLACK INTEGRATION:
Set SLACK_WEBHOOK_URL environment variable to enable Slack notifications.
Example: export SLACK_WEBHOOK_URL='https://hooks.slack.com/services/YOUR/WEBHOOK/URL'
"""

import os
import sys
import json
import requests
from typing import List, Dict
from melbourne_accounting_jobs import MelbourneAccountingJobScraper, UserProfile
from job_notification_system import JobDashboard

def main():
    print("🧮 Melbourne Accounting Jobs System - Demo")
    print("=" * 50)

    # Create user profile based on your background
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

    print("✅ User Profile Configured:")
    print(f"   Experience: {user_profile.experience_years}+ years")
    print(f"   Qualifications: {', '.join(user_profile.qualifications[:3])}...")
    print(f"   Target Titles: {len(user_profile.preferred_titles)} positions")
    print(f"   Key Skills: {len(user_profile.key_skills)} competencies")
    print()

    # Initialize the scraper
    scraper = MelbourneAccountingJobScraper(user_profile)

    print("🔍 Starting job scraping...")
    print("   Searching: accountant Melbourne, tax accountant Melbourne, CPA Melbourne")
    print("   Sources: Indeed, LinkedIn, Google Jobs")
    print("   Location: Melbourne, VICTORIA, Australia")
    print()

    try:
        # Run the scraper with limited results for demo
        matched_jobs = scraper.run_full_scraping_pipeline(max_results=50)

        # If no jobs found, try with a lower match threshold for demo purposes
        if not matched_jobs:
            print("🔄 No jobs found with current criteria, trying with lower threshold...")
            # Temporarily lower the threshold by modifying the scraper's minimum score
            original_threshold = 0.3
            scraper.matcher.__class__._calculate_match_score = lambda self, job: self._calculate_match_score_with_threshold(job, 0.1)
            matched_jobs = scraper.run_full_scraping_pipeline(max_results=50)

        print(f"🎉 Found {len(matched_jobs)} matching jobs!")
        print()

        if matched_jobs:
            # Show top 5 matches
            print("🏆 TOP 5 MATCHES:")
            print("-" * 50)

            for i, job in enumerate(matched_jobs[:5], 1):
                print(f"{i}. {job.title}")
                print(f"   Company: {job.company}")
                print(f"   Location: {job.location}")
                print(f"   Match Score: {job.match_score:.1%}")
                print(f"   Posted: {job.date_posted}")

                if job.salary_min and job.salary_max:
                    print(f"   Salary: ${job.salary_min:,}-${job.salary_max:,}")

                if job.emails:
                    print(f"   Contact: {', '.join(job.emails[:2])}")

                if job.matching_skills:
                    print(f"   Matching Skills: {', '.join(job.matching_skills[:3])}")

                print(f"   URL: {job.url}")
                print()

            # Show summary statistics
            print("📊 SUMMARY STATISTICS:")
            print("-" * 30)
            total_jobs = len(matched_jobs)
            high_matches = len([j for j in matched_jobs if j.match_score >= 0.7])
            medium_matches = len([j for j in matched_jobs if 0.4 <= j.match_score < 0.7])
            avg_score = sum(j.match_score for j in matched_jobs) / total_jobs

            print(f"Total Matches: {total_jobs}")
            print(f"High Quality (70%+): {high_matches}")
            print(f"Medium Quality (40-69%): {medium_matches}")
            print(f"Average Match Score: {avg_score:.1%}")
            print()

            # Show jobs with emails
            jobs_with_emails = [j for j in matched_jobs if j.emails]
            if jobs_with_emails:
                print(f"📧 Jobs with Contact Emails: {len(jobs_with_emails)}")
                for job in jobs_with_emails[:3]:
                    print(f"   • {job.title} at {job.company}")
                print()

        else:
            print("No matching jobs found. This could be due to:")
            print("• No jobs currently available")
            print("• Internet connection issues")
            print("• Job site blocking")
            print()

        # Send to Slack if webhook is configured
        slack_webhook_url = os.getenv('SLACK_WEBHOOK_URL')
        if slack_webhook_url:
            print("📱 Sending results to Slack...")
            if send_slack_webhook(slack_webhook_url, matched_jobs, user_profile):
                print("✅ Slack notification sent!")
            else:
                print("❌ Failed to send Slack notification")
                # Show preview even if sending failed
                show_slack_preview(matched_jobs, user_profile)
        else:
            print("📱 No Slack webhook configured, showing preview instead:")
            show_slack_preview(matched_jobs, user_profile)

        # Show next steps
        print("🚀 NEXT STEPS:")
        print("-" * 20)
        print("1. Check 'melbourne_accounting_jobs.csv' for full results")
        print("2. Set up email notifications in .env file")
        print("3. Configure Airtable integration for cloud storage")
        print("4. Run 'python job_notification_system.py' for dashboard")
        print("5. Schedule daily runs for continuous monitoring")
        print()

        print("💡 TIPS:")
        print("-" * 10)
        print("• Run this daily to catch new job postings")
        print("• Focus on jobs with 70%+ match scores")
        print("• Use the contact emails for direct applications")
        print("• Update your profile in the script for better matches")
        print()

    except Exception as e:
        print(f"❌ Error running demo: {e}")
        print("Please check your internet connection and try again.")
        return 1

    print("✅ Demo completed successfully!")
    return 0


def format_slack_message(matched_jobs: List, user_profile: UserProfile) -> Dict:
    """Format job results for Slack webhook"""

    # Count jobs by match quality
    high_quality = len([j for j in matched_jobs if j.match_score >= 0.7])
    medium_quality = len([j for j in matched_jobs if 0.4 <= j.match_score < 0.7])
    total_jobs = len(matched_jobs)

    # Calculate average score
    avg_score = sum(j.match_score for j in matched_jobs) / total_jobs if total_jobs > 0 else 0

    # Create Slack message blocks
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "🧮 Melbourne Accounting Jobs - Daily Update"
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Found {total_jobs} matching jobs* for your profile!\n• *{high_quality} High Quality* (70%+ match)\n• *{medium_quality} Medium Quality* (40-69% match)\n• *Average Match Score:* {avg_score:.1%}"
            }
        }
    ]

    # Add top matches
    if matched_jobs:
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*🏆 TOP MATCHES*"
            }
        })

        # Show top 5 matches
        for i, job in enumerate(matched_jobs[:5], 1):
            # Determine match quality emoji
            if job.match_score >= 0.7:
                quality_emoji = "🔥"
            elif job.match_score >= 0.4:
                quality_emoji = "⭐"
            else:
                quality_emoji = "📊"

            # Format salary if available
            salary_text = ""
            if job.salary_min and job.salary_max:
                salary_text = f"\n💰 ${job.salary_min:,}-${job.salary_max:,}"

            # Format contact info if available
            contact_text = ""
            if job.emails:
                contact_text = f"\n📧 {', '.join(job.emails[:2])}"

            # Format matching skills
            skills_text = ""
            if job.matching_skills:
                skills_text = f"\n🛠️ {', '.join(job.matching_skills[:3])}"

            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{i}. {quality_emoji} {job.title}*\n🏢 {job.company}\n📍 {job.location}\n🎯 Match: {job.match_score:.1%}{salary_text}{contact_text}{skills_text}\n🔗 {job.url}"
                }
            })

    # Add summary with jobs that have emails
    jobs_with_emails = [j for j in matched_jobs if j.emails]
    if jobs_with_emails:
        email_list = "\n".join([f"• {job.title} at {job.company}" for job in jobs_with_emails[:3]])
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*📧 Jobs with Contact Emails ({len(jobs_with_emails)}):*\n{email_list}"
            }
        })

    # Add action buttons (using text instead of file:// URLs for Slack compatibility)
    blocks.append({
        "type": "section",
        "text": {
            "type": "mrkdwn",
            "text": "*🔗 Quick Actions:*\n• View Full CSV: `melbourne_accounting_jobs.csv`\n• Dashboard: `http://localhost:8080`"
        }
    })

    # Add footer
    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": f"💡 *Tip:* Focus on jobs with 70%+ match scores for best results. Run daily for fresh opportunities! | Generated for {user_profile.experience_years}+ years experience"
            }
        ]
    })

    return {
        "text": f"Melbourne Accounting Jobs Update - {total_jobs} new matches found!",
        "blocks": blocks
    }


def send_slack_webhook(webhook_url: str, matched_jobs: List, user_profile: UserProfile) -> bool:
    """Send formatted job results to Slack webhook"""
    if not webhook_url:
        print("❌ No Slack webhook URL provided")
        return False

    slack_message = format_slack_message(matched_jobs, user_profile)

    try:
        response = requests.post(
            webhook_url,
            json=slack_message,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        print("✅ Job results sent to Slack successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to send to Slack: {e}")
        return False


def create_sample_jobs():
    """Create sample job data for demonstration"""
    from melbourne_accounting_jobs import JobMatch

    sample_jobs = [
        JobMatch(
            job_id="sample_1",
            title="Senior Tax Accountant",
            company="Big 4 Accounting Firm",
            location="Melbourne CBD, VIC",
            url="https://example.com/job1",
            description="Great opportunity for experienced tax accountant...",
            emails=["tax.jobs@big4.com"],
            match_score=0.85,
            matching_skills=["tax planning", "compliance", "financial analysis"],
            matching_qualifications=["CPA", "CA"],
            date_posted="2025-10-10",
            salary_min=90000,
            salary_max=120000,
            job_type="Full-time"
        ),
        JobMatch(
            job_id="sample_2",
            title="Business Services Accountant",
            company="Mid-tier Accounting Practice",
            location="South Melbourne, VIC",
            url="https://example.com/job2",
            description="Join our growing business services team...",
            emails=["careers@midtier.com.au"],
            match_score=0.72,
            matching_skills=["financial accounting", "budgeting", "client relationship management"],
            matching_qualifications=["CPA"],
            date_posted="2025-10-09",
            salary_min=75000,
            salary_max=95000,
            job_type="Full-time"
        ),
        JobMatch(
            job_id="sample_3",
            title="Financial Accountant",
            company="ASX Listed Company",
            location="Melbourne, VIC",
            url="https://example.com/job3",
            description="Corporate accounting role with great benefits...",
            emails=["hr@asxcompany.com"],
            match_score=0.68,
            matching_skills=["financial reporting", "month-end close", "compliance"],
            matching_qualifications=["CA"],
            date_posted="2025-10-08",
            salary_min=85000,
            salary_max=110000,
            job_type="Full-time"
        )
    ]
    return sample_jobs


def show_slack_preview(matched_jobs: List, user_profile: UserProfile):
    """Show what the Slack message would look like"""
    print("\n" + "="*60)
    print("📱 SLACK MESSAGE PREVIEW")
    print("="*60)

    slack_message = format_slack_message(matched_jobs, user_profile)

    print(f"📢 {slack_message['text']}\n")

    for block in slack_message['blocks']:
        if block['type'] == 'header':
            print(f"{'🔥 ' + block['text']['text']}")
            print("-" * 50)
        elif block['type'] == 'section' and 'text' in block:
            text = block['text']['text']
            # Convert Slack markdown to console-friendly format
            text = text.replace('*', '').replace('_', '')
            print(text)
            print()
        elif block['type'] == 'section' and 'Quick Actions' in block['text']['text']:
            print("🔗 Quick Actions: [View Full CSV] [Open Dashboard]")
            print()
        elif block['type'] == 'context':
            print(f"💡 {block['elements'][0]['text']}")

    print("\n" + "="*60)
    print("💡 To enable Slack notifications, set SLACK_WEBHOOK_URL environment variable")
    print("   Example: export SLACK_WEBHOOK_URL='https://hooks.slack.com/services/...'")
    print("="*60)


def demo_slack_formatting():
    """Demonstrate Slack formatting with sample data"""
    print("\n" + "🎭" * 30)
    print("🎭 DEMO: SLACK FORMATTING WITH SAMPLE DATA")
    print("🎭" * 30)

    # Create user profile
    user_profile = UserProfile(
        experience_years=5,
        key_skills=[
            'financial accounting', 'auditing', 'tax planning', 'compliance',
            'financial analysis', 'financial reporting', 'budgeting', 'forecasting'
        ],
        qualifications=['CPA', 'CA'],
        preferred_titles=['Senior Tax Accountant', 'Business Services Accountant'],
        industries=['public practice', 'professional services']
    )

    # Create sample jobs
    sample_jobs = create_sample_jobs()

    # Show Slack preview with sample data
    show_slack_preview(sample_jobs, user_profile)

    print("\n🎭" * 30)
    print("✅ Demo completed! This is how job matches would appear in Slack.")
    print("🎭" * 30)

    # Also show the raw JSON structure for reference
    print("\n🔧 RAW SLACK WEBHOOK JSON STRUCTURE:")
    print("-" * 40)
    slack_message = format_slack_message(sample_jobs, user_profile)
    print(json.dumps(slack_message, indent=2))


def main_with_demo_option():
    """Main function with demo option"""
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_slack_formatting()
        return 0
    else:
        return main()


if __name__ == "__main__":
    exit_code = main_with_demo_option()
    sys.exit(exit_code)
