#!/usr/bin/env python3
"""
Main Entry Point for Train Data Scraper

This script provides a unified interface to all scraping and processing functionality.
"""

import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.config import get_config, Config
from src.core.logger import setup_logging
from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser
from src.parsers.data_processor import DataProcessor
from src.utils.proxy_manager import get_proxy_manager
from src.utils.user_agent_manager import get_user_agent_manager


def setup_environment():
    """Setup the scraping environment"""
    print("🚂 Setting up Train Data Scraper Environment...")

    # Ensure directories exist
    config = get_config()
    config.ensure_directories()

    # Setup logging
    setup_logging()

    print("✅ Environment setup complete")


def run_batch_scraping(args):
    """Run batch scraping operation"""
    print("📦 Starting Batch Train Data Scraping...")

    scraper = IntelligentTrainScraper(max_workers=args.workers)

    # Load train numbers
    train_numbers = scraper.load_train_numbers()
    if args.max_trains:
        train_numbers = train_numbers[:args.max_trains]

    print(f"🎯 Processing {len(train_numbers)} trains")

    # Run batch processing
    results = scraper.process_all_trains(args.output_dir)

    print("✅ Batch scraping completed!")


def run_single_scraping(args):
    """Run single train scraping"""
    print(f"🚂 Scraping data for train {args.train_no}...")

    scraper = IntelligentTrainScraper()

    # Scrape data
    response = scraper.process_single_train(args.train_no)

    if response.get('success'):
        print("✅ Data scraped successfully!")

        # Parse if requested
        if args.parse:
            parser = TrainStatusParser()
            parsed_data = parser.parse_html_content(response.get('content', ''))

            if parsed_data:
                # Save parsed data
                import json
                output_file = f"train_{args.train_no}_parsed.json"
                with open(output_file, 'w') as f:
                    json.dump(parsed_data, f, indent=2)

                print(f"📄 Parsed data saved to {output_file}")
    else:
        print("❌ Failed to scrape data")


def run_data_processing(args):
    """Run data processing operations"""
    print("🔧 Processing train data...")

    processor = DataProcessor()

    # Process files
    if args.input_dir and args.output_dir:
        from src.parsers.data_processor import process_batch_data
        process_batch_data(args.input_dir, args.output_dir)
        print("✅ Data processing completed!")
    else:
        print("❌ Please specify input and output directories")


def run_environment_test(args):
    """Run environment test"""
    print("🧪 Testing environment...")

    try:
        # Test imports
        from src.core.config import get_config
        from src.scrapers.intelligent_scraper import IntelligentTrainScraper
        from src.parsers.html_parser import TrainStatusParser

        config = get_config()
        print("✅ All imports successful")

        # Test basic functionality
        scraper = IntelligentTrainScraper()
        parser = TrainStatusParser()

        print("✅ Core components initialized")

        # Test proxy and user agent managers
        proxy_manager = get_proxy_manager()
        ua_manager = get_user_agent_manager()

        print("✅ Proxy and User Agent managers ready")

        print("🎉 Environment test passed!")

    except Exception as e:
        print(f"❌ Environment test failed: {e}")
        return False

    return True


def run_dashboard(args):
    """Run the web dashboard"""
    print("🚀 Starting Train Data Scraper Dashboard...")

    try:
        from dashboard import main as dashboard_main
        dashboard_main()
    except ImportError as e:
        print(f"❌ Dashboard not available: {e}")
        print("Install Flask: pip install flask plotly")
        return


def run_complete_batch(args):
    """Run complete batch processing for all trains"""
    print("🚂 Starting Complete Batch Processing for ALL Trains...")

    try:
        from batch_scrape_all import CompleteBatchProcessor
        processor = CompleteBatchProcessor(
            max_workers=getattr(args, 'workers', 5),
            max_trains=getattr(args, 'max_trains', None)
        )
        processor.run_complete_batch_processing()
    except ImportError as e:
        print(f"❌ Batch processor not available: {e}")
        return


def show_info(args):
    """Show system information"""
    print("🚂 Train Data Scraper Information")
    print("=" * 40)

    config = get_config()
    print(f"Version: {config.__class__.__module__.split('.')[0] if hasattr(config, '__version__') else '1.0.0'}")
    print(f"Config File: {config.get_full_path('config/default.json')}")
    print(f"Data Directory: {config.get_full_path(config.data.output_dir)}")
    print(f"Log File: {config.get_full_path(config.data.log_file)}")

    # Show component status
    try:
        proxy_manager = get_proxy_manager()
        print(f"Proxy Manager: ✅ ({len(proxy_manager.proxies)} proxies)")
    except:
        print("Proxy Manager: ❌")

    try:
        ua_manager = get_user_agent_manager()
        print(f"User Agent Manager: ✅ ({len(ua_manager.user_agents)} agents)")
    except:
        print("User Agent Manager: ❌")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Train Data Scraper - Intelligent train data collection and processing',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test environment
  python main.py test

  # Scrape single train
  python main.py scrape 01139 --parse

  # Batch scraping
  python main.py batch --workers 5 --max-trains 100

  # Process data
  python main.py process --input-dir data/raw --output-dir data/processed

  # Show info
  python main.py info
        """
    )

    parser.add_argument('command', choices=['test', 'scrape', 'batch', 'process', 'info', 'dashboard', 'scrape-all'],
                       help='Command to execute')

    # Global options
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')

    # Subparsers for specific commands
    subparsers = parser.add_subparsers(dest='subcommand')

    # Scrape single train
    scrape_parser = subparsers.add_parser('scrape', help='Scrape single train')
    scrape_parser.add_argument('train_no', help='Train number')
    scrape_parser.add_argument('--date', help='Journey date (DD-MMM-YYYY)')
    scrape_parser.add_argument('--parse', action='store_true', help='Parse HTML to JSON')

    # Batch scraping
    batch_parser = subparsers.add_parser('batch', help='Batch scraping')
    batch_parser.add_argument('--workers', type=int, default=5, help='Number of workers')
    batch_parser.add_argument('--max-trains', type=int, help='Maximum trains to process')
    batch_parser.add_argument('--output-dir', default='data/output', help='Output directory')

    # Complete batch processing for all trains
    scrape_all_parser = subparsers.add_parser('scrape-all', help='Scrape all trains from trainNumber.txt')
    scrape_all_parser.add_argument('--workers', type=int, default=5, help='Number of workers')
    scrape_all_parser.add_argument('--max-trains', type=int, help='Maximum trains to process (for testing)')

    # Data processing
    process_parser = subparsers.add_parser('process', help='Process data')
    process_parser.add_argument('--input-dir', help='Input directory')
    process_parser.add_argument('--output-dir', help='Output directory')

    args = parser.parse_args()

    # Load custom config if provided
    if args.config:
        global_config = Config(args.config)
    else:
        global_config = get_config()

    # Setup environment
    setup_environment()

    # Execute command
    if args.subcommand == 'test':
        run_environment_test(args)
    elif args.subcommand == 'scrape':
        run_single_scraping(args)
    elif args.subcommand == 'batch':
        run_batch_scraping(args)
    elif args.subcommand == 'process':
        run_data_processing(args)
    elif args.subcommand == 'info':
        show_info(args)
    elif args.subcommand == 'dashboard':
        run_dashboard(args)
    elif args.subcommand == 'scrape-all':
        run_complete_batch(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
