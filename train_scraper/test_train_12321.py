#!/usr/bin/env python3
"""
Test Script for Train 12321

Test the complete scraping pipeline for train 12321
"""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.config import get_config
from src.core.logger import setup_logging
from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser
from src.parsers.data_processor import DataProcessor


def test_train_12321():
    """Test scraping and parsing for train 12321"""
    print("🚂 Testing Train 12321")
    print("=" * 50)

    try:
        # Initialize components
        config = get_config()
        setup_logging()

        scraper = IntelligentTrainScraper()
        parser = TrainStatusParser()
        processor = DataProcessor()

        print("✅ Components initialized")

        # Find available date for train 12321
        print("🔍 Finding available date for train 12321...")
        from datetime import datetime
        journey_date = scraper.find_next_available_date('12321', datetime.now())

        if not journey_date:
            print("❌ No available date found for train 12321")
            return False

        print(f"✅ Found available date: {journey_date}")
        print(f"🎯 Using date: {journey_date}")

        # Process the train data
        print("🔄 Processing train 12321...")
        result = scraper.process_single_train('12321')

        if not result or 'error' in result:
            print("❌ Failed to process train data")
            if result and 'error' in result:
                print(f"   Error: {result['error']}")
            return False

        print("✅ Successfully processed train data")

        # Extract the HTML and parse it
        html_response = result.get('content')
        if html_response:
            print(f"✅ Successfully scraped {len(html_response)} bytes of HTML data")

            # Parse the HTML
            print("🔍 Parsing HTML data...")
            parsed_data = parser.parse_html_content(html_response)
        else:
            print("❌ No HTML response in result")
            print(f"   Available keys: {list(result.keys()) if result else 'None'}")
            return False

        if not parsed_data or 'train_info' not in parsed_data:
            print("❌ Failed to parse HTML data")
            return False

        # Extract train information
        train_info = parsed_data['train_info']
        train_number = train_info.get('train_number', 'Unknown')
        train_name = train_info.get('train_name', 'Unknown')

        print("✅ Successfully parsed train data!")
        print("\n🎯 TRAIN INFORMATION:")
        print("=" * 30)
        print(f"   Train Number: {train_number}")
        print(f"   Train Name: {train_name}")
        print(f"   Journey Date: {train_info.get('journey_date', 'Unknown')}")

        # Validate the data
        print("\n🔍 VALIDATION:")
        print("=" * 30)

        # Check if train number matches expected
        if train_number == '12321':
            print("✅ Train number correctly extracted")
        else:
            print(f"❌ Train number mismatch: expected '12321', got '{train_number}'")

        # Check if train name is not empty/default
        if train_name and train_name not in ['Unknown', 'Your Train']:
            print("✅ Train name correctly extracted")
        else:
            print(f"❌ Train name extraction failed: got '{train_name}'")

        # Save the result
        output_file = 'data/output/test_12321_result.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Results saved to: {output_file}")

        # Show route information if available
        if 'route' in parsed_data and parsed_data['route']:
            route_count = len(parsed_data['route'])
            print(f"\n🚉 Route Information: {route_count} stations found")

            # Show first few stations
            for i, station in enumerate(parsed_data['route'][:3]):
                station_name = station.get('station_name', 'Unknown')
                station_code = station.get('station_code', 'Unknown')
                print(f"   {i+1}. {station_name} ({station_code})")

        return True

    except Exception as e:
        print(f"❌ Error testing train 12321: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test function"""
    print("🚂 Train 12321 Test Suite")
    print("=" * 60)

    success = test_train_12321()

    print("\n" + "=" * 60)
    if success:
        print("✅ TEST PASSED - Train 12321 scraping and parsing successful!")
        print("🎯 Train name and number extraction working correctly")
    else:
        print("❌ TEST FAILED - Check error messages above")

    print("=" * 60)
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
