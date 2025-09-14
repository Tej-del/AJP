#!/usr/bin/env python3
"""
Fully Automated Job Application System with LinkedIn & Naukri Login Support
Takes any job keyword and automatically searches and applies for matching positions.

COMPLETE AUTOMATION - NO MANUAL INTERVENTION REQUIRED

Usage: python auto_job_applier.py "software engineer" --max-apps 10
       python auto_job_applier.py "data analyst" --location "remote" --max-apps 5
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import random
import pandas as pd
from datetime import datetime, timedelta
import re
import os
import logging
import argparse
from pathlib import Path
from typing import List, Dict, Optional
import threading
from concurrent.futures import ThreadPoolExecutor

# Selenium imports with error handling
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from webdriver_manager.chrome import ChromeDriverManager

    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("⚠️  Selenium not installed. Install with: pip install selenium webdriver-manager")

class FullyAutomatedJobBot:
    """
    Fully Automated Job Application Bot with LinkedIn & Naukri Login Support

    Features:
    - Takes ANY job keyword as input
    - Automatically logs into LinkedIn and Naukri accounts
    - Automatically searches multiple job boards
    - Applies to ALL relevant jobs without human intervention  
    - Handles form filling intelligently
    - Manages applications across sessions
    - Complete hands-off operation
    """

    def __init__(self, keyword: str, user_profile: Dict, settings: Dict = None):
        """
        Initialize the fully automated bot

        Args:
            keyword: Any job search keyword (e.g., "software engineer", "data analyst")
            user_profile: User's profile information including login credentials
            settings: Optional bot settings
        """
        self.keyword = keyword.lower().strip()
        self.user_profile = user_profile
        self.settings = settings or self.get_default_settings()

        # State tracking
        self.jobs_found = []
        self.jobs_applied = []
        self.jobs_failed = []
        self.application_count = 0
        self.session_start = datetime.now()

        # Setup components
        self.setup_logging()
        self.setup_session()
        self.setup_browser()

        self.logger.info(f"🚀 Initialized Fully Automated Job Bot for keyword: '{keyword}'")

    def get_default_settings(self) -> Dict:
        """Default bot settings for full automation"""
        return {
            'max_applications': 50,
            'max_applications_per_hour': 10,
            'min_delay_between_apps': 30,  # seconds
            'max_delay_between_apps': 120, # seconds
            'auto_submit': True,
            'skip_manual_review': True,
            'headless_browser': True,
            'parallel_searching': True,
            'max_search_pages': 10,
            'relevance_threshold': 3,  # Minimum score to apply
            'timeout_per_application': 300,  # 5 minutes max per app
            'retry_failed_apps': True,
            'save_progress': True
        }

    def setup_logging(self):
        """Setup comprehensive logging"""
        log_dir = Path("auto_job_logs")
        log_dir.mkdir(exist_ok=True)

        log_filename = f"auto_job_bot_{self.keyword.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / log_filename, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def setup_session(self):
        """Setup HTTP session for web requests"""
        self.session = requests.Session()

        # Rotate user agents for better success rate
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]

        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

    def setup_browser(self):
        """Setup Microsoft Edge browser with full automation settings"""
        if not SELENIUM_AVAILABLE:
            self.driver = None
            self.logger.warning("Selenium not available, running in limited mode")
            return

        try:
            # Chrome options for full automation
            options = ChromeOptions()
        
            if self.settings.get('headless_browser'):
                options.add_argument("--headless")
        
        # Anti-detection and automation settings
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-images")  # Faster loading

        # Initialize Chrome WebDriver
            service = ChromeService(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
        
        # Anti-detection measures
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            self.logger.info("✅ Chrome browser automation ready")

        except Exception as e:
            self.logger.error(f"❌ Chrome browser setup failed: {e}")
            self.driver = None

    def login_linkedin(self):
        """Login to LinkedIn account"""
        try:
            if not self.driver:
                self.logger.error("Browser driver not avilable for linkedin login")
                return False
                
                
            self.logger.info("🔐 Logging into LinkedIn...")
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for login form
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            
            # Fill credentials
            username_field = self.driver.find_element(By.ID, "username")
            password_field = self.driver.find_element(By.ID, "password")
            
            username_field.clear()
            username_field.send_keys(self.user_profile.get("linkedin_username", ""))
            time.sleep(random.uniform(1, 2))
            
            password_field.clear()
            password_field.send_keys(self.user_profile.get("linkedin_password", ""))
            time.sleep(random.uniform(1, 2))
            
            # Submit login
            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_button.click()
            
            # Wait for successful login (check for feed or profile)
            WebDriverWait(self.driver, 20).until(
                lambda driver: "/feed" in driver.current_url or "/in/" in driver.current_url
            )
            if "challenge" in self.driver.current_url:
                self.logger.warning("⚠️ LinkedIn requires verification - manual intervention needed")
                input("complete verfication in browser , then press enter to continue...")
                
            self.logger.info("✅ LinkedIn login successful")
            time.sleep(random.uniform(3, 5))
            
        except Exception as e:
            self.logger.error(f"❌ LinkedIn login failed: {e}")
            raise

    def login_naukri(self):
        """Login to Naukri.com account"""
        try:
            if not self.driver:
                self.logger.error("❌ Browser driver not available for Naukri login")
                return False
            self.logger.info("🔐 Logging into Naukri.com...")
            self.driver.get("https://www.naukri.com/nlogin/login")
            
            # Wait for login form
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "usernameField"))
            )
            
            # Fill credentials
            username_field = self.driver.find_element(By.ID, "usernameField")
            password_field = self.driver.find_element(By.ID, "passwordField")
            
            username_field.clear()
            username_field.send_keys(self.user_profile.get("naukri_username", ""))
            time.sleep(random.uniform(1, 2))
            
            password_field.clear()
            password_field.send_keys(self.user_profile.get("naukri_password", ""))
            time.sleep(random.uniform(1, 2))
            
            # Submit login
            login_button = self.driver.find_element(By.XPATH, "//button[contains(@class,'loginButton')]")
            login_button.click()
            
            # Wait for successful login (check for dashboard)
            WebDriverWait(self.driver, 15).until(
                lambda driver: "mynaukri" in driver.current_url.lower() or "dashboard" in driver.current_url.lower()
            )
            
            self.logger.info("✅ Naukri.com login successful")
            time.sleep(random.uniform(2, 4))
            
        except Exception as e:
            self.logger.error(f"❌ Naukri.com login failed: {e}")
            raise

    def search_all_platforms(self, location: str = "") -> List[Dict]:
        """
        Search ALL job platforms simultaneously for maximum coverage

        Args:
            location: Optional location filter

        Returns:
            List of all found jobs
        """
        all_jobs = []

        # Define search functions
        search_functions = [
            ("LinkedIn", self.search_linkedin_comprehensive),
            ("Indeed", self.search_indeed_comprehensive), 
            ("RemoteOK", self.search_remoteok_comprehensive),
            ("AngelList", self.search_angellist_comprehensive),
            ("Glassdoor", self.search_glassdoor_comprehensive),
            ("Naukri", self.search_naukri_comprehensive)
        ]

        if self.settings.get('parallel_searching', True):
            # Parallel searching for maximum speed
            with ThreadPoolExecutor(max_workers=3) as executor:
                futures = []
                for platform, search_func in search_functions:
                    future = executor.submit(self.safe_search, platform, search_func, location)
                    futures.append(future)

                # Collect results
                for future in futures:
                    platform_jobs = future.result()
                    all_jobs.extend(platform_jobs)
        else:
            # Sequential searching
            for platform, search_func in search_functions:
                platform_jobs = self.safe_search(platform, search_func, location)
                all_jobs.extend(platform_jobs)

        # Remove duplicates and filter
        unique_jobs = self.remove_duplicates(all_jobs)
        relevant_jobs = self.filter_by_relevance(unique_jobs)

        self.logger.info(f"🎯 Found {len(relevant_jobs)} relevant jobs for '{self.keyword}'")
        return relevant_jobs

    def safe_search(self, platform: str, search_func, location: str) -> List[Dict]:
        """Safely execute search function with error handling"""
        try:
            self.logger.info(f"🔍 Searching {platform} for '{self.keyword}'...")
            jobs = search_func(self.keyword, location)
            self.logger.info(f"✅ {platform}: Found {len(jobs)} jobs")
            return jobs
        except Exception as e:
            self.logger.error(f"❌ {platform} search failed: {e}")
            return []

    def search_linkedin_comprehensive(self, keyword: str, location: str = "") -> List[Dict]:
        """Comprehensive LinkedIn job search"""
        jobs = []
        base_url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"

        # Search multiple variations of the keyword
        search_variations = [
            keyword,
            keyword.replace(" ", "+"),
            f"{keyword} engineer",
            f"{keyword} specialist", 
            f"senior {keyword}",
            f"junior {keyword}"
        ]

        for variation in search_variations[:3]:  # Limit to avoid rate limits
            params = {
                'keywords': variation,
                'location': location,
                'trk': 'public_jobs_jobs-search-bar_search-submit',
                'start': '0'
            }

            max_pages = min(self.settings.get('max_search_pages', 5), 5)

            for page in range(max_pages):
                params['start'] = str(page * 10)
                
                try:
                    response = self.session.get(base_url, params=params, timeout=10)
                    if response.status_code != 200:
                        break

                    soup = BeautifulSoup(response.content, 'html.parser')
                    job_cards = soup.find_all('li')

                    page_jobs = 0
                    for card in job_cards:
                        job_data = self.extract_linkedin_job(card)
                        if job_data and self.is_relevant_job(job_data):
                            job_data['source'] = 'LinkedIn'
                            job_data['search_keyword'] = variation
                            jobs.append(job_data)
                            page_jobs += 1

                    if page_jobs == 0:
                        break

                    # Rate limiting
                    time.sleep(random.uniform(2, 4))

                except Exception as e:
                    self.logger.warning(f"LinkedIn page {page} failed: {e}")
                    break

        return jobs

    def search_naukri_comprehensive(self, keyword: str, location: str = "") -> List[Dict]:
        """Comprehensive Naukri.com job search"""
        jobs = []
        
        if not self.driver:
            return jobs
            
        try:
            # Navigate to Naukri jobs page
            search_url = f"https://www.naukri.com/{keyword.replace(' ', '-')}-jobs"
            if location:
                search_url += f"-in-{location.replace(' ', '-')}"
                
            self.driver.get(search_url)
            time.sleep(random.uniform(3, 5))

            # Search for job listings
            job_selectors = [
                '.srp-jobtuple-wrapper',
                '.jobTuple',
                '.row1',
                '[data-job-id]'
            ]

            job_cards = []
            for selector in job_selectors:
                try:
                    cards = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if cards:
                        job_cards = cards[:50]  # Limit results
                        break
                except:
                    continue

            for card in job_cards:
                try:
                    job_data = self.extract_naukri_job(card)
                    if job_data and self.is_relevant_job(job_data):
                        job_data['source'] = 'Naukri'
                        job_data['search_keyword'] = keyword
                        jobs.append(job_data)
                except:
                    continue

        except Exception as e:
            self.logger.warning(f"Naukri search failed: {e}")

        return jobs

    def search_indeed_comprehensive(self, keyword: str, location: str = "") -> List[Dict]:
        """Comprehensive Indeed job search using web scraping"""
        jobs = []
        base_url = "https://www.indeed.com/jobs"

        # Indeed specific search parameters  
        params = {
            'q': keyword,
            'l': location,
            'sort': 'date',
            'fromage': '7'  # Last 7 days
        }

        max_pages = min(self.settings.get('max_search_pages', 10), 10)

        for page in range(max_pages):
            params['start'] = page * 10

            try:
                # Add random delay and headers rotation
                time.sleep(random.uniform(3, 6))
                headers = self.session.headers.copy()
                headers['User-Agent'] = random.choice([
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                ])

                response = self.session.get(base_url, params=params, headers=headers, timeout=15)
                if response.status_code != 200:
                    self.logger.warning(f"Indeed returned status {response.status_code}")
                    break

                soup = BeautifulSoup(response.content, 'html.parser')

                # Multiple selectors for Indeed job cards
                job_selectors = [
                    'div[data-jk]',
                    '.job_seen_beacon',
                    '.result',
                    '.jobsearch-SerpJobCard'
                ]

                job_cards = []
                for selector in job_selectors:
                    cards = soup.select(selector)
                    if cards:
                        job_cards = cards
                        break

                page_jobs = 0
                for card in job_cards:
                    job_data = self.extract_indeed_job(card)
                    if job_data and self.is_relevant_job(job_data):
                        job_data['source'] = 'Indeed'
                        job_data['search_keyword'] = keyword
                        jobs.append(job_data)
                        page_jobs += 1

                if page_jobs == 0:
                    break

            except Exception as e:
                self.logger.warning(f"Indeed page {page} failed: {e}")
                break

        return jobs

    def search_remoteok_comprehensive(self, keyword: str, location: str = "") -> List[Dict]:
        """Search RemoteOK for remote positions"""
        jobs = []

        try:
            api_url = "https://remoteok.io/api"
            response = self.session.get(api_url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                job_listings = data[1:] if isinstance(data, list) and len(data) > 1 else []

                keyword_terms = keyword.lower().split()

                for job in job_listings:
                    title = job.get('position', '').lower()
                    company = job.get('company', '')
                    tags = [str(tag).lower() for tag in job.get('tags', [])]

                    # Check if job matches keyword
                    title_match = any(term in title for term in keyword_terms)
                    tag_match = any(any(term in tag for term in keyword_terms) for tag in tags)

                    if title_match or tag_match:
                        job_data = {
                            'title': job.get('position', 'Unknown'),
                            'company': company,
                            'location': 'Remote',
                            'url': f"https://remoteok.io/remote-jobs/{job.get('id', '')}",
                            'salary_min': job.get('salary_min'),
                            'salary_max': job.get('salary_max'),
                            'description': job.get('description', ''),
                            'tags': job.get('tags', []),
                            'source': 'RemoteOK',
                            'search_keyword': keyword,
                            'posted_date': job.get('date', ''),
                            'scraped_at': datetime.now().isoformat()
                        }

                        if self.is_relevant_job(job_data):
                            jobs.append(job_data)

                        # Limit results per platform
                        if len(jobs) >= 50:
                            break

        except Exception as e:
            self.logger.error(f"RemoteOK search failed: {e}")

        return jobs

    def search_angellist_comprehensive(self, keyword: str, location: str = "") -> List[Dict]:
        """Search AngelList/Wellfound for startup positions"""
        jobs = []
        # Placeholder for AngelList implementation
        self.logger.info("AngelList search - placeholder implementation")
        return jobs

    def search_glassdoor_comprehensive(self, keyword: str, location: str = "") -> List[Dict]:
        """Search Glassdoor for additional opportunities"""  
        jobs = []
        # Placeholder for Glassdoor implementation
        self.logger.info("Glassdoor search - placeholder implementation")
        return jobs

    def extract_linkedin_job(self, job_card) -> Optional[Dict]:
        """Extract job data from LinkedIn job card"""
        try:
            # Title extraction
            title_elem = job_card.find('h3') or job_card.find('a')
            title = title_elem.get_text(strip=True) if title_elem else ""

            # Company extraction
            company_elem = job_card.find('h4') or job_card.find('span', {'data-testid': 'company-name'})
            company = company_elem.get_text(strip=True) if company_elem else ""

            # Location extraction
            location_elem = job_card.find('span', class_='job-search-card__location')
            location = location_elem.get_text(strip=True) if location_elem else ""

            # URL extraction
            link_elem = job_card.find('a')
            job_url = link_elem.get('href', '') if link_elem else ""
            if job_url and not job_url.startswith('http'):
                job_url = "https://www.linkedin.com" + job_url

            if not title or not company:
                return None

            return {
                'title': title,
                'company': company,
                'location': location,
                'url': job_url,
                'description': '',
                'scraped_at': datetime.now().isoformat()
            }

        except Exception:
            return None

    def extract_naukri_job(self, job_card) -> Optional[Dict]:
        """Extract job data from Naukri job card"""
        try:
            # Title extraction
            title_elem = job_card.find_element(By.CSS_SELECTOR, '.title a, .jobTitle, h3 a')
            title = title_elem.text.strip() if title_elem else ""

            # Company extraction
            company_elem = job_card.find_element(By.CSS_SELECTOR, '.companyInfo .subTitle, .companyName')
            company = company_elem.text.strip() if company_elem else ""

            # Location extraction
            try:
                location_elem = job_card.find_element(By.CSS_SELECTOR, '.location .locationsContainer')
                location = location_elem.text.strip()
            except:
                location = ""

            # URL extraction
            try:
                url_elem = job_card.find_element(By.CSS_SELECTOR, '.title a, h3 a')
                job_url = url_elem.get_attribute('href')
            except:
                job_url = ""

            if not title or not company:
                return None

            return {
                'title': title,
                'company': company,
                'location': location,
                'url': job_url,
                'description': '',
                'scraped_at': datetime.now().isoformat()
            }

        except Exception:
            return None

    def extract_indeed_job(self, job_card) -> Optional[Dict]:
        """Extract job data from Indeed job card"""
        try:
            # Title extraction with multiple selectors
            title_selectors = [
                'h2 a[data-jk]',
                '.jobTitle a',
                'h2.jobTitle a',
                '[data-testid="job-title"] a'
            ]

            title = ""
            for selector in title_selectors:
                title_elem = job_card.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break

            # Company extraction
            company_selectors = [
                '.companyName',
                '[data-testid="company-name"]',
                'span.companyName a'
            ]

            company = ""
            for selector in company_selectors:
                company_elem = job_card.select_one(selector)
                if company_elem:
                    company = company_elem.get_text(strip=True)
                    break

            # Location extraction
            location_elem = job_card.select_one('[data-testid="job-location"], .companyLocation')
            location = location_elem.get_text(strip=True) if location_elem else ""

            # URL extraction
            url_elem = job_card.select_one('h2 a[data-jk], .jobTitle a')
            job_url = ""
            if url_elem and url_elem.get('href'):
                job_url = "https://www.indeed.com" + url_elem['href']

            # Summary extraction
            summary_elem = job_card.select_one('.summary, [data-testid="job-snippet"]')
            summary = summary_elem.get_text(strip=True) if summary_elem else ""

            if not title or not company:
                return None

            return {
                'title': title,
                'company': company,
                'location': location,
                'url': job_url,
                'description': summary,
                'scraped_at': datetime.now().isoformat()
            }

        except Exception:
            return None

    def is_relevant_job(self, job: Dict) -> bool:
        """Determine if job is relevant to the search keyword"""
        if not job:
            return False

        title = job.get('title', '').lower()
        description = job.get('description', '').lower()
        tags = [str(tag).lower() for tag in job.get('tags', [])]

        keyword_terms = self.keyword.lower().split()

        # Check title relevance (high weight)
        title_matches = sum(1 for term in keyword_terms if term in title)

        # Check description relevance (medium weight)  
        desc_matches = sum(1 for term in keyword_terms if term in description)

        # Check tags relevance (medium weight)
        tag_matches = sum(1 for term in keyword_terms for tag in tags if term in tag)

        # Calculate relevance score
        relevance_score = (title_matches * 3) + (desc_matches * 1) + (tag_matches * 2)

        # Store score in job data
        job['relevance_score'] = relevance_score

        return relevance_score >= self.settings.get('relevance_threshold', 3)

    def remove_duplicates(self, jobs: List[Dict]) -> List[Dict]:
        """Remove duplicate jobs based on title and company"""
        seen = set()
        unique_jobs = []

        for job in jobs:
            # Create unique identifier
            identifier = (
                job.get('title', '').lower().strip(),
                job.get('company', '').lower().strip()
            )

            if identifier not in seen and all(identifier):
                seen.add(identifier)
                unique_jobs.append(job)

        return unique_jobs

    def filter_by_relevance(self, jobs: List[Dict]) -> List[Dict]:
        """Filter jobs by relevance score"""
        relevant_jobs = [job for job in jobs if job.get('relevance_score', 0) >= self.settings.get('relevance_threshold', 3)]

        # Sort by relevance score
        relevant_jobs.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        return relevant_jobs

    def apply_to_all_jobs(self, jobs: List[Dict]) -> Dict:
        """
        Automatically apply to ALL relevant jobs

        Args:
            jobs: List of job dictionaries

        Returns:
            Dictionary with application statistics
        """
        if not jobs:
            return {'total': 0, 'applied': 0, 'failed': 0, 'skipped': 0}

        max_applications = min(len(jobs), self.settings.get('max_applications', 50))

        self.logger.info(f"🚀 Starting automatic application process for {max_applications} jobs")

        stats = {'total': max_applications, 'applied': 0, 'failed': 0, 'skipped': 0}

        for i, job in enumerate(jobs[:max_applications]):
            try:
                # Check rate limiting
                if not self.can_apply_now():
                    self.logger.warning("⏳ Rate limit reached, stopping applications")
                    stats['skipped'] = max_applications - i
                    break

                # Apply to job
                self.logger.info(f"📝 Applying to job {i+1}/{max_applications}: {job['title']} at {job['company']}")

                result = self.auto_apply_to_job(job)

                if result['success']:
                    stats['applied'] += 1
                    self.jobs_applied.append(result)
                    self.logger.info(f"✅ Successfully applied to {job['title']}")
                else:
                    stats['failed'] += 1
                    self.jobs_failed.append(result)
                    self.logger.warning(f"❌ Failed to apply to {job['title']}: {result['error']}")

                # Increment counter
                self.application_count += 1

                # Intelligent delay between applications
                delay = self.calculate_delay()
                self.logger.info(f"⏱️ Waiting {delay:.0f} seconds before next application...")
                time.sleep(delay)

            except Exception as e:
                self.logger.error(f"💥 Critical error applying to {job.get('title', 'unknown')}: {e}")
                stats['failed'] += 1
                continue

        return stats

    def auto_apply_to_job(self, job: Dict) -> Dict:
        """
        Automatically apply to a single job

        Args:
            job: Job dictionary

        Returns:
            Application result dictionary
        """
        if not self.driver:
            return {
                'success': False,
                'job': job,
                'error': 'Browser driver not available',
                'timestamp': datetime.now().isoformat()
            }

        try:
            # Navigate to job page
            self.driver.get(job['url'])
            time.sleep(random.uniform(2, 5))

            # Find and click apply button
            apply_success = self.find_and_click_apply_button()
            if not apply_success:
                return {
                    'success': False,
                    'job': job,
                    'error': 'Apply button not found or not clickable',
                    'timestamp': datetime.now().isoformat()
                }

            # Wait for application form
            time.sleep(random.uniform(2, 4))

            # Fill application form automatically
            form_success = self.auto_fill_application_form()
            if not form_success:
                return {
                    'success': False,
                    'job': job,
                    'error': 'Failed to fill application form',
                    'timestamp': datetime.now().isoformat()
                }

            # Submit application automatically
            if self.settings.get('auto_submit', True):
                submit_success = self.auto_submit_application()
                if submit_success:
                    return {
                        'success': True,
                        'job': job,
                        'status': 'submitted',
                        'timestamp': datetime.now().isoformat()
                    }
                else:
                    return {
                        'success': False,
                        'job': job,
                        'error': 'Failed to submit application',
                        'timestamp': datetime.now().isoformat()
                    }
            else:
                return {
                    'success': True,
                    'job': job,
                    'status': 'filled_not_submitted',
                    'timestamp': datetime.now().isoformat()
                }

        except Exception as e:
            return {
                'success': False,
                'job': job,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

    def find_and_click_apply_button(self) -> bool:
        """Find and click the apply button on job pages"""
        
        # wait a movement for page to load
        time.sleep(2)
        
        # Comprehensive list of apply button selectors
        apply_selectors = [
            # LinkedIn (logged in)
            "//button[contains(@aria-label, 'Apply')]",
            "//button[contains(text(), 'Easy Apply')]",
            "//button[contains(@class, 'jobs-apply-button')]",
            
            # linkedin (guest)
            "//a[contains(text(), 'Apply on company website')]",
            "//a[contains(@class, 'jobs-apply-button')]",
            
            # Indeed
            "//button[contains(text(), 'Apply now')]",
            "//a[contains(text(), 'Apply now')]",
            "//button[contains(@id, 'apply')]",

            # Naukri (logged in )
            "//button[contains(text(), 'Apply Now')]",
            "//div[contains@class, 'apply-button')]",
            "//a[contains(@class, 'apply')]",

            # General
            "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'apply')]",
            "//a[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'apply')]",
            "//input[@type='button'][contains(@value, 'Apply')]",
            "//input[@type='submit'][contains(@value, 'Apply')]",

            # By class names
            "//button[contains(@class, 'apply-button')]",
            "//button[contains(@class, 'btn-apply')]",
            "//a[contains(@class, 'apply-link')]"
        ]

        for i, selector in enumerate(apply_selectors):
            try:
                self.logger.info(f"Trying apply selector {i+1}: {selector}")

                # Wait for element to be clickable
                apply_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )

                # Scroll to button if needed
                self.driver.execute_script("arguments[0].scrollIntoView();", apply_button)
                time.sleep(1)

                # Click the button
                apply_button.click()
                
                self.logger.info(f"✅ Successfully clicked apply button with selector {i+1}")

                # Wait to see if application form appears
                time.sleep(2)
                return True

            except (TimeoutException, NoSuchElementException):
                continue
            except Exception as e:
                self.logger.warning(f"Error with selector {i+1}: {e}")
                continue
        self.logger.warning("❌ No apply button found with any selector")
        return False

    def auto_fill_application_form(self) -> bool:
        """Automatically fill out application forms"""
        try:
            filled_fields = 0

            # Define form field mappings
            field_mappings = {
                # Personal Information
                'first_name': self.user_profile.get('first_name', self.user_profile.get('name', '').split()[0]),
                'last_name': self.user_profile.get('last_name', ' '.join(self.user_profile.get('name', '').split()[1:])),
                'full_name': self.user_profile.get('name', ''),
                'email': self.user_profile.get('email', ''),
                'phone': self.user_profile.get('phone', ''),
                'address': self.user_profile.get('address', ''),
                'city': self.user_profile.get('city', ''),
                'state': self.user_profile.get('state', ''),
                'zip': self.user_profile.get('zip', ''),
                'country': self.user_profile.get('country', 'India'),

                # Professional Information
                'experience': self.user_profile.get('years_experience', '3'),
                'current_job': self.user_profile.get('current_job', ''),
                'previous_company': self.user_profile.get('previous_company', ''),
                'salary_expectation': self.user_profile.get('salary_expectation', ''),
                'availability': self.user_profile.get('availability', 'Immediate'),

                # Additional fields
                'linkedin': self.user_profile.get('linkedin_url', ''),
                'website': self.user_profile.get('website', ''),
                'portfolio': self.user_profile.get('portfolio_url', ''),
                'github': self.user_profile.get('github_url', '')
            }

            # Fill text fields
            for field_name, field_value in field_mappings.items():
                if not field_value:
                    continue

                success = self.fill_field_by_name(field_name, str(field_value))
                if success:
                    filled_fields += 1

            # Handle file uploads
            resume_uploaded = self.upload_resume()
            if resume_uploaded:
                filled_fields += 1

            cover_letter_uploaded = self.upload_cover_letter()
            if cover_letter_uploaded:
                filled_fields += 1

            # Fill text areas (cover letter, additional info)
            textarea_success = self.fill_text_areas()
            if textarea_success:
                filled_fields += 1

            # Handle dropdowns and checkboxes
            dropdown_success = self.handle_dropdowns_and_checkboxes()
            if dropdown_success:
                filled_fields += 1

            self.logger.info(f"📝 Successfully filled {filled_fields} form fields")
            return filled_fields > 0

        except Exception as e:
            self.logger.error(f"Error filling application form: {e}")
            return False

    def fill_field_by_name(self, field_name: str, field_value: str) -> bool:
        """Fill a form field by various possible names"""
        # Generate possible field selectors
        selectors = []

        # Name attribute selectors
        name_variations = [field_name, field_name.replace('_', '-'), field_name.replace('_', '')]
        for name in name_variations:
            selectors.extend([
                f"//input[@name='{name}']",
                f"//input[contains(@name, '{name}')]",
                f"//textarea[@name='{name}']",
                f"//textarea[contains(@name, '{name}')]"
            ])

        # ID attribute selectors
        for name in name_variations:
            selectors.extend([
                f"//input[@id='{name}']",
                f"//input[contains(@id, '{name}')]",
                f"//textarea[@id='{name}']",
                f"//textarea[contains(@id, '{name}')]"
            ])

        # Placeholder attribute selectors
        selectors.extend([
            f"//input[contains(@placeholder, '{field_name.replace('_', ' ')}')]",
            f"//textarea[contains(@placeholder, '{field_name.replace('_', ' ')}')]"
        ])

        # Try each selector
        for selector in selectors:
            try:
                element = self.driver.find_element(By.XPATH, selector)
                if element.is_displayed() and element.is_enabled():
                    element.clear()
                    element.send_keys(field_value)
                    time.sleep(random.uniform(0.5, 1.0))
                    return True
            except:
                continue

        return False

    def upload_resume(self) -> bool:
        """Upload resume file"""
        resume_path = self.user_profile.get('resume_path', '')
        if not resume_path or not os.path.exists(resume_path):
            return False

        file_selectors = [
            "//input[@type='file']",
            "//input[contains(@name, 'resume')]",
            "//input[contains(@name, 'cv')]",
            "//input[contains(@id, 'resume')]",
            "//input[contains(@id, 'cv')]",
            "//input[contains(@accept, '.pdf')]",
            "//input[contains(@accept, '.doc')]"
        ]

        for selector in file_selectors:
            try:
                file_input = self.driver.find_element(By.XPATH, selector)
                if file_input.is_displayed():
                    file_input.send_keys(resume_path)
                    time.sleep(2)
                    return True
            except:
                continue

        return False

    def upload_cover_letter(self) -> bool:
        """Upload cover letter file"""
        cover_letter_path = self.user_profile.get('cover_letter_path', '')
        if not cover_letter_path or not os.path.exists(cover_letter_path):
            return False

        file_selectors = [
            "//input[contains(@name, 'cover')]",
            "//input[contains(@name, 'letter')]",
            "//input[contains(@id, 'cover')]"
        ]

        for selector in file_selectors:
            try:
                file_input = self.driver.find_element(By.XPATH, selector)
                if file_input.is_displayed():
                    file_input.send_keys(cover_letter_path)
                    time.sleep(2)
                    return True
            except:
                continue

        return False

    def fill_text_areas(self) -> bool:
        """Fill text areas like cover letter or additional information"""
        cover_letter_text = self.generate_dynamic_cover_letter()

        textarea_selectors = [
            "//textarea[contains(@name, 'cover')]",
            "//textarea[contains(@name, 'letter')]",
            "//textarea[contains(@name, 'message')]",
            "//textarea[contains(@name, 'additional')]",
            "//textarea[contains(@name, 'why')]",
            "//textarea[contains(@placeholder, 'cover')]",
            "//textarea[contains(@placeholder, 'message')]"
        ]

        filled = False
        for selector in textarea_selectors:
            try:
                textarea = self.driver.find_element(By.XPATH, selector)
                if textarea.is_displayed() and textarea.is_enabled():
                    textarea.clear()
                    textarea.send_keys(cover_letter_text)
                    filled = True
                    time.sleep(1)
            except:
                continue

        return filled

    def handle_dropdowns_and_checkboxes(self) -> bool:
        """Handle dropdown menus and checkboxes"""
        handled = False

        # Handle common dropdowns
        dropdown_mappings = {
            'experience': self.user_profile.get('years_experience', '3-5 years'),
            'education': self.user_profile.get('education_level', "Bachelor's degree"),
            'availability': '2 weeks',
            'work_authorization': 'Yes',
            'willing_to_relocate': 'No'
        }

        for field_name, value in dropdown_mappings.items():
            success = self.select_dropdown_option(field_name, value)
            if success:
                handled = True

        # Handle checkboxes (privacy policy, terms, etc.)
        checkbox_selectors = [
            "//input[@type='checkbox'][contains(@name, 'terms')]",
            "//input[@type='checkbox'][contains(@name, 'privacy')]",
            "//input[@type='checkbox'][contains(@name, 'agree')]",
            "//input[@type='checkbox'][contains(@name, 'consent')]"
        ]

        for selector in checkbox_selectors:
            try:
                checkbox = self.driver.find_element(By.XPATH, selector)
                if checkbox.is_displayed() and not checkbox.is_selected():
                    checkbox.click()
                    handled = True
                    time.sleep(0.5)
            except:
                continue

        return handled

    def select_dropdown_option(self, field_name: str, option_text: str) -> bool:
        """Select option from dropdown"""
        dropdown_selectors = [
            f"//select[contains(@name, '{field_name}')]",
            f"//select[contains(@id, '{field_name}')]"
        ]

        for selector in dropdown_selectors:
            try:
                from selenium.webdriver.support.ui import Select
                dropdown_element = self.driver.find_element(By.XPATH, selector)
                select = Select(dropdown_element)

                # Try exact match first
                try:
                    select.select_by_visible_text(option_text)
                    return True
                except:
                    pass

                # Try partial match
                for option in select.options:
                    if option_text.lower() in option.text.lower():
                        select.select_by_visible_text(option.text)
                        return True

            except:
                continue

        return False

    def generate_dynamic_cover_letter(self) -> str:
        """Generate a dynamic cover letter based on the job and keyword"""
        templates = [
            f"""Dear Hiring Manager,

