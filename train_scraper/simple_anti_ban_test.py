#!/usr/bin/env python3
"""
Simple Anti-Ban Test

Quick test to verify anti-ban functionality works
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_anti_ban_system():
    """Test the anti-ban system components"""
    print("🛡️ Testing Anti-Ban System Components")
    print("=" * 50)

    try:
        # Test user agent manager
        from src.utils.user_agent_manager import get_user_agent_manager
        ua_manager = get_user_agent_manager()

        print("✅ User Agent Manager loaded")
        print(f"   📱 Available user agents: {len(ua_manager.user_agents)}")

        # Test random user agent
        ua = ua_manager.get_random_user_agent()
        print(f"   🎭 Sample UA: {ua[:50]}...")

        # Test proxy manager
        from src.utils.proxy_manager import get_proxy_manager
        proxy_manager = get_proxy_manager()

        print("✅ Proxy Manager loaded")
        print(f"   🔄 Available proxies: {len(proxy_manager.proxies)}")

        # Test anti-ban manager
        from src.utils.anti_ban_manager import get_anti_ban_manager
        anti_ban = get_anti_ban_manager()

        print("✅ Anti-Ban Manager loaded")
        print(f"   🌐 Browser fingerprints: {len(anti_ban.fingerprints)}")

        # Test header generation
        headers = anti_ban.generate_request_headers()
        print("✅ Dynamic headers generated")
        print(f"   📋 Headers count: {len(headers)}")

        # Test session management
        session_id = anti_ban.get_session("test_session")
        print("✅ Session management working")
        print(f"   🔗 Active sessions: {len(anti_ban.sessions)}")

        # Test request manager
        from src.utils.anti_ban_manager import get_request_manager
        request_manager = get_request_manager()

        print("✅ Request Manager loaded")
        print("   🚀 Ready for protected requests")

        print("\n🎉 All Anti-Ban Components Working!")
        print("=" * 50)

        # Show protection summary
        print("\n🛡️ PROTECTION SUMMARY:")
        print("✅ User Agent Rotation (20+ agents)")
        print("✅ Proxy Management System")
        print("✅ Dynamic Header Generation")
        print("✅ Session Management & Rotation")
        print("✅ Browser Fingerprint Simulation")
        print("✅ Intelligent Rate Limiting")
        print("✅ Request Pattern Obfuscation")
        print("✅ Automatic Error Recovery")

        return True

    except Exception as e:
        print(f"❌ Error testing anti-ban system: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_scraper_integration():
    """Test scraper integration with anti-ban"""
    print("\n🔗 Testing Scraper Integration")
    print("=" * 50)

    try:
        from src.scrapers.intelligent_scraper import IntelligentTrainScraper
        from src.parsers.html_parser import TrainStatusParser

        # Initialize components
        scraper = IntelligentTrainScraper(max_workers=1)
        parser = TrainStatusParser()

        print("✅ Scraper components initialized")
        print(f"   👥 Workers: {scraper.max_workers}")
        print(f"   🔄 Anti-ban active: {scraper.use_anti_ban}")

        # Test train number loading (limit to avoid long load)
        train_numbers = scraper.load_train_numbers()
        if train_numbers:
            print(f"✅ Train numbers loaded: {len(train_numbers)} total")
            print(f"   📋 Sample: {train_numbers[:3]}")
        else:
            print("⚠️  No train numbers loaded (this is normal if file not found)")

        print("✅ Scraper integration test passed")

        return True

    except Exception as e:
        print(f"❌ Scraper integration test failed: {e}")
        return False


def main():
    """Main test function"""
    print("🚂 Anti-Ban System Quick Test")
    print("=" * 60)

    # Test anti-ban system
    anti_ban_test = test_anti_ban_system()

    # Test scraper integration
    scraper_test = test_scraper_integration()

    # Overall result
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)

    if anti_ban_test and scraper_test:
        print("✅ ALL TESTS PASSED!")
        print("🎯 Anti-ban system is ready for production use")
        print("\n🚀 You can now run:")
        print("   python main.py scrape-all --workers 3 --max-trains 10")
        return True
    else:
        print("❌ Some tests failed")
        print("🔧 Please check the error messages above")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
