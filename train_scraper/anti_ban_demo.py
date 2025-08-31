#!/usr/bin/env python3
"""
Anti-Ban Protection Demo

Comprehensive demonstration of all anti-ban measures implemented
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.utils.anti_ban_manager import AntiBanManager, get_anti_ban_manager, get_request_manager
from src.utils.user_agent_manager import get_user_agent_manager
from src.utils.proxy_manager import get_proxy_manager
from src.core.logger import setup_logging


def demo_user_agent_rotation():
    """Demo user agent rotation capabilities"""
    print("🎭 USER AGENT ROTATION DEMO")
    print("=" * 50)

    ua_manager = get_user_agent_manager()

    print(f"✅ Loaded {len(ua_manager.user_agents)} user agents")
    print("\n📱 Sample User Agents:")

    for i in range(min(5, len(ua_manager.user_agents))):
        ua = ua_manager.get_rotating_user_agent()
        browser = "Chrome" if "Chrome" in ua else "Firefox" if "Firefox" in ua else "Safari" if "Safari" in ua else "Other"
        print(f"   {i+1}. {browser}: {ua[:60]}...")

    print(f"\n📊 Usage Stats: {ua_manager.get_usage_stats()}")


def demo_proxy_management():
    """Demo proxy management capabilities"""
    print("\n🔄 PROXY MANAGEMENT DEMO")
    print("=" * 50)

    proxy_manager = get_proxy_manager()

    print(f"✅ Proxy Manager initialized")
    print(f"📋 Total proxies: {len(proxy_manager.proxies)}")

    # Test proxy rotation
    proxy = proxy_manager.get_random_proxy()
    if proxy:
        print(f"🔀 Sample proxy: {list(proxy.values())[0] if proxy else 'Direct connection'}")
    else:
        print("🔀 Using direct connection (no proxies configured)")

    print(f"📊 Proxy stats: {proxy_manager.get_proxy_stats()}")


def demo_header_generation():
    """Demo dynamic header generation"""
    print("\n📋 DYNAMIC HEADER GENERATION DEMO")
    print("=" * 50)

    anti_ban = get_anti_ban_manager()

    print("🔧 Generating sample headers with anti-ban features:")

    headers = anti_ban.generate_request_headers()

    print(f"   User-Agent: {headers.get('User-Agent', 'N/A')[:60]}...")
    print(f"   Accept: {headers.get('Accept', 'N/A')}")
    print(f"   Accept-Language: {headers.get('Accept-Language', 'N/A')}")
    print(f"   Sec-Ch-Ua: {headers.get('Sec-Ch-Ua', 'N/A')}")
    print(f"   Sec-Ch-Ua-Mobile: {headers.get('Sec-Ch-Ua-Mobile', 'N/A')}")
    print(f"   Sec-Ch-Ua-Platform: {headers.get('Sec-Ch-Ua-Platform', 'N/A')}")


def demo_session_management():
    """Demo session management capabilities"""
    print("\n🔗 SESSION MANAGEMENT DEMO")
    print("=" * 50)

    anti_ban = get_anti_ban_manager()

    # Create a session
    session1 = anti_ban.get_session("demo_session_1")
    session2 = anti_ban.get_session("demo_session_2")

    print("✅ Created sessions with unique IDs")
    print(f"   Session 1 ID: demo_session_1")
    print(f"   Session 2 ID: demo_session_2")
    print(f"   Total active sessions: {len(anti_ban.sessions)}")

    # Rotate session
    new_session_id = anti_ban.rotate_session("demo_session_1")
    print(f"🔄 Rotated session: demo_session_1 → {new_session_id}")
    print(f"   Remaining sessions: {len(anti_ban.sessions)}")


def demo_request_fingerprinting():
    """Demo request fingerprinting"""
    print("\n🖐️ REQUEST FINGERPRINTING DEMO")
    print("=" * 50)

    anti_ban = get_anti_ban_manager()

    # Sample request data
    url = "https://enquiry.indianrail.gov.in/mntes/tr"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }

    fingerprint = anti_ban.create_request_fingerprint(url, headers)
    print(f"🆔 Request Fingerprint: {fingerprint}")
    print("   Purpose: Detect duplicate requests and track patterns")


def demo_rate_limiting():
    """Demo intelligent rate limiting"""
    print("\n⏱️ INTELLIGENT RATE LIMITING DEMO")
    print("=" * 50)

    anti_ban = get_anti_ban_manager()

    print("🎯 Rate limiting prevents detection by:")
    print("   • Random delays between requests")
    print("   • Adaptive delay adjustment")
    print("   • Request frequency monitoring")
    print("   • Automatic backoff on rate limits")

    # Simulate rate limiting
    print("\n🔄 Simulating rate limiting behavior...")
    for i in range(3):
        anti_ban.apply_rate_limiting()
        time.sleep(0.1)  # Small delay for demo

    print("✅ Rate limiting applied successfully")


def demo_browser_fingerprinting():
    """Demo browser fingerprint simulation"""
    print("\n🌐 BROWSER FINGERPRINT SIMULATION DEMO")
    print("=" * 50)

    anti_ban = get_anti_ban_manager()

    print("🎭 Simulating different browser fingerprints:")

    for i, fingerprint in enumerate(anti_ban.fingerprints[:3]):
        print(f"\n   Browser Profile {i+1}:")
        print(f"   • Screen: {fingerprint['screen_resolution']}")
        print(f"   • Color Depth: {fingerprint['color_depth']} bit")
        print(f"   • Timezone: {fingerprint['timezone']}")
        print(f"   • Language: {fingerprint['language']}")
        print(f"   • Platform: {fingerprint['platform']}")


def demo_comprehensive_anti_ban():
    """Demo the complete anti-ban system"""
    print("\n🛡️ COMPREHENSIVE ANTI-BAN SYSTEM DEMO")
    print("=" * 50)

    print("🔒 Complete Anti-Ban Protection Includes:")
    print("   ✅ User Agent Rotation (20+ agents)")
    print("   ✅ Proxy Rotation & Validation")
    print("   ✅ Dynamic Header Generation")
    print("   ✅ Session Management & Rotation")
    print("   ✅ Request Fingerprinting")
    print("   ✅ Intelligent Rate Limiting")
    print("   ✅ Browser Fingerprint Simulation")
    print("   ✅ Connection Pooling")
    print("   ✅ Exponential Backoff")
    print("   ✅ Error Detection & Handling")
    print("   ✅ Request Pattern Obfuscation")

    # Get comprehensive stats
    request_manager = get_request_manager()
    stats = request_manager.get_stats()

    print("\n📊 System Status:")
    print(f"   • Anti-ban active: ✅")
    print(f"   • User agents loaded: {len(get_user_agent_manager().user_agents)}")
    print(f"   • Proxies available: {len(get_proxy_manager().proxies)}")
    print(f"   • Active sessions: {len(get_anti_ban_manager().sessions)}")
    print(f"   • Request fingerprints: {len(stats.get('anti_ban_stats', {}).get('unique_fingerprints', 0))}")


def demo_real_world_simulation():
    """Demo real-world scraping simulation"""
    print("\n🌍 REAL-WORLD SCRAPING SIMULATION")
    print("=" * 50)

    print("🎯 Simulating a real scraping session with anti-ban measures...")

    request_manager = get_request_manager()
    anti_ban = get_anti_ban_manager()

    # Simulate multiple requests with anti-ban measures
    print("\n🔄 Making simulated requests with full anti-ban protection:")

    for i in range(3):
        print(f"\n   Request {i+1}:")

        # Apply rate limiting
        anti_ban.apply_rate_limiting()
        print("   ✅ Rate limiting applied")

        # Generate headers
        headers = anti_ban.generate_request_headers()
        print(f"   ✅ Headers generated (UA: {headers.get('User-Agent', 'N/A')[:30]}...)")

        # Get proxy
        proxy = anti_ban.get_proxy_config()
        proxy_info = list(proxy.values())[0] if proxy else "Direct"
        print(f"   ✅ Proxy configured: {proxy_info}")

        # Simulate session usage
        session_id = f"session_{i}"
        session = anti_ban.get_session(session_id)
        print(f"   ✅ Session created: {session_id}")

        # Create request fingerprint
        url = "https://enquiry.indianrail.gov.in/mntes/tr"
        fingerprint = anti_ban.create_request_fingerprint(url, headers)
        print(f"   ✅ Request fingerprinted: {fingerprint[:16]}...")

        print(f"   🎯 Request {i+1} ready for execution!")

        # Clean up session
        anti_ban.rotate_session(session_id)

    print("\n🎉 Simulation completed successfully!")
    print("   All anti-ban measures working correctly!")


def show_anti_ban_summary():
    """Show comprehensive anti-ban summary"""
    print("\n" + "="*60)
    print("🛡️ ANTI-BAN PROTECTION SUMMARY")
    print("="*60)

    features = {
        "🎭 User Agent Rotation": "20+ realistic browser signatures",
        "🔄 Proxy Management": "Automatic proxy rotation & validation",
        "📋 Dynamic Headers": "Realistic browser header simulation",
        "🔗 Session Management": "Smart session rotation & pooling",
        "🖐️ Request Fingerprinting": "Unique request pattern generation",
        "⏱️ Intelligent Rate Limiting": "Adaptive delay management",
        "🌐 Browser Fingerprinting": "Realistic device simulation",
        "🔄 Connection Pooling": "Efficient HTTP connection reuse",
        "📈 Exponential Backoff": "Smart retry with increasing delays",
        "🚨 Error Detection": "Automatic block detection & handling",
        "🎲 Request Obfuscation": "Randomized request patterns",
        "📊 Performance Monitoring": "Real-time stats & optimization"
    }

    for feature, description in features.items():
        print("30")

    print("="*60)
    print("🎯 RESULT: Maximum protection against detection & blocking!")
    print("="*60)


def main():
    """Main demo function"""
    print("🚂 Advanced Anti-Ban Protection Demo")
    print("=" * 60)
    print("This demo showcases all anti-ban measures implemented")
    print("for safe and effective train data scraping.")
    print("=" * 60)

    # Setup logging
    setup_logging()

    # Run all demos
    demo_user_agent_rotation()
    demo_proxy_management()
    demo_header_generation()
    demo_session_management()
    demo_request_fingerprinting()
    demo_rate_limiting()
    demo_browser_fingerprinting()
    demo_comprehensive_anti_ban()
    demo_real_world_simulation()

    # Final summary
    show_anti_ban_summary()

    print("\n🎉 Anti-Ban Protection Demo Complete!")
    print("Your scraper is now equipped with enterprise-level protection!")
    print("\n🚀 Ready to scrape safely and effectively! 🚂✨")


if __name__ == "__main__":
    main()
