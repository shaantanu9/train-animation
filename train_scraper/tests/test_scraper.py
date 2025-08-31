#!/usr/bin/env python3
"""
Comprehensive test suite for the Train Scraper system
"""

import unittest
import json
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.core.config import Config, get_config
from src.core.logger import get_scraper_logger
from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser
from src.parsers.data_processor import DataProcessor
from src.utils.proxy_manager import ProxyManager
from src.utils.user_agent_manager import UserAgentManager


class TestConfig(unittest.TestCase):
    """Test configuration management"""

    def setUp(self):
        """Setup test fixtures"""
        self.config = Config()

    def test_config_initialization(self):
        """Test config initializes with default values"""
        self.assertIsInstance(self.config.scraping.max_workers, int)
        self.assertIsInstance(self.config.data.output_dir, str)
        self.assertEqual(self.config.scraping.max_workers, 5)

    def test_config_from_env(self):
        """Test loading config from environment variables"""
        with patch.dict('os.environ', {'SCRAPER_MAX_WORKERS': '10'}):
            config = Config()
            self.assertEqual(config.scraping.max_workers, 10)

    def test_config_validation(self):
        """Test config validation"""
        self.assertTrue(hasattr(self.config, 'scraping'))
        self.assertTrue(hasattr(self.config, 'data'))
        self.assertTrue(hasattr(self.config, 'api'))


class TestUserAgentManager(unittest.TestCase):
    """Test user agent management"""

    def setUp(self):
        """Setup test fixtures"""
        self.ua_manager = UserAgentManager()
        self.ua_manager.load_user_agents()

    def test_user_agent_loading(self):
        """Test user agent loading"""
        self.assertGreater(len(self.ua_manager.user_agents), 0)
        self.assertIsInstance(self.ua_manager.user_agents[0], str)

    def test_random_user_agent(self):
        """Test random user agent selection"""
        ua1 = self.ua_manager.get_random_user_agent()
        ua2 = self.ua_manager.get_random_user_agent()

        self.assertIsInstance(ua1, str)
        self.assertIsInstance(ua2, str)
        # They can be the same (random), so we don't assert they're different

    def test_rotating_user_agent(self):
        """Test rotating user agent"""
        ua1 = self.ua_manager.get_rotating_user_agent()
        ua2 = self.ua_manager.get_rotating_user_agent()

        self.assertIsInstance(ua1, str)
        self.assertIsInstance(ua2, str)

    def test_usage_tracking(self):
        """Test user agent usage tracking"""
        initial_usage = len(self.ua_manager.usage_stats)
        self.ua_manager.get_random_user_agent()
        self.assertGreater(len(self.ua_manager.usage_stats), initial_usage)


class TestProxyManager(unittest.TestCase):
    """Test proxy management"""

    def setUp(self):
        """Setup test fixtures"""
        self.proxy_manager = ProxyManager()
        self.proxy_manager.load_proxies(['http://proxy1.example.com:8080', None])

    def test_proxy_loading(self):
        """Test proxy loading"""
        self.assertGreater(len(self.proxy_manager.proxies), 0)

    def test_proxy_validation_mock(self):
        """Test proxy validation with mock"""
        with patch.object(self.proxy_manager, 'validate_proxy', return_value=True):
            self.proxy_manager.validate_all_proxies()
            self.assertGreater(len(self.proxy_manager.working_proxies), 0)

    def test_random_proxy(self):
        """Test random proxy selection"""
        proxy = self.proxy_manager.get_random_proxy()
        # Can be None if no working proxies
        self.assertTrue(proxy is None or isinstance(proxy, dict))


