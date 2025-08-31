#!/usr/bin/env python3
"""
Advanced Anti-Ban Manager

Comprehensive anti-detection system with multiple layers of protection.
"""

import requests
import random
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import threading
from urllib.parse import urlparse
import hashlib
import uuid

from .user_agent_manager import get_user_agent_manager
from .proxy_manager import get_proxy_manager


class AntiBanManager:
    """Advanced anti-ban protection system"""

    def __init__(self):
        self.ua_manager = get_user_agent_manager()
        self.proxy_manager = get_proxy_manager()

        # Session management
        self.sessions = {}
        self.session_lock = threading.Lock()

        # Request tracking
        self.request_history = []
        self.max_history_size = 1000

        # Rate limiting
        self.request_times = []
        self.min_delay = 1.0  # Minimum delay between requests
        self.max_delay = 5.0  # Maximum delay between requests

        # Browser fingerprinting
        self.fingerprints = self._generate_browser_fingerprints()

        # Connection pooling
        self.session_pool_size = 10

        # Anti-detection settings
        self.enable_random_delays = True
        self.enable_header_rotation = True
        self.enable_session_rotation = True
        self.enable_fingerprint_rotation = True

    def _generate_browser_fingerprints(self) -> List[Dict]:
        """Generate realistic browser fingerprints"""
        return [
            {
                'screen_resolution': '1920x1080',
                'color_depth': '24',
                'timezone': 'Asia/Kolkata',
                'language': 'en-IN,en-US,en',
                'platform': 'MacIntel',
                'cookie_enabled': 'true',
                'do_not_track': 'unspecified'
            },
            {
                'screen_resolution': '1366x768',
                'color_depth': '24',
                'timezone': 'Asia/Kolkata',
                'language': 'en-US,en',
                'platform': 'Win32',
                'cookie_enabled': 'true',
                'do_not_track': '1'
            },
            {
                'screen_resolution': '1536x864',
                'color_depth': '24',
                'timezone': 'Asia/Kolkata',
                'language': 'en-GB,en',
                'platform': 'Linux x86_64',
                'cookie_enabled': 'true',
                'do_not_track': 'unspecified'
            }
        ]

    def get_session(self, session_id: str = None) -> requests.Session:
        """Get or create a session with anti-ban features"""
        if session_id is None:
            session_id = str(uuid.uuid4())

        with self.session_lock:
            if session_id not in self.sessions:
                session = requests.Session()

                # Configure session
                session.max_redirects = 5
                session.timeout = 30

                # Add default headers
                session.headers.update({
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Accept-Language': 'en-IN,en-US,en;q=0.9',
                    'Cache-Control': 'no-cache',
                    'Pragma': 'no-cache',
                    'Upgrade-Insecure-Requests': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'none',
                    'Sec-Fetch-User': '?1',
                    'DNT': '1'
                })

                self.sessions[session_id] = session

            return self.sessions[session_id]

    def rotate_session(self, session_id: str) -> str:
        """Rotate to a new session"""
        new_session_id = str(uuid.uuid4())

        with self.session_lock:
            if session_id in self.sessions:
                # Clean up old session
                del self.sessions[session_id]

        return new_session_id

    def apply_rate_limiting(self):
        """Apply intelligent rate limiting"""
        if not self.enable_random_delays:
            return

        current_time = time.time()

        # Clean old request times
        cutoff_time = current_time - 60  # Last minute
        self.request_times = [t for t in self.request_times if t > cutoff_time]

        # Calculate appropriate delay
        if len(self.request_times) > 0:
            avg_time_between_requests = 60 / len(self.request_times)

            if avg_time_between_requests < self.min_delay:
                # Too many requests, add delay
                delay = random.uniform(self.min_delay, self.max_delay)
                print(f"🔄 Rate limiting: waiting {delay:.2f}s")
                time.sleep(delay)

        self.request_times.append(current_time)

    def generate_request_headers(self, user_agent: str = None) -> Dict:
        """Generate comprehensive request headers"""
        if user_agent is None:
            user_agent = self.ua_manager.get_random_user_agent()

        # Base headers
        headers = {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-IN,en-US;q=0.9,en;q=0.8,hi;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Cache-Control': 'max-age=0',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-User': '?1',
            'DNT': '1'
        }

        # Add random browser fingerprint headers
        if self.enable_fingerprint_rotation and random.random() < 0.7:
            fingerprint = random.choice(self.fingerprints)
            headers.update({
                'Sec-Ch-Ua': self._generate_sec_ch_ua(user_agent),
                'Sec-Ch-Ua-Mobile': '?0',
                'Sec-Ch-Ua-Platform': f'"{fingerprint["platform"].split()[0]}"'
            })

        # Add referrer occasionally
        if random.random() < 0.3:
            headers['Referer'] = 'https://enquiry.indianrail.gov.in/mntes/'

        return headers

    def _generate_sec_ch_ua(self, user_agent: str) -> str:
        """Generate Sec-Ch-Ua header based on user agent"""
        if 'Chrome' in user_agent:
            version = user_agent.split('Chrome/')[1].split('.')[0]
            return f'"Google Chrome";v="{version}", "Chromium";v="{version}", "Not-A.Brand";v="99"'
        elif 'Firefox' in user_agent:
            version = user_agent.split('Firefox/')[1].split('.')[0]
            return f'"Firefox";v="{version}"'
        elif 'Safari' in user_agent and 'Chrome' not in user_agent:
            # Try to extract version from Safari user agent
            if 'Version/' in user_agent:
                version = user_agent.split('Version/')[1].split('.')[0]
            else:
                version = '15'  # Default Safari version
            return f'"Safari";v="{version}"'
        else:
            return '"Not-A.Brand";v="99"'

    def get_proxy_config(self) -> Optional[Dict]:
        """Get proxy configuration"""
        proxy = self.proxy_manager.get_random_proxy()
        return proxy

    def simulate_human_behavior(self):
        """Simulate human browsing behavior"""
        # Random mouse movements (conceptual)
        # Random scrolling patterns
        # Random reading time between actions

        if random.random() < 0.2:
            # Simulate reading time
            reading_time = random.uniform(0.5, 2.0)
            time.sleep(reading_time)

    def detect_and_handle_blocks(self, response: requests.Response) -> bool:
        """Detect if request was blocked and handle appropriately"""
        if response.status_code == 429:
            print("🚫 Rate limited! Increasing delays...")
            self.min_delay = min(self.min_delay * 1.5, 10.0)
            self.max_delay = min(self.max_delay * 1.5, 15.0)
            return True

        elif response.status_code == 403:
            print("🚫 Access forbidden! Rotating proxy and user agent...")
            # Force proxy rotation
            self.proxy_manager.mark_proxy_failed(
                list(self.get_proxy_config().values())[0] if self.get_proxy_config() else None
            )
            return True

        elif response.status_code == 503:
            print("🚫 Service unavailable! Waiting before retry...")
            time.sleep(random.uniform(5, 10))
            return True

        return False

    def create_request_fingerprint(self, url: str, headers: Dict) -> str:
        """Create a fingerprint for request deduplication"""
        fingerprint_data = {
            'url': url,
            'user_agent': headers.get('User-Agent', ''),
            'accept': headers.get('Accept', ''),
            'accept_language': headers.get('Accept-Language', '')
        }

        fingerprint_str = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.md5(fingerprint_str.encode()).hexdigest()

    def track_request(self, url: str, headers: Dict, response: requests.Response):
        """Track request for analysis and optimization"""
        request_info = {
            'timestamp': datetime.now().isoformat(),
            'url': url,
            'user_agent': headers.get('User-Agent', '')[:50],
            'status_code': response.status_code,
            'response_size': len(response.content),
            'response_time': response.elapsed.total_seconds(),
            'fingerprint': self.create_request_fingerprint(url, headers)
        }

        self.request_history.append(request_info)

        # Maintain history size
        if len(self.request_history) > self.max_history_size:
            self.request_history = self.request_history[-self.max_history_size:]

    def get_request_stats(self) -> Dict:
        """Get request statistics for analysis"""
        if not self.request_history:
            return {}

        total_requests = len(self.request_history)
        successful_requests = len([r for r in self.request_history if r['status_code'] == 200])
        avg_response_time = sum(r['response_time'] for r in self.request_history) / total_requests

        status_codes = {}
        for request in self.request_history:
            code = request['status_code']
            status_codes[code] = status_codes.get(code, 0) + 1

        return {
            'total_requests': total_requests,
            'successful_requests': successful_requests,
            'success_rate': (successful_requests / total_requests) * 100,
            'average_response_time': avg_response_time,
            'status_code_distribution': status_codes,
            'unique_fingerprints': len(set(r['fingerprint'] for r in self.request_history))
        }

    def optimize_settings(self):
        """Optimize anti-ban settings based on performance"""
        stats = self.get_request_stats()

        if not stats:
            return

        success_rate = stats.get('success_rate', 100)

        if success_rate < 80:
            # Low success rate - increase protections
            self.min_delay = min(self.min_delay * 1.2, 8.0)
            self.max_delay = min(self.max_delay * 1.2, 12.0)
            print("⚙️  Optimizing: Increased delays due to low success rate")

        elif success_rate > 95 and self.min_delay > 1.0:
            # High success rate - can reduce delays slightly
            self.min_delay = max(self.min_delay * 0.9, 0.5)
            self.max_delay = max(self.max_delay * 0.9, 1.0)
            print("⚙️  Optimizing: Reduced delays due to high success rate")


