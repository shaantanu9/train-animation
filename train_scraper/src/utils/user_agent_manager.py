#!/usr/bin/env python3
"""
User Agent Manager for Intelligent Scraping

Manages user agent rotation to avoid detection.
"""

import random
from typing import List, Dict
import json
import os


class UserAgentManager:
    """Manages user agent rotation"""

    def __init__(self):
        self.user_agents = []
        self.current_index = 0
        self.usage_stats = {}

    def load_user_agents(self):
        """Load comprehensive list of user agents"""
        self.user_agents = [
            # Chrome Desktop
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',

            # Firefox Desktop
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0',

            # Safari Desktop
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',

            # Edge Desktop
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',

            # Chrome Mobile
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.0.0 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
            'Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',

            # Safari Mobile
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (iPad; CPU OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1',

            # Firefox Mobile
            'Mozilla/5.0 (Android 13; Mobile; rv:121.0) Gecko/121.0 Firefox/121.0',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) FxiOS/121.0 Mobile/15E148 Safari/605.1.15',

            # Other browsers
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; Trident/7.0; rv:11.0) like Gecko',
        ]

        print(f"Loaded {len(self.user_agents)} user agents")

    def get_random_user_agent(self) -> str:
        """Get random user agent"""
        ua = random.choice(self.user_agents)
        self._track_usage(ua)
        return ua

    def get_rotating_user_agent(self) -> str:
        """Get user agent in rotating sequence"""
        if self.current_index >= len(self.user_agents):
            self.current_index = 0

        ua = self.user_agents[self.current_index]
        self.current_index += 1
        self._track_usage(ua)
        return ua

    def _track_usage(self, user_agent: str):
        """Track user agent usage"""
        if user_agent not in self.usage_stats:
            self.usage_stats[user_agent] = 0
        self.usage_stats[user_agent] += 1

    def get_usage_stats(self) -> Dict:
        """Get user agent usage statistics"""
        return {
            'total_user_agents': len(self.user_agents),
            'usage_stats': self.usage_stats,
            'most_used': max(self.usage_stats.items(), key=lambda x: x[1]) if self.usage_stats else None
        }

    def save_stats(self, filename: str = 'user_agent_stats.json'):
        """Save usage statistics"""
        stats = self.get_usage_stats()
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"User agent stats saved to {filename}")


class BrowserFingerprintManager:
    """Manage browser fingerprints to appear more human"""

    def __init__(self):
        self.fingerprints = []

    def generate_fingerprint(self) -> Dict:
        """Generate a realistic browser fingerprint"""
        return {
            'user_agent': random.choice([
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0'
            ]),
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'accept_language': random.choice([
                'en-US,en;q=0.9',
                'en-GB,en;q=0.9',
                'en;q=0.9'
            ]),
            'accept_encoding': 'gzip, deflate, br',
            'sec_ch_ua': random.choice([
                '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
                '"Google Chrome";v="120", "Chromium";v="120", "Not-A.Brand";v="99"'
            ]),
            'sec_ch_ua_mobile': random.choice(['?0', '?1']),
            'sec_ch_ua_platform': random.choice([
                '"Windows"', '"macOS"', '"Linux"', '"Android"'
            ])
        }


# Global instances
ua_manager = UserAgentManager()
ua_manager.load_user_agents()

fingerprint_manager = BrowserFingerprintManager()


def get_user_agent_manager() -> UserAgentManager:
    """Get global user agent manager"""
    return ua_manager


def get_fingerprint_manager() -> BrowserFingerprintManager:
    """Get global fingerprint manager"""
    return fingerprint_manager


def get_random_user_agent() -> str:
    """Convenience function for random user agent"""
    return ua_manager.get_random_user_agent()


def get_rotating_user_agent() -> str:
    """Convenience function for rotating user agent"""
    return ua_manager.get_rotating_user_agent()


if __name__ == "__main__":
    # Test user agent manager
    manager = get_user_agent_manager()

    print("Random User Agents:")
    for i in range(5):
        print(f"{i+1}. {get_random_user_agent()}")

    print("\nRotating User Agents:")
    for i in range(5):
        print(f"{i+1}. {get_rotating_user_agent()}")

    print(f"\nStats: {manager.get_usage_stats()}")
