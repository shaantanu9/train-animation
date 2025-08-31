#!/usr/bin/env python3
"""
Test script for single train scraping
"""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser
from src.parsers.data_processor import DataProcessor
from src.core.logger import setup_logging, get_scraper_logger
from src.core.config import get_config


def extract_train_numbers(file_path, limit=10):
    """Extract train numbers from the text file"""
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

        return train_numbers[:limit] if limit else train_numbers

    except Exception as e:
        print(f"Error extracting train numbers: {e}")
        return []


def test_single_train_scraping(train_no):
    """Test scraping for a single train"""
    print(f"🚂 Testing single train scraping for: {train_no}")
    print("-" * 50)

    # Setup
    config = get_config()
    setup_logging()
    logger = get_scraper_logger()

    # Initialize components
    scraper = IntelligentTrainScraper()
    parser = TrainStatusParser()
    processor = DataProcessor()

    logger.log_train_start(train_no, "auto-detect")

    try:
        # Step 1: Process the train
        print("📡 Scraping train data...")
        response = scraper.process_single_train(train_no)

        if not response.get('success'):
            print(f"❌ Scraping failed: {response.get('error', 'Unknown error')}")
            logger.log_train_error(train_no, response.get('error', 'Unknown error'))
            return False

        print("✅ Scraping successful!")
        print(f"   📏 Response size: {len(response.get('content', ''))} characters")

        # Step 2: Parse HTML to JSON
        print("🔍 Parsing HTML response...")
        html_content = response.get('content', '')
        parsed_data = parser.parse_html_content(html_content)

        if not parsed_data:
            print("❌ Parsing failed")
            return False

        print("✅ Parsing successful!")
        print(f"   📊 Stations found: {len(parsed_data.get('route', []))}")
        print(f"   🚂 Coach positions: {len(parsed_data.get('coaches', []))}")

        # Step 3: Validate and clean data
        print("🧹 Validating and cleaning data...")
        if not processor.validate_train_data(parsed_data):
            print("❌ Data validation failed")
            return False

        cleaned_data = processor.clean_train_data(parsed_data)
        print("✅ Data validation and cleaning successful!")

        # Step 4: Generate statistics
        stats = processor.generate_statistics(cleaned_data)
        print("📈 Generated statistics:")
        print(f"   📍 Total stations: {stats.get('total_stations', 0)}")
        print(f"   ⏰ Average delay: {stats.get('average_delay', 0):.1f} minutes")
        print(f"   🚨 Max delay: {stats.get('max_delay', 0)} minutes")

        # Step 5: Save results
        output_file = config.get_full_path(f"data/output/test_{train_no}_result.json")
        processor.save_processed_data(cleaned_data, str(output_file))

        print(f"💾 Results saved to: {output_file}")

        # Step 6: Show sample data
        if 'route' in cleaned_data and cleaned_data['route']:
            print("📋 Sample station data:")
            for station in cleaned_data['route'][:3]:  # Show first 3 stations
                delay = station.get('delay_minutes', 0)
                delay_str = f" (+{delay}min)" if delay > 0 else ""
                print(f"   • {station.get('station_name', 'N/A')} ({station.get('station_code', 'N/A')}) - {station.get('scheduled_arrival', 'N/A')}{delay_str}")

        logger.log_train_success(train_no, response.get('processing_time', 0))
        return True

    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        logger.log_train_error(train_no, str(e))
        return False


def create_comprehensive_test(train_numbers):
    """Create comprehensive test for multiple trains"""
    print("🧪 Running comprehensive test suite")
    print("=" * 60)

    results = []

    for i, train_no in enumerate(train_numbers):
        print(f"\n🔄 Test {i+1}/{len(train_numbers)}: Train {train_no}")
        print("-" * 40)

        success = test_single_train_scraping(train_no)
        results.append({
            'train_no': train_no,
            'success': success,
            'test_number': i + 1
        })

        # Small delay between tests
        if i < len(train_numbers) - 1:
            import time
            time.sleep(2)

    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)

    successful = sum(1 for r in results if r['success'])
    total = len(results)

    print(f"Total Tests: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(f"Success Rate: {success_rate:.1f}%")
    if successful > 0:
        print("\n✅ Successful trains:")
        for result in results:
            if result['success']:
                print(f"   • {result['train_no']}")

    if total - successful > 0:
        print("\n❌ Failed trains:")
        for result in results:
            if not result['success']:
                print(f"   • {result['train_no']}")

    return results


def main():
    """Main test function"""
    print("🚂 Train Scraper - Single Train Test")
    print("=" * 70)

    # Get train numbers file path
    train_file = Path(__file__).parent / "data" / "raw" / "train_numbers.txt"

    if not train_file.exists():
        print(f"❌ Train numbers file not found: {train_file}")
        return

    # Extract train numbers
    print("📂 Loading train numbers...")
    train_numbers = extract_train_numbers(str(train_file), limit=5)  # Test with 5 trains

    if not train_numbers:
        print("❌ No train numbers found")
        return

    print(f"✅ Found {len(train_numbers)} train numbers for testing:")
    for i, train_no in enumerate(train_numbers):
        print("2d")

    # Ask user which test to run
    print("\nChoose test mode:")
    print("1. Test single train (recommended)")
    print("2. Test multiple trains")
    print("3. Test specific train number")

    choice = input("\nEnter choice (1-3) or train number: ").strip()

    if choice == "1":
        # Test first train
        if train_numbers:
            test_single_train_scraping(train_numbers[0])

    elif choice == "2":
        # Test multiple trains
        create_comprehensive_test(train_numbers)

    elif choice == "3" or choice.isdigit():
        # Test specific train
        if choice == "3":
            train_no = input("Enter train number (5 digits): ").strip()
        else:
            train_no = choice.zfill(5)

        if len(train_no) == 5 and train_no.isdigit():
            test_single_train_scraping(train_no)
        else:
            print("❌ Invalid train number format")

    else:
        # Default to first train
        if train_numbers:
            test_single_train_scraping(train_numbers[0])


if __name__ == "__main__":
    main()