class RequestManager:
    """High-level request management with anti-ban features"""

    def __init__(self):
        self.anti_ban = AntiBanManager()
        self.session_id = None

    def make_request(self, url: str, method: str = 'GET', **kwargs) -> Optional[requests.Response]:
        """Make a request with full anti-ban protection"""

        # Apply rate limiting
        self.anti_ban.apply_rate_limiting()

        # Simulate human behavior occasionally
        self.anti_ban.simulate_human_behavior()

        # Get session
        if not self.session_id or random.random() < 0.1:  # 10% chance to rotate session
            self.session_id = self.anti_ban.rotate_session(self.session_id or 'default')

        session = self.anti_ban.get_session(self.session_id)

        # Generate headers
        headers = self.anti_ban.generate_request_headers()

        # Get proxy
        proxies = self.anti_ban.get_proxy_config()

        # Merge headers
        request_headers = {**session.headers, **headers}

        # Make request with retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = session.request(
                    method=method,
                    url=url,
                    headers=request_headers,
                    proxies=proxies,
                    timeout=30,
                    **kwargs
                )

                # Track request
                self.anti_ban.track_request(url, request_headers, response)

                # Check for blocks
                if self.anti_ban.detect_and_handle_blocks(response):
                    if attempt < max_retries - 1:
                        continue

                return response

            except requests.RequestException as e:
                print(f"⚠️  Request failed (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    return None

        return None

    def get_stats(self) -> Dict:
        """Get comprehensive statistics"""
        return {
            'anti_ban_stats': self.anti_ban.get_request_stats(),
            'proxy_stats': self.anti_ban.proxy_manager.get_proxy_stats(),
            'user_agent_stats': self.anti_ban.ua_manager.get_usage_stats(),
            'session_count': len(self.anti_ban.sessions)
        }


# Global instance
anti_ban_manager = AntiBanManager()
request_manager = RequestManager()

def get_anti_ban_manager() -> AntiBanManager:
    """Get global anti-ban manager"""
    return anti_ban_manager

def get_request_manager() -> RequestManager:
    """Get global request manager"""
    return request_manager
