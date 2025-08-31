#!/usr/bin/env python3
"""
Demo script showing how to use the modular Train Scraper
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.config import get_config
from src.core.logger import setup_logging
from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser
from src.parsers.data_processor import DataProcessor
from src.utils.proxy_manager import get_proxy_manager
from src.utils.user_agent_manager import get_user_agent_manager


def demo_basic_usage():
    """Demonstrate basic usage of the modular system"""
    print("🚂 Train Scraper Demo")
    print("=" * 50)

    # Setup
    config = get_config()
    setup_logging()

    print("1. Configuration loaded:")
    print(f"   Max workers: {config.scraping.max_workers}")
    print(f"   Request delay: {config.scraping.request_delay}")
    print(f"   Output directory: {config.data.output_dir}")

    # Initialize components
    print("\n2. Initializing components...")
    scraper = IntelligentTrainScraper()
    parser = TrainStatusParser()
    processor = DataProcessor()
    proxy_manager = get_proxy_manager()
    ua_manager = get_user_agent_manager()

    print("   ✅ All components initialized")

    # Load train numbers
    print("\n3. Loading train data...")
    train_numbers = scraper.load_train_numbers()
    print(f"   📊 Found {len(train_numbers)} trains")

    # Show sample trains
    print("\n4. Sample trains:")
    for i, train in enumerate(train_numbers[:10]):
        print("2d")

    # Test single train processing (without actual HTTP request)
    print("\n5. Testing data processing pipeline...")

    # Sample data for testing
    sample_data = {
        'train_info': {
            'train_number': '01139',
            'train_name': 'NGP MAO SPECIAL'
        },
        'route': [
            {
                'sequence': 1,
                'station_name': 'NAGPUR JN.',
                'station_code': 'NGP',
                'delay_minutes': 3
            }
        ]
    }

    # Test data processing
    if processor.validate_train_data(sample_data):
        print("   ✅ Data validation passed")
        cleaned_data = processor.clean_train_data(sample_data)
        print("   ✅ Data cleaning completed")
        stats = processor.generate_statistics(cleaned_data)
        print(f"   📈 Statistics: {stats['total_stations']} stations, {stats.get('max_delay', 0)} max delay")

    print("\n6. Component status:")
    print(f"   🔄 Proxy Manager: {len(proxy_manager.proxies)} proxies available")
    print(f"   🎭 User Agent Manager: {len(ua_manager.user_agents)} user agents loaded")
    print(f"   📁 Output Directory: {config.get_full_path(config.data.output_dir)}")

    print("\n✅ Demo completed successfully!")
    print("\nTo start actual scraping:")
    print("  python main.py batch --workers 3 --max-trains 10")


def demo_advanced_usage():
    """Demonstrate advanced usage patterns"""
    print("\n🔧 Advanced Usage Examples:")
    print("-" * 30)

    print("1. Custom configuration:")
    print("   from src.core.config import get_config")
    print("   config = get_config()")
    print("   config.scraping.max_workers = 10")

    print("\n2. Programmatic scraping:")
    print("   from src.scrapers.intelligent_scraper import IntelligentTrainScraper")
    print("   scraper = IntelligentTrainScraper(max_workers=5)")
    print("   result = scraper.process_single_train('01139')")

    print("\n3. Data processing:")
    print("   from src.parsers.data_processor import DataProcessor")
    print("   processor = DataProcessor()")
    print("   cleaned_data = processor.clean_train_data(raw_data)")

    print("\n4. Custom logging:")
    print("   from src.core.logger import get_scraper_logger")
    print("   logger = get_scraper_logger()")
    print("   logger.log_train_start('01139', '31-Aug-2025')")


if __name__ == "__main__":
    demo_basic_usage()
    demo_advanced_usage()