class TestDataProcessor(unittest.TestCase):
    """Test data processing functionality"""

    def setUp(self):
        """Setup test fixtures"""
        self.processor = DataProcessor()
        self.sample_data = {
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

    def test_data_validation_valid(self):
        """Test validation of valid data"""
        self.assertTrue(self.processor.validate_train_data(self.sample_data))

    def test_data_validation_invalid(self):
        """Test validation of invalid data"""
        invalid_data = {'invalid': 'data'}
        self.assertFalse(self.processor.validate_train_data(invalid_data))

    def test_data_cleaning(self):
        """Test data cleaning"""
        cleaned = self.processor.clean_train_data(self.sample_data.copy())
        self.assertIn('train_info', cleaned)
        self.assertIn('route', cleaned)

    def test_statistics_generation(self):
        """Test statistics generation"""
        stats = self.processor.generate_statistics(self.sample_data)
        self.assertIn('total_stations', stats)
        self.assertEqual(stats['total_stations'], 1)

    @patch('builtins.open')
    @patch('json.dump')
    def test_data_export(self, mock_json_dump, mock_open):
        """Test data export"""
        self.processor.save_processed_data(self.sample_data, 'test.json')
        mock_json_dump.assert_called_once()


class TestTrainStatusParser(unittest.TestCase):
    """Test HTML parsing functionality"""

    def setUp(self):
        """Setup test fixtures"""
        self.parser = TrainStatusParser()
        self.sample_html = """
        <html>
        <body>
        <div class="w3-panel w3-round w3-blue">
        <h3>01139 NGP MAO SPECIAL</h3>
        </div>
        <div class="w3-container">
        <b>NAGPUR JN.</b>
        <span class="w3-round w3-orange">PF 6</span>
        </div>
        </body>
        </html>
        """

    def test_parser_initialization(self):
        """Test parser initialization"""
        self.assertIsInstance(self.parser, TrainStatusParser)

    def test_html_parsing(self):
        """Test HTML parsing"""
        result = self.parser.parse_html_content(self.sample_html)
        # Result should be a dict, even if parsing fails due to complex HTML
        self.assertIsInstance(result, dict)


class TestIntelligentScraper(unittest.TestCase):
    """Test intelligent scraper functionality"""

    def setUp(self):
        """Setup test fixtures"""
        self.scraper = IntelligentTrainScraper()

    def test_scraper_initialization(self):
        """Test scraper initialization"""
        self.assertIsInstance(self.scraper, IntelligentTrainScraper)
        self.assertGreater(self.scraper.max_workers, 0)

    def test_train_number_loading(self):
        """Test loading train numbers"""
        train_numbers = self.scraper.load_train_numbers()
        # Should return a list
        self.assertIsInstance(train_numbers, list)

    @patch('src.scrapers.intelligent_scraper.IntelligentTrainScraper.make_request')
    def test_single_train_processing_mock(self, mock_request):
        """Test single train processing with mock"""
        mock_request.return_value = {
            'success': True,
            'content': '<html></html>',
            'train_no': '01139'
        }

        result = self.scraper.process_single_train('01139')
        self.assertIn('success', result)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""

    def setUp(self):
        """Setup integration test fixtures"""
        self.config = get_config()
        self.scraper = IntelligentTrainScraper()
        self.parser = TrainStatusParser()
        self.processor = DataProcessor()

    def test_component_integration(self):
        """Test integration between components"""
        # Test that all components can be initialized together
        self.assertIsNotNone(self.config)
        self.assertIsNotNone(self.scraper)
        self.assertIsNotNone(self.parser)
        self.assertIsNotNone(self.processor)

    def test_data_flow(self):
        """Test the complete data flow"""
        sample_data = {
            'train_info': {'train_number': '01139', 'train_name': 'TEST'},
            'route': [{'sequence': 1, 'station_name': 'TEST STATION'}]
        }

        # Test validation
        self.assertTrue(self.processor.validate_train_data(sample_data))

        # Test cleaning
        cleaned = self.processor.clean_train_data(sample_data)
        self.assertIsNotNone(cleaned)

        # Test statistics
        stats = self.processor.generate_statistics(cleaned)
        self.assertIsInstance(stats, dict)


class TestErrorHandling(unittest.TestCase):
    """Test error handling scenarios"""

    def setUp(self):
        """Setup test fixtures"""
        self.processor = DataProcessor()

    def test_invalid_data_handling(self):
        """Test handling of invalid data"""
        # Test with None
        self.assertFalse(self.processor.validate_train_data(None))
        # Test with non-dict
        self.assertFalse(self.processor.validate_train_data("invalid"))
        # Test with empty dict
        self.assertFalse(self.processor.validate_train_data({}))

    def test_missing_fields_handling(self):
        """Test handling of missing fields"""
        incomplete_data = {'train_info': {}}
        self.assertFalse(self.processor.validate_train_data(incomplete_data))

    def test_empty_route_handling(self):
        """Test handling of empty route data"""
        empty_route_data = {
            'train_info': {'train_number': '01139'},
            'route': []
        }
        self.assertFalse(self.processor.validate_train_data(empty_route_data))


def run_specific_test(test_class, test_method):
    """Run a specific test method"""
    suite = unittest.TestSuite()
    suite.addTest(test_class(test_method))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


def main():
    """Main test runner with options"""
    if len(sys.argv) > 1:
        # Run specific test
        if len(sys.argv) == 3:
            test_class_name = sys.argv[1]
            test_method = sys.argv[2]

            test_classes = {
                'config': TestConfig,
                'useragent': TestUserAgentManager,
                'proxy': TestProxyManager,
                'processor': TestDataProcessor,
                'parser': TestTrainStatusParser,
                'scraper': TestIntelligentScraper,
                'integration': TestIntegration,
                'error': TestErrorHandling
            }

            if test_class_name in test_classes:
                success = run_specific_test(test_classes[test_class_name], test_method)
                sys.exit(0 if success else 1)
            else:
                print(f"Unknown test class: {test_class_name}")
                sys.exit(1)

    # Run all tests
    print("🚂 Running complete test suite...")
    print("=" * 60)

    # Discover and run all tests
    loader = unittest.TestLoader()
    start_dir = Path(__file__).parent
    suite = loader.discover(start_dir, pattern='test_*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")

    if result.wasSuccessful():
        print("✅ All tests passed!")
        return True
    else:
        print("❌ Some tests failed")
        if result.failures:
            print("\nFailures:")
            for test, traceback in result.failures:
                print(f"  • {test}")
        if result.errors:
            print("\nErrors:")
            for test, traceback in result.errors:
                print(f"  • {test}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
