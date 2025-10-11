#!/usr/bin/env python3
"""
Melbourne Accounting & Finance Job Scraper and Recommendation System

This script scrapes accounting and finance job listings from multiple sources,
filters and scores them based on the user's professional profile, extracts emails,
implements deduplication, and integrates with Airtable for storage and tracking.

Author: Kilo Code
Date: 2025-10-11
"""

import os
import re
import json
import csv
import hashlib
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

import pandas as pd
import numpy as np
from jobspy import scrape_jobs

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('job_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class UserProfile:
    """User's professional profile for job matching"""
    experience_years: int = 5
    key_skills: List[str] = None
    qualifications: List[str] = None
    preferred_titles: List[str] = None
    industries: List[str] = None
    location: str = "Melbourne, VIC, Australia"

    def __post_init__(self):
        if self.key_skills is None:
            self.key_skills = [
                'financial accounting', 'auditing', 'tax planning', 'compliance',
                'financial analysis', 'financial reporting', 'budgeting', 'forecasting',
                'accounts payable', 'accounts receivable', 'general ledger', 'month-end close'
            ]
        if self.qualifications is None:
            self.qualifications = ['CPA', 'CA', 'Chartered Accountant', 'CPA Australia']
        if self.preferred_titles is None:
            self.preferred_titles = [
                'Business Services Accountant', 'Tax Accountant', 'Senior Accountant',
                'Financial Accountant', 'Assistant Accountant', 'Management Accountant',
                'Public Practice Accountant', 'BAS Accountant', 'Compliance Accountant',
                'Client Services Accountant'
            ]
        if self.industries is None:
            self.industries = [
                'public practice', 'professional services', 'accounting firm',
                'financial services', 'consulting', 'corporate'
            ]


@dataclass
class JobMatch:
    """Represents a scored job match"""
    job_id: str
    title: str
    company: str
    location: str
    url: str
    description: str
    emails: List[str]
    match_score: float
    matching_skills: List[str]
    matching_qualifications: List[str]
    date_posted: str
    salary_min: float = None
    salary_max: float = None
    job_type: str = None


class EmailExtractor:
    """Extracts email addresses from job descriptions"""

    # Common email patterns
    EMAIL_PATTERNS = [
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        r'[A-Za-z0-9._%+-]+\s*\[\s*at\s*\]\s*[A-Za-z0-9.-]+\s*\[\s*dot\s*\]\s*[A-Za-z]{2,}',
        r'[A-Za-z0-9._%+-]+\s*@\s*[A-Za-z0-9.-]+\s*\.\s*[A-Za-z]{2,}',
    ]

    @classmethod
    def extract_emails(cls, text: str) -> List[str]:
        """Extract email addresses from text"""
        if not text:
            return []

        emails = []
        text_lower = str(text).lower()

        # Extract standard email patterns
        for pattern in cls.EMAIL_PATTERNS:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                # Convert obfuscated emails back to proper format
                email = cls._normalize_email(match)
                if email and cls._is_valid_email(email):
                    emails.append(email)

        return list(set(emails))  # Remove duplicates

    @classmethod
    def _normalize_email(cls, email: str) -> str:
        """Convert obfuscated email formats to proper email"""
        email = email.lower().strip()

        # Handle [at] and [dot] obfuscations
        email = email.replace('[at]', '@').replace('[dot]', '.')
        email = email.replace(' at ', '@').replace(' dot ', '.')

        # Remove extra spaces around @ and .
        email = re.sub(r'\s*@\s*', '@', email)
        email = re.sub(r'\s*\.\s*', '.', email)

        return email

    @classmethod
    def _is_valid_email(cls, email: str) -> bool:
        """Check if email is valid format"""
        pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
        return re.match(pattern, email) is not None


class JobMatcher:
    """Scores and matches jobs against user profile"""

    def __init__(self, user_profile: UserProfile):
        self.user_profile = user_profile
        self.skill_weights = {
            'tax': 1.5,
            'audit': 1.4,
            'compliance': 1.3,
            'financial accounting': 1.2,
            'management accounting': 1.1,
            'bas': 1.3,
            'gst': 1.2,
            'payroll': 1.0,
            'bookkeeping': 0.9,
            'accounts payable': 0.9,
            'accounts receivable': 0.9
        }

    def calculate_match_score(self, job: Dict) -> Tuple[float, List[str], List[str]]:
        """Calculate how well a job matches the user's profile"""
        title = str(job.get('title', '')).lower()
        description = str(job.get('description', '')).lower()
        company = str(job.get('company', '')).lower()

        # Title matching (highest weight)
        title_score = self._calculate_title_score(title)

        # Skills matching
        skill_score, matching_skills = self._calculate_skill_score(description)

        # Qualifications matching
        qual_score, matching_qualifications = self._calculate_qualification_score(description)

        # Industry matching
        industry_score = self._calculate_industry_score(description, company)

        # Experience level matching
        experience_score = self._calculate_experience_score(description)

        # Combine scores with weights
        total_score = (
            title_score * 0.3 +
            skill_score * 0.25 +
            qual_score * 0.2 +
            industry_score * 0.15 +
            experience_score * 0.1
        )

        return total_score, matching_skills, matching_qualifications

    def _calculate_title_score(self, title: str) -> float:
        """Score based on job title match"""
        title_lower = str(title).lower()

        # Exact matches get highest score
        for preferred_title in self.user_profile.preferred_titles:
            if str(preferred_title).lower() in title_lower:
                return 1.0

        # Partial matches get medium score
        title_words = set(title_lower.split())
        for preferred_title in self.user_profile.preferred_titles:
            preferred_words = set(str(preferred_title).lower().split())
            if preferred_words.intersection(title_words):
                return 0.7

        # Related titles get lower score
        related_keywords = ['accountant', 'accounting', 'finance', 'financial', 'tax', 'audit']
        if any(keyword in title_lower for keyword in related_keywords):
            return 0.5

        return 0.0

    def _calculate_skill_score(self, description: str) -> Tuple[float, List[str]]:
        """Score based on skills match"""
        description_str = str(description)
        matching_skills = []
        total_skill_score = 0.0

        for skill in self.user_profile.key_skills:
            skill_lower = str(skill).lower()
            if skill_lower in description_str:
                matching_skills.append(skill)

                # Apply skill weighting
                try:
                    skill_key = str(skill_lower)
                    if skill_key in self.skill_weights:
                        weight = self.skill_weights[skill_key]
                        if isinstance(weight, (int, float)):
                            total_skill_score += weight
                        else:
                            total_skill_score += 1.0
                    else:
                        total_skill_score += 1.0
                except (TypeError, AttributeError, KeyError):
                    total_skill_score += 1.0

        # Normalize score (max possible score is sum of all weights)
        try:
            if self.skill_weights and isinstance(self.skill_weights, dict):
                total_weight = 0.0
                for k, v in self.skill_weights.items():
                    try:
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            total_weight += float(v)
                    except (TypeError, ValueError):
                        continue
                max_possible_score = total_weight if total_weight > 0 else 1.0
                normalized_score = min(total_skill_score / max_possible_score, 1.0) if max_possible_score > 0 else 0.0
            else:
                normalized_score = 0.0
        except (TypeError, AttributeError):
            normalized_score = 0.0

        return normalized_score, matching_skills

        return normalized_score, matching_skills

    def _calculate_qualification_score(self, description: str) -> Tuple[float, List[str]]:
        """Score based on qualifications match"""
        description_str = str(description)
        matching_qualifications = []

        for qual in self.user_profile.qualifications:
            qual_lower = str(qual).lower()
            if qual_lower in description_str:
                matching_qualifications.append(qual)

        # Score based on number of qualifications found
        qual_count = len(matching_qualifications)
        profile_qual_count = len(self.user_profile.qualifications)
        score = min(qual_count / profile_qual_count, 1.0) if profile_qual_count > 0 else 0.0
        return score, matching_qualifications

    def _calculate_industry_score(self, description: str, company: str) -> float:
        """Score based on industry match"""
        combined_text = f"{str(description)} {str(company)}"

        # Check for industry keywords
        industry_matches = 0
        for industry in self.user_profile.industries:
            if str(industry).lower() in combined_text:
                industry_matches += 1

        industry_count = len(self.user_profile.industries)
        return min(industry_matches / industry_count, 1.0) if industry_count > 0 else 0.0

    def _calculate_experience_score(self, description: str) -> float:
        """Score based on experience level match"""
        description_str = str(description)

        # Look for experience indicators
        experience_indicators = [
            'senior', 'experienced', '5+ years', 'experienced professional',
            'mid-level', 'intermediate', '3-5 years'
        ]

        matches = 0
        for indicator in experience_indicators:
            if indicator in description_str:
                matches += 1

        return min(matches / 3, 1.0)  # Normalize to max of 3 indicators


class JobDeduplicator:
    """Handles job deduplication based on various criteria"""

    def __init__(self, storage_file: str = 'seen_jobs.json'):
        self.storage_file = storage_file
        self.seen_jobs = self._load_seen_jobs()

    def _load_seen_jobs(self) -> Dict[str, Dict]:
        """Load previously seen jobs from storage"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not load seen jobs file: {e}")
                return {}
        return {}

    def _save_seen_jobs(self):
        """Save seen jobs to storage"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.seen_jobs, f, indent=2)
        except IOError as e:
            logger.error(f"Could not save seen jobs file: {e}")

    def _generate_job_hash(self, job: Dict) -> str:
        """Generate a unique hash for a job"""
        # Create a unique identifier based on key job attributes
        key_attrs = f"{job.get('title', '')}|{job.get('company', '')}|{job.get('location', '')}"
        return hashlib.md5(key_attrs.encode()).hexdigest()

    def is_duplicate(self, job: Dict) -> bool:
        """Check if job is a duplicate"""
        job_hash = self._generate_job_hash(job)

        # Check if we've seen this exact job before
        if job_hash in self.seen_jobs:
            return True

        # Check for similar jobs based on title, company, and location
        title = job.get('title', '').lower()
        company = job.get('company', '').lower()
        location = job.get('location', '').lower()

        for seen_hash, seen_job in self.seen_jobs.items():
            seen_title = seen_job.get('title', '').lower()
            seen_company = seen_job.get('company', '').lower()
            seen_location = seen_job.get('location', '').lower()

            # Consider it a duplicate if title and company match
            if (title == seen_title and company == seen_company):
                return True

        return False

    def mark_job_seen(self, job: Dict):
        """Mark a job as seen"""
        job_hash = self._generate_job_hash(job)
        self.seen_jobs[job_hash] = {
            'title': job.get('title', ''),
            'company': job.get('company', ''),
            'location': job.get('location', ''),
            'url': job.get('job_url', ''),
            'first_seen': datetime.now().isoformat()
        }
        self._save_seen_jobs()


class AirtableManager:
    """Manages integration with Airtable for job storage"""

    def __init__(self, api_key: str, base_id: str, table_name: str = 'Jobs'):
        self.api_key = api_key
        self.base_id = base_id
        self.table_name = table_name
        self.base_url = f"https://api.airtable.com/v0/{base_id}/{table_name}"

    def create_job_record(self, job_match: JobMatch) -> Optional[str]:
        """Create a new job record in Airtable"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        data = {
            'fields': {
                'Job ID': job_match.job_id,
                'Title': job_match.title,
                'Company': job_match.company,
                'Location': job_match.location,
                'URL': job_match.url,
                'Description': job_match.description[:1000],  # Truncate long descriptions
                'Emails': ', '.join(job_match.emails) if job_match.emails else '',
                'Match Score': job_match.match_score,
                'Matching Skills': ', '.join(job_match.matching_skills),
                'Matching Qualifications': ', '.join(job_match.matching_qualifications),
                'Date Posted': job_match.date_posted,
                'Salary Min': job_match.salary_min,
                'Salary Max': job_match.salary_max,
                'Job Type': job_match.job_type,
                'Status': 'New',
                'Applied': False,
                'Date Added': datetime.now().isoformat()
            }
        }

        try:
            import requests
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            record_id = response.json().get('id')
            logger.info(f"Created Airtable record {record_id} for job: {job_match.title}")
            return record_id
        except Exception as e:
            logger.error(f"Failed to create Airtable record: {e}")
            return None


class MelbourneAccountingJobScraper:
    """Main class for scraping and processing Melbourne accounting jobs"""

    def __init__(self, user_profile: UserProfile, airtable_manager: Optional[AirtableManager] = None):
        self.user_profile = user_profile
        self.airtable_manager = airtable_manager
        self.matcher = JobMatcher(user_profile)
        self.deduplicator = JobDeduplicator()
        self.email_extractor = EmailExtractor()

        # Job search configuration
        self.job_titles = [
            'Accountant', 'Tax Accountant', 'Business Services Accountant',
            'Senior Accountant', 'Financial Accountant', 'Assistant Accountant',
            'Management Accountant', 'Public Practice Accountant', 'BAS Accountant',
            'Compliance Accountant', 'Client Services Accountant', 'Tax Consultant',
            'Audit Associate', 'Graduate Accountant', 'Business Services Graduate',
            'Payroll Accountant', 'Payroll Specialist', 'Compliance Accountant',
            'BAS Specialist', 'GST Specialist', 'Tax Compliance Officer',
            'Accounts and Taxation Executive'
        ]

        self.search_terms = [
            'accountant Melbourne', 'tax accountant Melbourne', 'CPA Melbourne',
            'chartered accountant Melbourne', 'financial accountant Melbourne',
            'business services accountant Melbourne', 'senior accountant Melbourne'
        ]

    def scrape_jobs(self, max_results: int = 100) -> pd.DataFrame:
        """Scrape jobs from multiple sources"""
        logger.info("Starting job scraping process...")

        all_jobs = []

        # Scrape from multiple sources
        for search_term in self.search_terms[:3]:  # Limit to first 3 for demo
            logger.info(f"Searching for: {search_term}")

            try:
                jobs = scrape_jobs(
                    site_name=["indeed", "linkedin", "google"],
                    search_term=search_term,
                    location="Melbourne, VICTORIA, Australia",
                    results_wanted=min(50, max_results // len(self.search_terms)),
                    hours_old=72,  # Only recent jobs
                    country_indeed='AUSTRALIA',
                )

                if not jobs.empty:
                    all_jobs.append(jobs)
                    logger.info(f"Found {len(jobs)} jobs for '{search_term}'")

            except Exception as e:
                logger.error(f"Error scraping jobs for '{search_term}': {e}")
                continue

        if all_jobs:
            combined_jobs = pd.concat(all_jobs, ignore_index=True)
            logger.info(f"Total jobs scraped: {len(combined_jobs)}")
            return combined_jobs
        else:
            logger.warning("No jobs found")
            return pd.DataFrame()

    def process_and_filter_jobs(self, jobs_df: pd.DataFrame) -> List[JobMatch]:
        """Process scraped jobs and filter based on user profile"""
        logger.info("Processing and filtering jobs...")

        matched_jobs = []

        for _, job in jobs_df.iterrows():
            # Skip duplicates
            job_dict = job.to_dict()
            if self.deduplicator.is_duplicate(job_dict):
                logger.debug(f"Skipping duplicate job: {job.get('title', 'Unknown')}")
                continue

            # Extract emails from description
            description = job.get('description', '')
            # Ensure description is a string, not a float or other type
            if isinstance(description, float):
                description = str(description) if not (pd.isna(description) or description != description) else ''
            elif description is None:
                description = ''
            else:
                description = str(description)

            emails = self.email_extractor.extract_emails(description)

            # Calculate match score
            match_score, matching_skills, matching_qualifications = self.matcher.calculate_match_score(job_dict)

            # Only include jobs with minimum match score
            if match_score >= 0.3:  # 30% minimum match threshold
                job_match = JobMatch(
                    job_id=job.get('id', f"unknown_{len(matched_jobs)}"),
                    title=job.get('title', 'Unknown Title'),
                    company=job.get('company', 'Unknown Company'),
                    location=job.get('location', 'Melbourne, Australia'),
                    url=job.get('job_url', ''),
                    description=description[:500] + '...' if len(description) > 500 else description,
                    emails=emails,
                    match_score=round(match_score, 3),
                    matching_skills=matching_skills,
                    matching_qualifications=matching_qualifications,
                    date_posted=str(job.get('date_posted', 'Unknown')),
                    salary_min=job.get('min_amount'),
                    salary_max=job.get('max_amount'),
                    job_type=job.get('job_type')
                )

                matched_jobs.append(job_match)

                # Mark as seen to avoid duplicates in future runs
                self.deduplicator.mark_job_seen(job_dict)

        # Sort by match score (highest first)
        matched_jobs.sort(key=lambda x: x.match_score, reverse=True)

        logger.info(f"Found {len(matched_jobs)} matching jobs")
        return matched_jobs

    def save_to_airtable(self, matched_jobs: List[JobMatch]) -> int:
        """Save matched jobs to Airtable"""
        if not self.airtable_manager:
            logger.warning("No Airtable manager configured")
            return 0

        saved_count = 0
        for job_match in matched_jobs:
            record_id = self.airtable_manager.create_job_record(job_match)
            if record_id:
                saved_count += 1

        logger.info(f"Saved {saved_count} jobs to Airtable")
        return saved_count

    def save_to_csv(self, matched_jobs: List[JobMatch], filename: str = 'melbourne_accounting_jobs.csv'):
        """Save matched jobs to CSV file"""
        if not matched_jobs:
            logger.warning("No jobs to save")
            return

        # Convert to list of dictionaries
        jobs_data = [asdict(job) for job in matched_jobs]

        # Create DataFrame and save to CSV
        df = pd.DataFrame(jobs_data)

        # Reorder columns for better readability
        columns = ['job_id', 'title', 'company', 'location', 'match_score',
                  'matching_skills', 'matching_qualifications', 'emails',
                  'url', 'description', 'date_posted', 'salary_min', 'salary_max', 'job_type']

        df = df[[col for col in columns if col in df.columns]]

        df.to_csv(filename, index=False)
        logger.info(f"Saved {len(matched_jobs)} jobs to {filename}")

    def run_full_scraping_pipeline(self, max_results: int = 100) -> List[JobMatch]:
        """Run the complete scraping and processing pipeline"""
        logger.info("Starting full job scraping pipeline...")

        # Step 1: Scrape jobs
        jobs_df = self.scrape_jobs(max_results)

        if jobs_df.empty:
            logger.warning("No jobs scraped. Exiting pipeline.")
            return []

        # Step 2: Process and filter jobs
        matched_jobs = self.process_and_filter_jobs(jobs_df)

        if not matched_jobs:
            logger.warning("No jobs matched the user's profile criteria.")
            return []

        # Step 3: Save to Airtable (if configured)
        if self.airtable_manager:
            self.save_to_airtable(matched_jobs)

        # Step 4: Save to CSV
        self.save_to_csv(matched_jobs)

        logger.info(f"Pipeline completed successfully. Found {len(matched_jobs)} matching jobs.")
        return matched_jobs


def main():
    """Main function to run the job scraper"""
    logger.info("Melbourne Accounting Jobs Scraper Starting...")

    # Define user profile based on the provided information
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

    # Initialize Airtable manager (optional - requires API key)
    airtable_api_key = os.getenv('AIRTABLE_API_KEY')
    airtable_base_id = os.getenv('AIRTABLE_BASE_ID')

    airtable_manager = None
    if airtable_api_key and airtable_base_id:
        airtable_manager = AirtableManager(airtable_api_key, airtable_base_id)
        logger.info("Airtable integration enabled")
    else:
        logger.warning("Airtable credentials not found. Jobs will only be saved to CSV.")

    # Initialize and run the scraper
    scraper = MelbourneAccountingJobScraper(user_profile, airtable_manager)

    try:
        matched_jobs = scraper.run_full_scraping_pipeline(max_results=150)

        if matched_jobs:
            logger.info("Top 5 matching jobs:")
            for i, job in enumerate(matched_jobs[:5], 1):
                logger.info(f"{i}. {job.title} at {job.company} (Score: {job.match_score:.3f})")
                if job.emails:
                    logger.info(f"   Contact: {', '.join(job.emails[:2])}")  # Show first 2 emails
        else:
            logger.info("No matching jobs found.")

    except Exception as e:
        logger.error(f"Error running scraping pipeline: {e}")
        raise


if __name__ == "__main__":
    main()