I am writing to express my strong interest in this {self.keyword} position. With {self.user_profile.get('years_experience', '3+')} years of experience in the field, I am confident that my skills and background make me an ideal candidate.

Key qualifications that align with this role:
• Proven experience in {self.keyword} 
• Strong technical and problem-solving abilities
• Excellent communication and teamwork skills
• Passion for continuous learning and professional growth

I am excited about the opportunity to contribute to your team and would welcome the chance to discuss how my experience can benefit your organization.

Thank you for your consideration.

Best regards,
{self.user_profile.get('name', 'Applicant')}""",

            f"""Hello,

I am very interested in the {self.keyword} opportunity with your company. My background includes {self.user_profile.get('years_experience', 'several years')} of hands-on experience in this field, and I am eager to bring my expertise to your team.

What I can offer:
• Deep knowledge and experience in {self.keyword}
• Track record of successful project delivery
• Strong analytical and technical skills
• Collaborative approach to problem-solving

I look forward to the opportunity to discuss how I can contribute to your continued success.

Sincerely,
{self.user_profile.get('name', 'Applicant')}""",

            f"""Dear Team,

I am applying for the {self.keyword} position because I believe my experience and skills are a perfect match for this role. Throughout my career, I have developed strong expertise in {self.keyword} and related technologies.

