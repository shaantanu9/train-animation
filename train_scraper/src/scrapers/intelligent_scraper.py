#!/usr/bin/env python3
"""
Intelligent Train Data Scraper

This script intelligently scrapes train data for all trains in trainNumber.txt,
handling dates properly, using proxies and user agents to avoid bans, and
providing a complete automated workflow.
"""

import requests
import json
import time
import random
import re
from datetime import datetime, timedelta
from urllib.parse import urlencode
import threading
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
import os
from typing import List, Dict, Optional, Tuple

try:
    from src.utils.anti_ban_manager import get_request_manager
except ImportError:
    # Fallback for when running outside the package structure
    get_request_manager = None


class IntelligentTrainScraper:
    """Intelligent scraper with anti-ban measures and smart date handling"""

    def __init__(self, max_workers: int = 3):
        self.max_workers = max_workers
        self.session = requests.Session()

        # Setup logging
        self.setup_logging()

        # Initialize components
        self.user_agents = self.load_user_agents()
        self.proxies = self.load_proxies()
        self.train_numbers = self.load_train_numbers()

        # Rate limiting
        self.request_delay = (1, 3)  # Random delay between 1-3 seconds
        self.last_request_time = 0

        # Anti-ban system
        self.request_manager = get_request_manager() if get_request_manager else None
        self.use_anti_ban = self.request_manager is not None

        # Statistics
        self.stats = {
            'total_trains': len(self.train_numbers),
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'retries': 0,
            'start_time': datetime.now()
        }

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            filename='train_scraper.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

    def load_user_agents(self) -> List[str]:
        """Load diverse user agents to avoid detection"""
        return [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (iPad; CPU OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1'
        ]

    def load_proxies(self) -> List[str]:
        """Load proxy list (you can add more proxies here)"""
        # Free proxies - replace with paid proxies for production
        return [
            None,  # Direct connection
            # Add more proxies here if available
            # 'http://proxy1.example.com:8080',
            # 'http://proxy2.example.com:8080',
        ]

    def load_train_numbers(self) -> List[str]:
        """Load train numbers from file"""
        train_numbers = []
        try:
            with open('trainNumber.txt', 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract train numbers using regex
            matches = re.findall(r'"(\d{5})-', content)
            train_numbers = list(set(matches))  # Remove duplicates
            train_numbers.sort()

            self.logger.info(f"Loaded {len(train_numbers)} unique train numbers")
            return train_numbers

        except Exception as e:
            self.logger.error(f"Error loading train numbers: {e}")
            return []

    def get_random_user_agent(self) -> str:
        """Get random user agent"""
        return random.choice(self.user_agents)

    def get_random_proxy(self) -> Optional[str]:
        """Get random proxy"""
        proxy = random.choice(self.proxies)
        return {'http': proxy, 'https': proxy} if proxy else None

    def apply_rate_limiting(self):
        """Apply rate limiting to avoid being banned"""
        current_time = time.time()
        time_diff = current_time - self.last_request_time

        if time_diff < self.request_delay[0]:
            sleep_time = random.uniform(*self.request_delay)
            self.logger.debug(".2f")
            time.sleep(sleep_time)

        self.last_request_time = time.time()

    def find_next_available_date(self, train_no: str, start_date: datetime = None) -> Optional[str]:
        """Find the next date when the train is available"""
        if start_date is None:
            start_date = datetime.now()

        # Try next 7 days
        for i in range(7):
            check_date = start_date + timedelta(days=i)
            date_str = check_date.strftime('%d-%b-%Y')

            self.logger.debug(f"Checking train {train_no} for date {date_str}")

            # Quick check if train runs on this date
            if self.check_train_availability(train_no, date_str):
                return date_str

        return None

    def check_train_availability(self, train_no: str, date_str: str) -> bool:
        """Quick check if train is available on given date"""
        try:
            # Make a lightweight request to check availability
            response = self.make_request(train_no, date_str, lightweight=True)

            if response and response.get('success'):
                # Check if response contains actual train data (not error page)
                content = response.get('content', '')
                if len(content) > 10000 and 'Train Running' in content:
                    return True

            return False

        except Exception as e:
            self.logger.debug(f"Error checking availability for {train_no}: {e}")
            return False

    def make_request(self, train_no: str, date_str: str, max_retries: int = 3,
                    lightweight: bool = False) -> Optional[Dict]:
        """Make HTTP request with retries and anti-ban measures"""

        # Use advanced anti-ban system if available
        if self.use_anti_ban and self.request_manager:
            return self._make_request_with_anti_ban(train_no, date_str, lightweight)
        else:
            return self._make_request_legacy(train_no, date_str, max_retries, lightweight)

    def _make_request_with_anti_ban(self, train_no: str, date_str: str, lightweight: bool = False) -> Optional[Dict]:
        """Make request using advanced anti-ban system"""
        url = "https://enquiry.indianrail.gov.in/mntes/tr"
        params = {
            'opt': 'TrainRunning',
            'subOpt': 'FindRunningInstance'
        }

        # Format train number
        formatted_train = f"{train_no:0>5}-" + "+" * 50

        data = {
            'lan': 'en',
            'jDate': date_str,
            'trainNo': formatted_train
        }

        self.logger.debug(f"🚀 Making request for train {train_no} with anti-ban protection")

        # Use the advanced request manager
        response = self.request_manager.make_request(
            url=url,
            method='POST',
            params=params,
            data=data
        )

        if response and response.status_code == 200:
            return {
                'success': True,
                'status_code': response.status_code,
                'content': response.text,
                'train_no': train_no,
                'date': date_str,
                'attempt': 1,  # Anti-ban system handles retries internally
                'anti_ban': True
            }
        elif response:
            self.logger.warning(f"HTTP {response.status_code} for train {train_no}")
            return {
                'success': False,
                'train_no': train_no,
                'date': date_str,
                'error': f'HTTP {response.status_code}',
                'anti_ban': True
            }
        else:
            return {
                'success': False,
                'train_no': train_no,
                'date': date_str,
                'error': 'Request failed',
                'anti_ban': True
            }

    def _make_request_legacy(self, train_no: str, date_str: str, max_retries: int = 3,
                           lightweight: bool = False) -> Optional[Dict]:
        """Legacy request method with basic anti-ban measures"""

        for attempt in range(max_retries):
            try:
                # Apply rate limiting
                self.apply_rate_limiting()

                # Rotate user agent and proxy
                headers = self.get_headers()
                proxy = self.get_random_proxy()

                url = "https://enquiry.indianrail.gov.in/mntes/tr"
                params = {
                    'opt': 'TrainRunning',
                    'subOpt': 'FindRunningInstance'
                }

                # Format train number
                formatted_train = f"{train_no:0>5}-" + "+" * 50

                data = {
                    'lan': 'en',
                    'jDate': date_str,
                    'trainNo': formatted_train
                }

                self.logger.debug(f"Requesting train {train_no} for {date_str} (attempt {attempt + 1})")

                response = self.session.post(
                    url,
                    params=params,
                    data=data,
                    headers=headers,
                    proxies=proxy,
                    timeout=30,
                    verify=False  # Skip SSL verification for some proxies
                )

                if response.status_code == 200:
                    return {
                        'success': True,
                        'status_code': response.status_code,
                        'content': response.text,
                        'train_no': train_no,
                        'date': date_str,
                        'attempt': attempt + 1,
                        'anti_ban': False
                    }
                else:
                    self.logger.warning(f"HTTP {response.status_code} for train {train_no}")

            except Exception as e:
                self.logger.warning(f"Request failed for train {train_no} (attempt {attempt + 1}): {e}")

            # Exponential backoff
            if attempt < max_retries - 1:
                delay = (2 ** attempt) * random.uniform(1, 2)
                self.logger.debug(".2f")
                time.sleep(delay)

        return {
            'success': False,
            'train_no': train_no,
            'date': date_str,
            'error': f'Failed after {max_retries} attempts',
            'anti_ban': False
        }

    def get_headers(self) -> Dict:
        """Get headers with random user agent"""
        return {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9',
            'Cache-Control': 'max-age=0',
            'Connection': 'keep-alive',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://enquiry.indianrail.gov.in',
            'Referer': 'https://enquiry.indianrail.gov.in/mntes/',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': self.get_random_user_agent(),
            'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"'
        }

    def process_single_train(self, train_no: str) -> Dict:
        """Process a single train with intelligent date handling"""
        self.logger.info(f"Processing train {train_no}")

        # Try today's date first
        today = datetime.now()
        date_str = today.strftime('%d-%b-%Y')

        # Check if train runs today
        response = self.make_request(train_no, date_str)

        if response and response.get('success'):
            self.stats['successful'] += 1
            return response
        else:
            # Find next available date
            available_date = self.find_next_available_date(train_no, today)

            if available_date:
                self.logger.info(f"Train {train_no} available on {available_date}")
                response = self.make_request(train_no, available_date)

                if response and response.get('success'):
                    self.stats['successful'] += 1
                    response['original_date'] = date_str
                    response['available_date'] = available_date
                    return response

        # Failed to get data
        self.stats['failed'] += 1
        return {
            'success': False,
            'train_no': train_no,
            'error': 'No available dates found'
        }

    def process_all_trains(self, output_dir: str = 'train_data') -> Dict:
        """Process all trains using multi-threading"""
        os.makedirs(output_dir, exist_ok=True)

        self.logger.info(f"Starting processing of {len(self.train_numbers)} trains")

        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_train = {
                executor.submit(self.process_single_train, train_no): train_no
                for train_no in self.train_numbers
            }

            # Process completed tasks
            for future in as_completed(future_to_train):
                train_no = future_to_train[future]
                try:
                    result = future.result()
                    results.append(result)

                    # Update progress
                    self.stats['processed'] += 1

                    if self.stats['processed'] % 100 == 0:
                        self.print_progress()

                    # Save individual result
                    if result.get('success'):
                        self.save_individual_result(result, output_dir)

                except Exception as e:
                    self.logger.error(f"Error processing train {train_no}: {e}")
                    self.stats['failed'] += 1

        # Save summary
        self.save_summary(results, output_dir)
        self.print_final_stats()

        return {
            'results': results,
            'stats': self.stats
        }

    def save_individual_result(self, result: Dict, output_dir: str):
        """Save individual train result"""
        train_no = result['train_no']
        date = result.get('date', 'unknown')

        filename = f"{output_dir}/train_{train_no}_{date.replace('-', '_')}.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving {filename}: {e}")

    def save_summary(self, results: List[Dict], output_dir: str):
        """Save processing summary"""
        summary = {
            'stats': self.stats,
            'processed_at': datetime.now().isoformat(),
            'results_summary': {
                'successful_trains': [r['train_no'] for r in results if r.get('success')],
                'failed_trains': [r['train_no'] for r in results if not r.get('success')]
            }
        }

        filename = f"{output_dir}/processing_summary.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving summary: {e}")

    def print_progress(self):
        """Print current progress"""
        progress = (self.stats['processed'] / self.stats['total_trains']) * 100
        elapsed = datetime.now() - self.stats['start_time']
        eta = elapsed / (self.stats['processed'] / self.stats['total_trains']) - elapsed

        print(f"Progress: {self.stats['processed']}/{self.stats['total_trains']} "
              ".1f"
              f"Successful: {self.stats['successful']}, "
              f"Failed: {self.stats['failed']}, "
              f"ETA: {eta.seconds // 60}min")

    def print_final_stats(self):
        """Print final statistics"""
        total_time = datetime.now() - self.stats['start_time']
        success_rate = (self.stats['successful'] / self.stats['total_trains']) * 100

        print("\n" + "="*60)
        print("🎯 FINAL STATISTICS")
        print("="*60)
        print(f"Total Trains: {self.stats['total_trains']}")
        print(f"Processed: {self.stats['processed']}")
        print(f"Successful: {self.stats['successful']}")
        print(f"Failed: {self.stats['failed']}")
        print(".1f")
        print(f"Total Time: {total_time.seconds // 60} minutes")
        print(f"Average Time per Train: {total_time.seconds / self.stats['processed']:.2f} seconds")
        print("="*60)

    def test_connection(self) -> bool:
        """Test connection and basic functionality"""
        print("🔍 Testing connection...")

        # Test with a known train
        test_train = "01139"
        response = self.make_request(test_train, datetime.now().strftime('%d-%b-%Y'))

        if response and response.get('success'):
            print("✅ Connection test successful!")
            return True
        else:
            print("❌ Connection test failed!")
            return False


def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description='Intelligent Train Data Scraper')
    parser.add_argument('--workers', type=int, default=3, help='Number of worker threads')
    parser.add_argument('--output-dir', default='train_data', help='Output directory')
    parser.add_argument('--test', action='store_true', help='Test connection only')
    parser.add_argument('--max-trains', type=int, help='Limit number of trains to process')

    args = parser.parse_args()

    # Create scraper
    scraper = IntelligentTrainScraper(max_workers=args.workers)

    if args.test:
        # Test connection
        success = scraper.test_connection()
        exit(0 if success else 1)

    # Load train numbers
    if args.max_trains:
        scraper.train_numbers = scraper.train_numbers[:args.max_trains]
        scraper.stats['total_trains'] = len(scraper.train_numbers)

    print(f"🚂 Starting intelligent train data scraping...")
    print(f"📊 Trains to process: {len(scraper.train_numbers)}")
    print(f"👥 Workers: {args.workers}")
    print(f"📁 Output directory: {args.output_dir}")
    print("-" * 60)

    # Process all trains
    results = scraper.process_all_trains(args.output_dir)

    print("\n✅ Scraping completed!")
    print(f"📁 Check {args.output_dir} for results")


if __name__ == "__main__":
    main()
