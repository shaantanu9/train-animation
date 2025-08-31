#!/usr/bin/env python3
"""
Complete Batch Processing for All Trains

Scrapes data for all trains in trainNumber.txt and saves:
1. Individual JSON files for each train
2. Consolidated JSON file with all train data
"""

import sys
import json
import time
import threading
from pathlib import Path
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.config import get_config, Config
from src.core.logger import setup_logging, get_scraper_logger, TrainScraperLogger
from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser
from src.parsers.data_processor import DataProcessor
from src.utils.anti_ban_manager import get_request_manager, get_anti_ban_manager


class CompleteBatchProcessor:
    """Complete batch processor for all trains"""

    def __init__(self, max_workers=5, max_trains=None):
        self.max_workers = max_workers
        self.max_trains = max_trains
        self.random_order = False
        self.slow_mode = False

        # Initialize components
        self.config = get_config()
        setup_logging()
        self.scraper_logger = TrainScraperLogger()

        # Initialize with anti-ban protection
        self.scraper = IntelligentTrainScraper()
        self.parser = TrainStatusParser()
        self.processor = DataProcessor()

        # Anti-ban system
        self.request_manager = get_request_manager()
        self.anti_ban_manager = get_anti_ban_manager()

        # Enhanced tracking
        self.failed_trains = []
        self.error_details = {}
        self.processing_stats = {
            'total_attempts': 0,
            'successful_attempts': 0,
            'failed_attempts': 0,
            'retry_attempts': 0,
            'rate_limits_hit': 0,
            'bans_encountered': 0
        }

        # Statistics
        self.stats = {
            'total_trains': 0,
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'start_time': datetime.now(),
            'errors': [],
            'train_data': []
        }

        # Thread safety
        self.lock = threading.Lock()

        # Create output directories
        self.individual_dir = Path(self.config.data.output_dir) / 'individual'
        self.consolidated_dir = Path(self.config.data.output_dir) / 'consolidated'
        self.individual_dir.mkdir(parents=True, exist_ok=True)
        self.consolidated_dir.mkdir(parents=True, exist_ok=True)

    def extract_train_numbers(self, file_path):
        """Extract all train numbers from the file"""
        print("📂 Extracting train numbers from file...")

        train_numbers = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract train numbers using regex
            import re
            matches = re.findall(r'"(\d{5})-', content)

            # Remove duplicates and sort
            train_numbers = list(set(matches))
            train_numbers.sort()

            print(f"✅ Found {len(train_numbers)} unique train numbers")

            # Limit if specified
            if self.max_trains:
                train_numbers = train_numbers[:self.max_trains]
                print(f"📊 Limited to first {self.max_trains} trains for testing")

            return train_numbers

        except Exception as e:
            print(f"❌ Error extracting train numbers: {e}")
            return []

    def process_single_train(self, train_no):
        """Process a single train with complete error handling"""
        start_time = time.time()

        try:
            self.scraper_logger.log_train_start(train_no, "batch-processing")

            # Step 1: Find available date
            available_date = self.find_available_date(train_no)

            if not available_date:
                with self.lock:
                    self.stats['skipped'] += 1
                    self.failed_trains.append({
                        'train_no': train_no,
                        'error_type': 'no_available_date',
                        'error_message': 'No available date found',
                        'attempted_date': datetime.now().strftime('%d-%b-%Y'),
                        'timestamp': datetime.now().isoformat()
                    })
                self.scraper_logger.log_train_error(train_no, "No available date found")
                return {
                    'success': False,
                    'train_no': train_no,
                    'error': 'No available date found',
                    'processing_time': time.time() - start_time
                }

            # Step 2: Scrape data
            response = self.scraper.process_single_train(train_no)

            if not response.get('success'):
                error_msg = response.get('error', 'Scraping failed')
                with self.lock:
                    self.stats['failed'] += 1
                    self.failed_trains.append({
                        'train_no': train_no,
                        'error_type': 'scraping_failed',
                        'error_message': error_msg,
                        'available_date': available_date,
                        'timestamp': datetime.now().isoformat()
                    })
                self.scraper_logger.log_train_error(train_no, error_msg)
                return {
                    'success': False,
                    'train_no': train_no,
                    'error': error_msg,
                    'processing_time': time.time() - start_time
                }

            # Step 3: Parse HTML
            html_content = response.get('content', '')
            if not html_content:
                with self.lock:
                    self.stats['failed'] += 1
                    self.failed_trains.append({
                        'train_no': train_no,
                        'error_type': 'no_html_content',
                        'error_message': 'No HTML content received',
                        'available_date': available_date,
                        'timestamp': datetime.now().isoformat()
                    })
                return {
                    'success': False,
                    'train_no': train_no,
                    'error': 'No HTML content',
                    'processing_time': time.time() - start_time
                }

            parsed_data = self.parser.parse_html_content(html_content)

            if not parsed_data:
                with self.lock:
                    self.stats['failed'] += 1
                    self.failed_trains.append({
                        'train_no': train_no,
                        'error_type': 'parsing_failed',
                        'error_message': 'HTML parsing failed',
                        'available_date': available_date,
                        'timestamp': datetime.now().isoformat()
                    })
                return {
                    'success': False,
                    'train_no': train_no,
                    'error': 'HTML parsing failed',
                    'processing_time': time.time() - start_time
                }

            # Step 4: Validate and clean data
            if not self.processor.validate_train_data(parsed_data):
                with self.lock:
                    self.stats['failed'] += 1
                    self.failed_trains.append({
                        'train_no': train_no,
                        'error_type': 'validation_failed',
                        'error_message': 'Data validation failed',
                        'available_date': available_date,
                        'timestamp': datetime.now().isoformat()
                    })
                return {
                    'success': False,
                    'train_no': train_no,
                    'error': 'Data validation failed',
                    'processing_time': time.time() - start_time
                }

            cleaned_data = self.processor.clean_train_data(parsed_data)

            # Step 5: Add metadata
            cleaned_data['metadata'] = {
                'scraped_at': datetime.now().isoformat(),
                'batch_processing': True,
                'available_date': available_date,
                'response_size': len(html_content),
                'processing_time': time.time() - start_time
            }

            # Step 6: Save individual file
            individual_file = self.individual_dir / f"train_{train_no}.json"
            with open(individual_file, 'w', encoding='utf-8') as f:
                json.dump(cleaned_data, f, indent=2, ensure_ascii=False)

            # Step 7: Add to consolidated data
            with self.lock:
                self.stats['successful'] += 1
                self.stats['train_data'].append(cleaned_data)

            processing_time = time.time() - start_time
            self.scraper_logger.log_train_success(train_no, processing_time)

            return {
                'success': True,
                'train_no': train_no,
                'data': cleaned_data,
                'processing_time': processing_time,
                'file': str(individual_file)
            }

        except Exception as e:
            processing_time = time.time() - start_time
            with self.lock:
                self.stats['failed'] += 1
                self.stats['errors'].append({
                    'train_no': train_no,
                    'error': str(e)
                })
            self.scraper_logger.log_train_error(train_no, str(e))
            return {
                'success': False,
                'train_no': train_no,
                'error': str(e),
                'processing_time': processing_time
            }

    def find_available_date(self, train_no):
        """Find the next available date for a train"""
        today = datetime.now()

        # Try next 7 days
        for days_ahead in range(7):
            check_date = today + timedelta(days=days_ahead)
            date_str = check_date.strftime('%d-%b-%Y')

            if self.check_train_availability(train_no, date_str):
                return date_str

        return None

    def check_train_availability(self, train_no, date_str):
        """Quick check if train is available on given date"""
        try:
            response = self.scraper.make_request(train_no, date_str, lightweight=True)
            if response and response.get('success'):
                content = response.get('content', '')
                # Check for signs of valid train data
                return (len(content) > 10000 and
                       ('Train Running' in content or
                        'station' in content.lower() or
                        'platform' in content.lower()))
            return False
        except:
            return False

    def process_batch(self, train_numbers, batch_size=50):
        """Process trains in batches"""
        total_batches = (len(train_numbers) + batch_size - 1) // batch_size

        all_results = []

        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min((batch_num + 1) * batch_size, len(train_numbers))
            batch = train_numbers[start_idx:end_idx]

            print(f"\n🔄 Processing Batch {batch_num + 1}/{total_batches} "
                  f"(trains {start_idx + 1}-{end_idx})")

            # Process batch with threading
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_train = {
                    executor.submit(self.process_single_train, train_no): train_no
                    for train_no in batch
                }

                batch_results = []
                for future in as_completed(future_to_train):
                    train_no = future_to_train[future]
                    try:
                        result = future.result()
                        batch_results.append(result)

                        with self.lock:
                            self.stats['processed'] += 1

                    except Exception as e:
                        print(f"❌ Error processing {train_no}: {e}")
                        with self.lock:
                            self.stats['failed'] += 1

                all_results.extend(batch_results)

            # Progress update
            self.print_progress()

            # Save checkpoint every 5 batches
            if (batch_num + 1) % 5 == 0:
                self.save_checkpoint(all_results)

            # Small delay between batches to be respectful
            if batch_num < total_batches - 1:
                time.sleep(2)

        return all_results

    def print_progress(self):
        """Print current progress"""
        progress = (self.stats['processed'] / self.stats['total_trains']) * 100
        elapsed = datetime.now() - self.stats['start_time']
        success_rate = (self.stats['successful'] / max(1, self.stats['processed'])) * 100

        eta_seconds = (elapsed.seconds / max(1, self.stats['processed'])) * (self.stats['total_trains'] - self.stats['processed'])
        eta = str(timedelta(seconds=int(eta_seconds)))

        print(f"📊 Progress: {self.stats['processed']}/{self.stats['total_trains']} "
              f"({progress:.1f}%) | "
              f"✅ {self.stats['successful']} | "
              f"❌ {self.stats['failed']} | "
              f"⏭️  {self.stats['skipped']} | "
              ".1f"
              f"ETA: {eta}")

    def save_checkpoint(self, results):
        """Save current progress"""
        checkpoint_file = self.config.data.checkpoint_file
        checkpoint_data = {
            'stats': self.stats,
            'last_updated': datetime.now().isoformat(),
            'processed_trains': len(self.stats['train_data'])
        }

        try:
            with open(checkpoint_file, 'w') as f:
                json.dump(checkpoint_data, f, indent=2, default=str)
            print(f"💾 Checkpoint saved: {checkpoint_file}")
        except Exception as e:
            print(f"❌ Failed to save checkpoint: {e}")

    def create_consolidated_json(self):
        """Create consolidated JSON file with all train data"""
        print("\n📦 Creating consolidated JSON file...")

        consolidated_data = {
            'metadata': {
                'total_trains': len(self.stats['train_data']),
                'successful_scrapes': self.stats['successful'],
                'failed_scrapes': self.stats['failed'],
                'skipped_trains': self.stats['skipped'],
                'processing_start': self.stats['start_time'].isoformat(),
                'processing_end': datetime.now().isoformat(),
                'total_processing_time': str(datetime.now() - self.stats['start_time']),
                'generated_by': 'CompleteBatchProcessor',
                'version': '1.0.0'
            },
            'trains': self.stats['train_data'],
            'errors': self.stats['errors']
        }

        # Save consolidated file
        consolidated_file = self.consolidated_dir / 'all_trains_complete.json'
        try:
            with open(consolidated_file, 'w', encoding='utf-8') as f:
                json.dump(consolidated_data, f, indent=2, ensure_ascii=False)

            # Also save compressed version
            import gzip
            compressed_file = self.consolidated_dir / 'all_trains_complete.json.gz'
            with gzip.open(compressed_file, 'wt', encoding='utf-8') as f:
                json.dump(consolidated_data, f, ensure_ascii=False)

            print(f"✅ Consolidated data saved: {consolidated_file}")
            print(f"✅ Compressed version: {compressed_file}")
            print(f"📊 Total trains in consolidated file: {len(self.stats['train_data'])}")

        except Exception as e:
            print(f"❌ Failed to save consolidated data: {e}")

    def create_summary_report(self):
        """Create a summary report of the batch processing"""
        print("\n📊 Generating summary report...")

        # Calculate statistics
        total_time = datetime.now() - self.stats['start_time']
        success_rate = (self.stats['successful'] / max(1, self.stats['processed'])) * 100
        avg_time_per_train = total_time.seconds / max(1, self.stats['processed'])

        # Error analysis
        error_summary = {}
        for error in self.stats['errors']:
            error_type = error.get('error', 'Unknown')
            error_summary[error_type] = error_summary.get(error_type, 0) + 1

        summary = {
            'processing_summary': {
                'total_trains_attempted': self.stats['total_trains'],
                'processed_trains': self.stats['processed'],
                'successful_trains': self.stats['successful'],
                'failed_trains': self.stats['failed'],
                'skipped_trains': self.stats['skipped'],
                'success_rate_percent': round(success_rate, 2),
                'total_processing_time': str(total_time),
                'average_time_per_train_seconds': round(avg_time_per_train, 2),
                'start_time': self.stats['start_time'].isoformat(),
                'end_time': datetime.now().isoformat()
            },
            'data_summary': {
                'individual_files_created': self.stats['successful'],
                'consolidated_file_created': True,
                'total_stations_across_all_trains': sum(
                    len(train.get('route', [])) for train in self.stats['train_data']
                ),
                'total_route_data_points': sum(
                    len(train.get('route', [])) * len([
                        s for s in train.get('route', [])
                        if s.get('scheduled_arrival') or s.get('scheduled_departure')
                    ]) for train in self.stats['train_data']
                )
            },
            'error_analysis': {
                'total_errors': len(self.stats['errors']),
                'error_types': error_summary,
                'most_common_error': max(error_summary.items(), key=lambda x: x[1]) if error_summary else None,
                'failed_trains_count': len(self.failed_trains),
                'failed_trains_by_error_type': self._analyze_failed_trains() if self.failed_trains else {}
            },
            'system_info': {
                'max_workers': self.max_workers,
                'batch_size': 50,
                'output_directory': str(self.individual_dir),
                'consolidated_directory': str(self.consolidated_dir)
            }
        }

        # Save summary
        summary_file = self.consolidated_dir / 'processing_summary.json'
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, default=str)
            print(f"✅ Summary report saved: {summary_file}")
        except Exception as e:
            print(f"❌ Failed to save summary: {e}")

        # Print final statistics
        print("\n" + "="*60)
        print("🎯 FINAL PROCESSING STATISTICS")
        print("="*60)
        print(f"Total Trains: {self.stats['total_trains']}")
        print(f"Processed: {self.stats['processed']}")
        print(f"Successful: {self.stats['successful']}")
        print(f"Failed: {self.stats['failed']}")
        print(f"Skipped: {self.stats['skipped']}")
        print(".1f")
        print(f"Total Time: {str(total_time).split('.')[0]}")
        print(".2f")
        print(f"Individual Files: {self.stats['successful']}")
        print(f"Consolidated File: ✅ Created")
        print("="*60)

    def run_complete_batch_processing(self):
        """Run the complete batch processing workflow"""
        print("🚂 COMPLETE TRAIN DATA BATCH PROCESSING")
        print("=" * 60)
        print("This will scrape data for ALL trains in trainNumber.txt")
        print("and create both individual and consolidated JSON files.")
        print("=" * 60)

        # Get train numbers
        train_file = Path(__file__).parent / 'data' / 'raw' / 'train_numbers.txt'
        if not train_file.exists():
            print(f"❌ Train numbers file not found: {train_file}")
            return

        train_numbers = self.extract_train_numbers(str(train_file))
        if not train_numbers:
            print("❌ No train numbers to process")
            return

        # Shuffle train order if requested
        if self.random_order:
            import random
            random.shuffle(train_numbers)
            print("🔀 Trains shuffled to random order for anti-detection")
        elif self.slow_mode:
            print("🐌 Slow mode enabled - longer delays between requests")

        self.stats['total_trains'] = len(train_numbers)
        print(f"🎯 Starting processing of {len(train_numbers)} trains")

        # Confirm with user
        if len(train_numbers) > 100:
            response = input(f"\n⚠️  This will process {len(train_numbers)} trains. Continue? (y/N): ")
            if response.lower() != 'y':
                print("❌ Operation cancelled")
                return

        # Process all trains
        try:
            results = self.process_batch(train_numbers)

            # Create consolidated JSON
            self.create_consolidated_json()

            # Create summary report
            self.create_summary_report()

            # Save failed trains list for retry
            self.save_failed_trains_list()

            print("\n🎉 Batch processing completed successfully!")
            print(f"📁 Individual files: {self.individual_dir}")
            print(f"📦 Consolidated file: {self.consolidated_dir}/all_trains_complete.json")
            if self.failed_trains:
                print(f"🔄 Failed trains list: {self.consolidated_dir}/failed_trains_retry.json")

        except KeyboardInterrupt:
            print("\n⚠️  Process interrupted by user")
            self.save_checkpoint([])
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            self.save_checkpoint([])


    def save_failed_trains_list(self):
        """Save list of failed trains for retry"""
        if not self.failed_trains:
            print("✅ No failed trains to save")
            return

        failed_trains_data = {
            'metadata': {
                'total_failed_trains': len(self.failed_trains),
                'generated_at': datetime.now().isoformat(),
                'session_info': {
                    'max_workers': self.max_workers,
                    'total_trains_processed': self.stats['processed'],
                    'success_rate': f"{(self.stats['successful'] / max(1, self.stats['processed'])) * 100:.1f}%"
                }
            },
            'error_summary': self._analyze_failed_trains(),
            'failed_trains': self.failed_trains,
            'retry_instructions': {
                'description': 'Use this list to retry failed trains',
                'command': 'python batch_scrape_all.py --retry-list data/output/consolidated/failed_trains_retry.json',
                'note': 'Make sure to adjust date ranges for trains that may have different schedules'
            }
        }

        failed_trains_path = os.path.join(self.consolidated_dir, 'failed_trains_retry.json')

        with open(failed_trains_path, 'w', encoding='utf-8') as f:
            json.dump(failed_trains_data, f, indent=2, ensure_ascii=False)

        print(f"🔄 Saved {len(self.failed_trains)} failed trains to retry list")
        print(f"📄 File: {failed_trains_path}")

    def _analyze_failed_trains(self):
        """Analyze patterns in failed trains"""
        error_counts = {}
        date_counts = {}

        for failed_train in self.failed_trains:
            error_type = failed_train.get('error_type', 'unknown')
            error_counts[error_type] = error_counts.get(error_type, 0) + 1

            attempted_date = failed_train.get('attempted_date', 'unknown')
            date_counts[attempted_date] = date_counts.get(attempted_date, 0) + 1

        return {
            'error_types': error_counts,
            'most_common_error': max(error_counts.items(), key=lambda x: x[1]) if error_counts else None,
            'date_distribution': date_counts,
            'recommendations': self._generate_retry_recommendations(error_counts)
        }

    def _generate_retry_recommendations(self, error_counts):
        """Generate recommendations for retrying failed trains"""
        recommendations = []

        if error_counts.get('no_available_date', 0) > 0:
            recommendations.append("Try different date ranges for trains with 'no_available_date' errors")

        if error_counts.get('scraping_failed', 0) > 0:
            recommendations.append("Check network connectivity and anti-ban settings for 'scraping_failed' errors")

        if error_counts.get('parsing_failed', 0) > 0:
            recommendations.append("Review HTML parsing logic for 'parsing_failed' errors")

        return recommendations


def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description='Complete Train Data Batch Processor')
    parser.add_argument('--workers', type=int, default=5, help='Number of worker threads')
    parser.add_argument('--max-trains', type=int, help='Maximum trains to process (for testing)')
    parser.add_argument('--batch-size', type=int, default=50, help='Batch size for processing')
    parser.add_argument('--random-order', action='store_true', help='Process trains in random order to avoid detection patterns')
    parser.add_argument('--slow-mode', action='store_true', help='Use slower, more careful scraping with longer delays')

    args = parser.parse_args()

    # Create processor
    processor = CompleteBatchProcessor(
        max_workers=args.workers,
        max_trains=args.max_trains
    )

    # Set processing options
    processor.random_order = args.random_order
    processor.slow_mode = args.slow_mode

    # Run complete batch processing
    processor.run_complete_batch_processing()


if __name__ == "__main__":
    main()