My experience includes:
• {self.user_profile.get('years_experience', '3+')} years in {self.keyword}
• Successful completion of multiple projects
• Strong foundation in relevant technologies and methodologies
• Commitment to delivering high-quality results

I am excited about the possibility of joining your team and contributing to your organization's goals.

Best regards,
{self.user_profile.get('name', 'Applicant')}"""
        ]

        return random.choice(templates)

    def auto_submit_application(self) -> bool:
        """Automatically submit the application"""
        submit_selectors = [
            "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'submit')]",
            "//input[@type='submit']",
            "//button[@type='submit']",
            "//button[contains(@class, 'submit')]",
            "//button[contains(text(), 'Send application')]",
            "//button[contains(text(), 'Apply now')]",
            "//button[contains(text(), 'Submit application')]"
        ]

        for selector in submit_selectors:
            try:
                submit_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )

                # Scroll to button
                self.driver.execute_script("arguments[0].scrollIntoView();", submit_button)
                time.sleep(1)

                # Click submit
                submit_button.click()

                # Wait for submission confirmation
                time.sleep(3)

                # Check for success indicators
                success_indicators = [
                    "application submitted",
                    "thank you",
                    "application received",
                    "successfully submitted"
                ]

                page_text = self.driver.page_source.lower()
                if any(indicator in page_text for indicator in success_indicators):
                    return True

                return True  # Assume success if no error

            except:
                continue

        return False

    def can_apply_now(self) -> bool:
        """Check if bot can apply now based on rate limiting"""
        now = datetime.now()

        # Check daily limit
        today_applications = len([app for app in self.jobs_applied 
                                if app['timestamp'].startswith(now.strftime('%Y-%m-%d'))])

        if today_applications >= self.settings.get('max_applications', 50):
            return False

        # Check hourly limit
        hour_ago = now - timedelta(hours=1)
        recent_applications = len([app for app in self.jobs_applied 
                                 if datetime.fromisoformat(app['timestamp']) > hour_ago])

        if recent_applications >= self.settings.get('max_applications_per_hour', 10):
            return False

        return True

    def calculate_delay(self) -> float:
        """Calculate intelligent delay between applications"""
        base_delay = random.uniform(
            self.settings.get('min_delay_between_apps', 30),
            self.settings.get('max_delay_between_apps', 120)
        )

        # Add extra delay based on recent activity
        recent_apps = len(self.jobs_applied[-5:])  # Last 5 applications
        if recent_apps >= 3:
            base_delay *= 1.5  # 50% longer delay

        # Add randomness to avoid detection
        randomness = random.uniform(0.8, 1.2)

        return base_delay * randomness

    def save_progress(self):
        """Save current progress to files"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Save found jobs
        if self.jobs_found:
            jobs_df = pd.DataFrame(self.jobs_found)
            jobs_filename = f"auto_jobs_found_{self.keyword.replace(' ', '_')}_{timestamp}.csv"
            jobs_df.to_csv(jobs_filename, index=False, encoding='utf-8')
            self.logger.info(f"💾 Saved {len(self.jobs_found)} found jobs to {jobs_filename}")

        # Save successful applications
        if self.jobs_applied:
            applied_df = pd.DataFrame(self.jobs_applied)
            applied_filename = f"auto_jobs_applied_{self.keyword.replace(' ', '_')}_{timestamp}.csv"
            applied_df.to_csv(applied_filename, index=False, encoding='utf-8')
            self.logger.info(f"💾 Saved {len(self.jobs_applied)} applications to {applied_filename}")

        # Save failed applications
        if self.jobs_failed:
            failed_df = pd.DataFrame(self.jobs_failed)
            failed_filename = f"auto_jobs_failed_{self.keyword.replace(' ', '_')}_{timestamp}.csv"
            failed_df.to_csv(failed_filename, index=False, encoding='utf-8')
            self.logger.info(f"💾 Saved {len(self.jobs_failed)} failed applications to {failed_filename}")

    def generate_final_report(self) -> str:
        """Generate comprehensive final report"""
        total_time = (datetime.now() - self.session_start).total_seconds() / 60

        report = f"""
🤖 FULLY AUTOMATED JOB APPLICATION BOT - FINAL REPORT
====================================================
Keyword: "{self.keyword}"
Session Duration: {total_time:.1f} minutes
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 APPLICATION STATISTICS
-------------------------
Jobs Found: {len(self.jobs_found)}
Applications Attempted: {len(self.jobs_applied) + len(self.jobs_failed)}
Successful Applications: {len(self.jobs_applied)}
Failed Applications: {len(self.jobs_failed)}"""

        if self.jobs_applied or self.jobs_failed:
            success_rate = (len(self.jobs_applied) / (len(self.jobs_applied) + len(self.jobs_failed))) * 100
            report += f"Success Rate: {success_rate:.1f}%\n"
        else:
            report += "Success Rate: N/A\n"

        report += f"""
🎯 TOP APPLIED POSITIONS
------------------------"""

        # Show top 10 successful applications
        for i, app in enumerate(self.jobs_applied[:10], 1):
            job = app.get('job', {})
            report += f"\n{i}. {job.get('title', 'Unknown')} at {job.get('company', 'Unknown')}"
            report += f"\n   Relevance: {job.get('relevance_score', 0)}, Status: {app.get('status', 'Unknown')}"

        if self.jobs_failed:
            report += f"\n\n❌ FAILED APPLICATIONS\n" + "-" * 22
            for i, failed in enumerate(self.jobs_failed[:5], 1):
                job = failed.get('job', {})
                report += f"\n{i}. {job.get('title', 'Unknown')} - {failed.get('error', 'Unknown error')}"

        report += f"\n\n📈 PERFORMANCE METRICS\n" + "-" * 22
        
        if self.jobs_applied or self.jobs_failed:
            avg_time = (total_time * 60) / (len(self.jobs_applied) + len(self.jobs_failed))
            report += f"\nAverage time per application: {avg_time:.0f} seconds"
        else:
            report += "\nNo applications completed"
            
        if total_time > 0:
            apps_per_minute = (len(self.jobs_applied) + len(self.jobs_failed)) / total_time
            report += f"\nApplications per minute: {apps_per_minute:.2f}"

        return report

    def cleanup(self):
        """Cleanup resources"""
        try:
            if hasattr(self, 'driver') and self.driver:
                self.driver.quit()
                self.logger.info("🔧 Browser driver closed")

            if hasattr(self, 'session'):
                self.session.close()
                self.logger.info("🔧 Session closed")

        except Exception as e:
            self.logger.warning(f"Cleanup warning: {e}")

    def run_full_automation(self, location: str = "") -> Dict:
        """
        Run the complete automation process

        Args:
            location: Optional location filter

        Returns:
            Final statistics dictionary
        """
        try:
            self.logger.info(f"🚀 Starting FULL AUTOMATION for keyword: '{self.keyword}'")
            #Debug: check if credentionals exits
            linkedin_user = self.user_profile.get("linkedin_username")
            naukri_user = self.user_profile.get("naukri_username")
            
            self.logger.info(f"LinkedIn username configured: {'yes' if linkedin_user else 'no'}")
            self.info(f"Naukri username configured: {'yes' if naukri_user else 'no'}")
            
            # Log in to accounts if credentials are present
            if linkedin_user and self.user_profile.get("linkedin_password"):
                self.logger.info("🔐 Attempting LinkedIn login...")
                self.login_linkedin()
            else:
                self.logger.warning("⚠️ LinkedIn credentials not found, skipping login")
            
            if naukri_user and self.user_profile.get("naukri_password"):
                self.logger.info("🔐 Attempting Naukri login...")
                self.login_naukri()
            else:
                self.logger.warning("⚠️ Naukri credentials not found, skipping login")

            # Step 1: Search all platforms
            self.logger.info("🔍 STEP 1: Searching all job platforms...")
            self.jobs_found = self.search_all_platforms(location)

            if not self.jobs_found:
                self.logger.warning("❌ No jobs found. Ending automation.")
                return {'status': 'no_jobs_found', 'total_jobs': 0, 'applications': 0}

            # Step 2: Apply to all relevant jobs
            self.logger.info(f"📝 STEP 2: Applying to {len(self.jobs_found)} jobs automatically...")
            stats = self.apply_to_all_jobs(self.jobs_found)

            # Step 3: Save progress
            self.logger.info("💾 STEP 3: Saving all data...")
            self.save_progress()

            # Step 4: Generate final report
            report = self.generate_final_report()
            self.logger.info(report)

            # Save report to file
            report_filename = f"auto_job_report_{self.keyword.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(report_filename, 'w', encoding='utf-8') as f:
                f.write(report)

            self.logger.info(f"📄 Final report saved to {report_filename}")

            return {
                'status': 'completed',
                'total_jobs_found': len(self.jobs_found),
                'applications_attempted': stats['total'],
                'applications_successful': stats['applied'],
                'applications_failed': stats['failed'],
                'success_rate': (stats['applied']/stats['total']*100) if stats['total'] > 0 else 0,
                'report_file': report_filename
            }

        except KeyboardInterrupt:
            self.logger.warning("⚠️ Automation interrupted by user")
            self.save_progress()
            return {'status': 'interrupted', 'progress_saved': True}

        except Exception as e:
            self.logger.error(f"💥 Critical error in automation: {e}")
            self.save_progress()
            return {'status': 'error', 'error': str(e), 'progress_saved': True}

        finally:
            self.cleanup()

