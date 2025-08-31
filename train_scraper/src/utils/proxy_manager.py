#!/usr/bin/env python3
"""
Proxy Manager for Intelligent Scraping

Manages proxy rotation, validation, and health checking.
"""

import requests
import time
import threading
import random
from typing import List, Dict, Optional
from urllib.parse import urlparse


class ProxyManager:
    """Manages proxy rotation and validation"""

    def __init__(self):
        self.proxies = []
        self.working_proxies = []
        self.failed_proxies = set()
        self.proxy_stats = {}
        self.lock = threading.Lock()

        # Test URL for proxy validation
        self.test_url = "https://httpbin.org/ip"

    def load_proxies(self, proxy_list: List[str] = None):
        """Load proxies from list or use defaults"""
        if proxy_list is None:
            # Default proxies (replace with your own)
            proxy_list = [
                None,  # Direct connection
                # Add your proxies here
                # "http://proxy1.example.com:8080",
                # "https://proxy2.example.com:8080",
            ]

        self.proxies = proxy_list
        print(f"Loaded {len(self.proxies)} proxies")

    def validate_proxy(self, proxy: str, timeout: int = 10) -> bool:
        """Validate if proxy is working"""
        if proxy is None:
            return True  # Direct connection always works

        try:
            response = requests.get(
                self.test_url,
                proxies={'http': proxy, 'https': proxy},
                timeout=timeout,
                verify=False
            )
            return response.status_code == 200
        except:
            return False

    def validate_all_proxies(self):
        """Validate all proxies and update working list"""
        print("🔍 Validating proxies...")

        working = []
        for proxy in self.proxies:
            if self.validate_proxy(proxy):
                working.append(proxy)
                print(f"✅ {proxy or 'Direct'} - Working")
            else:
                print(f"❌ {proxy or 'Direct'} - Failed")

        self.working_proxies = working
        print(f"📊 Found {len(working)} working proxies")

    def get_random_proxy(self) -> Optional[Dict[str, str]]:
        """Get random working proxy"""
        with self.lock:
            if not self.working_proxies:
                return None

            proxy = random.choice(self.working_proxies)

            # Track usage stats
            if proxy not in self.proxy_stats:
                self.proxy_stats[proxy] = {'uses': 0, 'fails': 0}

            self.proxy_stats[proxy]['uses'] += 1

            return {'http': proxy, 'https': proxy} if proxy else None

    def mark_proxy_failed(self, proxy: str):
        """Mark proxy as failed"""
        with self.lock:
            if proxy in self.working_proxies:
                self.working_proxies.remove(proxy)
                self.failed_proxies.add(proxy)

            if proxy in self.proxy_stats:
                self.proxy_stats[proxy]['fails'] += 1

            print(f"🚫 Proxy {proxy} marked as failed")

    def get_proxy_stats(self) -> Dict:
        """Get proxy usage statistics"""
        return {
            'total_proxies': len(self.proxies),
            'working_proxies': len(self.working_proxies),
            'failed_proxies': len(self.failed_proxies),
            'stats': self.proxy_stats
        }

    def refresh_proxies(self):
        """Refresh proxy list by re-validating failed proxies"""
        print("🔄 Refreshing proxies...")

        to_revalidate = list(self.failed_proxies)
        self.failed_proxies.clear()

        for proxy in to_revalidate:
            if self.validate_proxy(proxy):
                self.working_proxies.append(proxy)
                print(f"✅ {proxy} - Recovered")
            else:
                self.failed_proxies.add(proxy)

        print(f"📊 After refresh: {len(self.working_proxies)} working, {len(self.failed_proxies)} failed")


class FreeProxyScraper:
    """Scrape free proxies from public sources"""

    def __init__(self):
        self.sources = [
            "https://free-proxy-list.net/",
            "https://www.sslproxies.org/",
            "https://free-proxy-list.com/",
        ]

    def scrape_proxies(self) -> List[str]:
        """Scrape proxies from free proxy websites"""
        proxies = []

        for source in self.sources:
            try:
                print(f"Scraping {source}...")
                response = requests.get(source, timeout=10)

                if response.status_code == 200:
                    # Parse proxies from HTML (simplified)
                    # In production, use BeautifulSoup for proper parsing
                    lines = response.text.split('\n')
                    for line in lines:
                        if self._is_valid_proxy_line(line):
                            proxy = self._extract_proxy(line)
                            if proxy:
                                proxies.append(proxy)

            except Exception as e:
                print(f"Error scraping {source}: {e}")

        return list(set(proxies))  # Remove duplicates

    def _is_valid_proxy_line(self, line: str) -> bool:
        """Check if line contains proxy information"""
        # Simple check - look for IP:port pattern
        import re
        return bool(re.search(r'\d+\.\d+\.\d+\.\d+:\d+', line))

    def _extract_proxy(self, line: str) -> Optional[str]:
        """Extract proxy from line"""
        import re
        match = re.search(r'(\d+\.\d+\.\d+\.\d+:\d+)', line)
        if match:
            ip_port = match.group(1)
            return f"http://{ip_port}"
        return None


# Global proxy manager instance
proxy_manager = ProxyManager()


def get_proxy_manager() -> ProxyManager:
    """Get global proxy manager instance"""
    return proxy_manager


def setup_proxies():
    """Setup proxy manager with validation"""
    global proxy_manager

    # Try to scrape free proxies
    scraper = FreeProxyScraper()
    free_proxies = scraper.scrape_proxies()

    if free_proxies:
        print(f"📋 Scraped {len(free_proxies)} free proxies")
        proxy_manager.load_proxies([None] + free_proxies)  # Include direct connection
    else:
        # Use default proxies
        proxy_manager.load_proxies()

    # Validate proxies
    proxy_manager.validate_all_proxies()

    return proxy_manager


if __name__ == "__main__":
    # Test proxy manager
    setup_proxies()
    stats = proxy_manager.get_proxy_stats()
    print("Proxy Stats:", stats)
