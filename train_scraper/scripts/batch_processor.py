#!/usr/bin/env python3
"""
Batch Processor for Train Data Scraping

Complete workflow for processing all trains with intelligent date handling,
proxy rotation, user agent rotation, and comprehensive error handling.
"""

import os
import json
import time
import random
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed, wait, FIRST_EXCEPTION
import logging
from typing import List, Dict, Optional, Tuple
import argparse

from intelligent_train_scraper import IntelligentTrainScraper
from proxy_manager import get_proxy_manager, setup_proxies
from user_agent_manager import get_user_agent_manager
from html_to_json_parser import TrainStatusParser


class BatchProcessor:
    """Comprehensive batch processor for train data"""

    def __init__(self, config: Dict = None):
        self.config = config or self.get_default_config()
        self.setup_components()
        self.setup_logging()
        self.stats = self.get_initial_stats()

    def get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
            'max_workers': 5,
            'batch_size': 50,
            'request_delay': (2, 5),  # Random delay between 2-5 seconds
            'max_retries': 3,
            'timeout': 30,
            'output_dir': 'batch_train_data',
            'log_level': 'INFO',
            'resume_from_checkpoint': True,
            'checkpoint_file': 'checkpoint.json',
            'date_search_days': 7,  # Days to search for available dates
            'proxy_refresh_interval': 300,  # 5 minutes
        }

    def setup_components(self):
        """Setup all components"""
        # Setup proxy manager
        self.proxy_manager = setup_proxies()

        # Setup user agent manager
        self.ua_manager = get_user_agent_manager()

        # Setup HTML parser
        self.html_parser = TrainStatusParser()

        # Create output directory
        os.makedirs(self.config['output_dir'], exist_ok=True)

    def setup_logging(self):
        """Setup comprehensive logging"""
        log_file = f"{self.config['output_dir']}/batch_processor.log"

        logging.basicConfig(
            level=getattr(logging, self.config['log_level']),
            format='%(asctime)s - %(levelname)s - [%(threadName)s] - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )

        self.logger = logging.getLogger(__name__)

    def get_initial_stats(self) -> Dict:
        """Get initial statistics structure"""
        return {
            'start_time': datetime.now(),
            'total_trains': 0,
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'retries': 0,
            'skipped': 0,
            'batches_completed': 0,
            'current_batch': 0,
            'errors': [],
            'warnings': []
        }

    def load_train_numbers(self) -> List[str]:
        """Load train numbers from file"""
        train_numbers = []

        try:
            with open('trainNumber.txt', 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract train numbers using regex
            import re
            matches = re.findall(r'"(\d{5})-', content)
            train_numbers = list(set(matches))  # Remove duplicates
            train_numbers.sort()

            self.logger.info(f"Loaded {len(train_numbers)} unique train numbers")
            self.stats['total_trains'] = len(train_numbers)

            return train_numbers

        except Exception as e:
            self.logger.error(f"Error loading train numbers: {e}")
            return []

    def load_checkpoint(self) -> Tuple[List[str], Dict]:
        """Load checkpoint if available"""
        if not self.config['resume_from_checkpoint']:
            return [], {}

        checkpoint_file = self.config['checkpoint_file']
        if os.path.exists(checkpoint_file):
            try:
                with open(checkpoint_file, 'r') as f:
                    checkpoint = json.load(f)

                processed_trains = checkpoint.get('processed_trains', [])
                saved_stats = checkpoint.get('stats', {})

                self.logger.info(f"Loaded checkpoint with {len(processed_trains)} processed trains")
                return processed_trains, saved_stats

            except Exception as e:
                self.logger.warning(f"Error loading checkpoint: {e}")

        return [], {}

    def save_checkpoint(self, processed_trains: List[str]):
        """Save current progress"""
        checkpoint = {
            'processed_trains': processed_trains,
            'stats': self.stats,
            'timestamp': datetime.now().isoformat(),
            'config': self.config
        }

        try:
            with open(self.config['checkpoint_file'], 'w') as f:
                json.dump(checkpoint, f, indent=2, default=str)
        except Exception as e:
            self.logger.error(f"Error saving checkpoint: {e}")

    def create_batches(self, train_numbers: List[str], processed_trains: List[str]) -> List[List[str]]:
        """Create batches of train numbers, skipping already processed ones"""
        remaining_trains = [t for t in train_numbers if t not in processed_trains]
        batch_size = self.config['batch_size']

        batches = []
        for i in range(0, len(remaining_trains), batch_size):
            batch = remaining_trains[i:i + batch_size]
            batches.append(batch)

        self.logger.info(f"Created {len(batches)} batches of {batch_size} trains each")
        return batches

    def process_single_train(self, train_no: str) -> Dict:
        """Process a single train with comprehensive error handling"""
        start_time = time.time()

        try:
            self.logger.info(f"Processing train {train_no}")

            # Find available date
            available_date = self.find_available_date(train_no)

            if not available_date:
                self.logger.warning(f"No available date found for train {train_no}")
                return {
                    'success': False,
                    'train_no': train_no,
                    'error': 'No available date found',
                    'processing_time': time.time() - start_time
                }

            # Make request with retries
            response = self.make_request_with_retries(train_no, available_date)

            if response and response.get('success'):
                # Parse HTML to JSON
                parsed_data = self.parse_train_data(response)

                if parsed_data:
                    # Save parsed data
                    self.save_parsed_data(train_no, available_date, parsed_data)

                    processing_time = time.time() - start_time
                    self.logger.info(f"✅ Train {train_no} processed successfully in {processing_time:.2f}s")

                    return {
                        'success': True,
                        'train_no': train_no,
                        'date': available_date,
                        'data': parsed_data,
                        'processing_time': processing_time
                    }
                else:
                    self.logger.error(f"Failed to parse data for train {train_no}")

            # Failed
            processing_time = time.time() - start_time
            return {
                'success': False,
                'train_no': train_no,
                'date': available_date,
                'error': 'Processing failed',
                'processing_time': processing_time
            }

        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Unexpected error processing train {train_no}: {e}")

            return {
                'success': False,
                'train_no': train_no,
                'error': str(e),
                'processing_time': processing_time
            }

    def find_available_date(self, train_no: str) -> Optional[str]:
        """Find the next available date for a train"""
        today = datetime.now()

        for days_ahead in range(self.config['date_search_days']):
            check_date = today + timedelta(days=days_ahead)
            date_str = check_date.strftime('%d-%b-%Y')

            if self.check_train_availability(train_no, date_str):
                return date_str

        return None

    def check_train_availability(self, train_no: str, date_str: str) -> bool:
        """Check if train is available on given date"""
        try:
            response = self.make_request_with_retries(train_no, date_str, lightweight=True)

            if response and response.get('success'):
                content = response.get('content', '')

                # Check for signs of valid train data
                if (len(content) > 10000 and
                    ('Train Running' in content or
                     'station' in content.lower() or
                     'platform' in content.lower())):
                    return True

            return False

        except Exception as e:
            self.logger.debug(f"Availability check failed for {train_no}: {e}")
            return False

    def make_request_with_retries(self, train_no: str, date_str: str,
                                 lightweight: bool = False) -> Optional[Dict]:
        """Make HTTP request with comprehensive retry logic"""

        for attempt in range(self.config['max_retries']):
            try:
                # Apply rate limiting
                delay = random.uniform(*self.config['request_delay'])
                time.sleep(delay)

                # Get fresh components
                user_agent = self.ua_manager.get_random_user_agent()
                proxy = self.proxy_manager.get_random_proxy()

                # Make request
                response = self.make_single_request(train_no, date_str, user_agent, proxy, lightweight)

                if response and response.status_code == 200:
                    return {
                        'success': True,
                        'status_code': response.status_code,
                        'content': response.text,
                        'train_no': train_no,
                        'date': date_str,
                        'attempt': attempt + 1,
                        'user_agent': user_agent,
                        'proxy': proxy
                    }

                # Mark proxy as failed if it's not working
                if proxy and response:
                    if response.status_code in [403, 429, 500, 502, 503, 504]:
                        self.proxy_manager.mark_proxy_failed(list(proxy.values())[0])

            except Exception as e:
                self.logger.warning(f"Request failed for {train_no} (attempt {attempt + 1}): {e}")

                # Mark proxy as failed
                if 'proxy' in locals() and proxy:
                    self.proxy_manager.mark_proxy_failed(list(proxy.values())[0])

            # Exponential backoff
            if attempt < self.config['max_retries'] - 1:
                backoff_delay = (2 ** attempt) * random.uniform(1, 2)
                self.logger.debug(f"Retrying in {backoff_delay:.2f}s")
                time.sleep(backoff_delay)

        return None

    def make_single_request(self, train_no: str, date_str: str, user_agent: str,
                           proxy: Optional[Dict], lightweight: bool = False):
        """Make a single HTTP request"""
        import requests

        url = "https://enquiry.indianrail.gov.in/mntes/tr"
        params = {
            'opt': 'TrainRunning',
            'subOpt': 'FindRunningInstance'
        }

        headers = {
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
            'User-Agent': user_agent,
            'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"'
        }

        data = {
            'lan': 'en',
            'jDate': date_str,
            'trainNo': f"{train_no:0>5}-" + "+" * 50
        }

        return requests.post(
            url,
            params=params,
            data=data,
            headers=headers,
            proxies=proxy,
            timeout=self.config['timeout'],
            verify=False
        )

    def parse_train_data(self, response: Dict) -> Optional[Dict]:
        """Parse HTML response to structured JSON"""
        try:
            html_content = response.get('content', '')
            if not html_content:
                return None

            # Parse HTML using our parser
            parsed_data = self.html_parser.parse_html_content(html_content)

            if parsed_data:
                # Add metadata
                parsed_data['metadata'].update({
                    'scraped_at': datetime.now().isoformat(),
                    'train_no': response.get('train_no'),
                    'date': response.get('date'),
                    'source_response_size': len(html_content)
                })

            return parsed_data

        except Exception as e:
            self.logger.error(f"Error parsing HTML: {e}")
            return None

    def save_parsed_data(self, train_no: str, date: str, data: Dict):
        """Save parsed train data to file"""
        filename = f"{self.config['output_dir']}/train_{train_no}_{date.replace('-', '_')}.json"

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            # Also save as compressed version
            import gzip
            with gzip.open(f"{filename}.gz", 'wt', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)

        except Exception as e:
            self.logger.error(f"Error saving data for {train_no}: {e}")

    def process_batch(self, batch: List[str], batch_number: int) -> List[Dict]:
        """Process a single batch of trains"""
        self.logger.info(f"Processing batch {batch_number} with {len(batch)} trains")

        results = []

        with ThreadPoolExecutor(max_workers=self.config['max_workers']) as executor:
            # Submit all trains in batch
            future_to_train = {
                executor.submit(self.process_single_train, train_no): train_no
                for train_no in batch
            }

            # Process completed tasks
            for future in as_completed(future_to_train):
                train_no = future_to_train[future]

                try:
                    result = future.result()
                    results.append(result)

                    # Update stats
                    self.stats['processed'] += 1

                    if result.get('success'):
                        self.stats['successful'] += 1
                    else:
                        self.stats['failed'] += 1
                        self.stats['errors'].append({
                            'train_no': train_no,
                            'error': result.get('error', 'Unknown error')
                        })

                except Exception as e:
                    self.logger.error(f"Error processing train {train_no}: {e}")
                    self.stats['failed'] += 1

        self.stats['batches_completed'] += 1
        return results

    def run_batch_processing(self):
        """Run the complete batch processing workflow"""
        self.logger.info("🚂 Starting batch train data processing")

        # Load train numbers
        train_numbers = self.load_train_numbers()
        if not train_numbers:
            self.logger.error("No train numbers loaded. Exiting.")
            return

        # Load checkpoint
        processed_trains, checkpoint_stats = self.load_checkpoint()
        if checkpoint_stats:
            self.stats.update(checkpoint_stats)

        # Create batches
        batches = self.create_batches(train_numbers, processed_trains)

        if not batches:
            self.logger.info("All trains already processed!")
            return

        self.logger.info(f"Starting processing of {len(batches)} batches")

        try:
            # Process batches
            all_results = []
            start_time = time.time()

            for i, batch in enumerate(batches):
                self.stats['current_batch'] = i + 1

                # Process batch
                batch_results = self.process_batch(batch, i + 1)
                all_results.extend(batch_results)

                # Update processed trains for checkpoint
                batch_processed = [r['train_no'] for r in batch_results if r.get('success')]
                processed_trains.extend(batch_processed)

                # Save checkpoint
                if i % 5 == 0:  # Save checkpoint every 5 batches
                    self.save_checkpoint(processed_trains)

                # Print progress
                self.print_progress()

                # Refresh proxies periodically
                if (i + 1) % 10 == 0:  # Every 10 batches
                    self.logger.info("Refreshing proxies...")
                    self.proxy_manager.refresh_proxies()

            # Final checkpoint
            self.save_checkpoint(processed_trains)

            # Save final summary
            self.save_final_summary(all_results)

            # Print final statistics
            self.print_final_stats()

        except KeyboardInterrupt:
            self.logger.info("Process interrupted by user")
            self.save_checkpoint(processed_trains)

        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            self.save_checkpoint(processed_trains)

    def print_progress(self):
        """Print current progress"""
        progress = (self.stats['processed'] / self.stats['total_trains']) * 100
        elapsed = datetime.now() - self.stats['start_time']
        eta = elapsed / (self.stats['processed'] / max(1, self.stats['total_trains'])) - elapsed

        success_rate = (self.stats['successful'] / max(1, self.stats['processed'])) * 100

        print(f"📊 Progress: {self.stats['processed']}/{self.stats['total_trains']} "
              f"({progress:.1f}%) | "
              f"✅ {self.stats['successful']} | "
              f"❌ {self.stats['failed']} | "
              f"Success Rate: {success_rate:.1f}% | "
              f"ETA: {str(eta).split('.')[0]}")

    def print_final_stats(self):
        """Print comprehensive final statistics"""
        total_time = datetime.now() - self.stats['start_time']
        success_rate = (self.stats['successful'] / max(1, self.stats['processed'])) * 100
        avg_time_per_train = total_time.seconds / max(1, self.stats['processed'])

        print("\n" + "="*80)
        print("🎯 FINAL PROCESSING STATISTICS")
        print("="*80)
        print(f"Total Trains: {self.stats['total_trains']}")
        print(f"Processed: {self.stats['processed']}")
        print(f"Successful: {self.stats['successful']}")
        print(f"Failed: {self.stats['failed']}")
        print(f"Skipped: {self.stats['skipped']}")
        print(".1f")
        print(f"Total Time: {str(total_time).split('.')[0]}")
        print(".2f")
        print(f"Batches Completed: {self.stats['batches_completed']}")
        print(f"Errors: {len(self.stats['errors'])}")
        print(f"Warnings: {len(self.stats['warnings'])}")
        print("="*80)

        if self.stats['errors']:
            print("\n🚨 Top Errors:")
            error_counts = {}
            for error in self.stats['errors'][:10]:  # Show top 10
                err_msg = error['error']
                error_counts[err_msg] = error_counts.get(err_msg, 0) + 1

            for error, count in sorted(error_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  • {error}: {count} times")

    def save_final_summary(self, all_results: List[Dict]):
        """Save comprehensive final summary"""
        summary = {
            'processing_summary': self.stats,
            'results_summary': {
                'total_results': len(all_results),
                'successful_results': len([r for r in all_results if r.get('success')]),
                'failed_results': len([r for r in all_results if not r.get('success')]),
                'sample_successful': [r for r in all_results if r.get('success')][:5],
                'sample_failed': [r for r in all_results if not r.get('success')][:5]
            },
            'component_stats': {
                'proxy_stats': self.proxy_manager.get_proxy_stats(),
                'user_agent_stats': self.ua_manager.get_usage_stats()
            },
            'config': self.config,
            'completed_at': datetime.now().isoformat()
        }

        filename = f"{self.config['output_dir']}/final_summary.json"
        try:
            with open(filename, 'w') as f:
                json.dump(summary, f, indent=2, default=str)
            print(f"📄 Final summary saved to {filename}")
        except Exception as e:
            self.logger.error(f"Error saving final summary: {e}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Batch Train Data Processor')
    parser.add_argument('--workers', type=int, default=5, help='Number of worker threads')
    parser.add_argument('--batch-size', type=int, default=50, help='Batch size')
    parser.add_argument('--output-dir', default='batch_train_data', help='Output directory')
    parser.add_argument('--max-trains', type=int, help='Limit number of trains to process')
    parser.add_argument('--no-resume', action='store_true', help='Disable checkpoint resume')
    parser.add_argument('--test', action='store_true', help='Run test mode with sample trains')

    args = parser.parse_args()

    # Create configuration
    config = {
        'max_workers': args.workers,
        'batch_size': args.batch_size,
        'output_dir': args.output_dir,
        'resume_from_checkpoint': not args.no_resume,
        'test_mode': args.test
    }

    # Create processor
    processor = BatchProcessor(config)

    if args.test:
        # Test mode - process only first 10 trains
        print("🧪 Running in test mode (first 10 trains)")
        config['max_trains'] = 10

    # Run batch processing
    processor.run_batch_processing()


if __name__ == "__main__":
    main()