def main():
    """Main entry point for the fully automated job bot"""
    parser = argparse.ArgumentParser(
        description='Fully Automated Job Application Bot - Apply to ANY job with ANY keyword',
        epilog='Example: python auto_job_applier.py "data scientist" --max-apps 20 --location "remote"'
    )

    parser.add_argument('keyword', help='Job search keyword (e.g., "software engineer", "marketing manager")')
    parser.add_argument('--location', default='', help='Job location (e.g., "New York", "remote")')
    parser.add_argument('--max-apps', type=int, default=10, help='Maximum applications to submit')
    parser.add_argument('--config', default='auto_config.json', help='Configuration file path')
    parser.add_argument('--headless', action='store_true', help='Run browser in headless mode')
    parser.add_argument('--fast', action='store_true', help='Use faster settings (higher risk)')

    args = parser.parse_args()

    # Load or create configuration
    try:
        if os.path.exists(args.config):
            with open(args.config, 'r', encoding='utf-8') as f:
                config = json.load(f)
                user_profile = config.get('user_profile', {})
                settings = config.get('settings', {})
        else:
            print(f"⚠️ Config file {args.config} not found. Using default profile.")
            user_profile = {
                'name': 'Job Seeker',
                'email': 'jobseeker@email.com',
                'phone': '+1234567890',
                'years_experience': '3+',
                'resume_path': '',
                'cover_letter_path': '',
                'linkedin_username': '',
                'linkedin_password': '',
                'naukri_username': '',
                'naukri_password': ''
            }
            settings = {}
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return 1

    # Apply command line overrides
    if not settings:
        settings = {}

    settings['max_applications'] = args.max_apps
    settings['headless_browser'] = args.headless

    if args.fast:
        settings.update({
            'min_delay_between_apps': 10,
            'max_delay_between_apps': 30,
            'max_applications_per_hour': 20
        })

    print(f"""
🤖 FULLY AUTOMATED JOB APPLICATION BOT
======================================
Keyword: "{args.keyword}"
Location: "{args.location or 'Any'}"
Max Applications: {args.max_apps}
Headless Mode: {args.headless}
Fast Mode: {args.fast}
""")

    # Confirm automation
    if not args.fast:
        confirm = input("⚠️ This will automatically apply to jobs without manual review. Continue? (yes/no): ")
        if confirm.lower() != 'yes':
            print("❌ Automation cancelled by user")
            return 0

    # Initialize and run bot
    try:
        bot = FullyAutomatedJobBot(args.keyword, user_profile, settings)
        result = bot.run_full_automation(args.location)

        print(f"""
✅ AUTOMATION COMPLETED
=======================
Status: {result.get('status', 'unknown')}
Jobs Found: {result.get('total_jobs_found', 0)}
Applications Sent: {result.get('applications_successful', 0)}
Success Rate: {result.get('success_rate', 0):.1f}%
""")

        if result.get('report_file'):
            print(f"📄 Detailed report: {result['report_file']}")

        return 0

    except Exception as e:
        print(f"💥 Critical error: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())