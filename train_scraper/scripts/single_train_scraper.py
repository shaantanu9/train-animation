#!/usr/bin/env python3
"""
Indian Railways Train Running Status Scraper

This script fetches real-time train running status from the Indian Railways website
by replicating the curl request with proper headers, cookies, and form data.
"""

import requests
import json
import sys
from datetime import datetime
from urllib.parse import urlencode
import argparse


class TrainStatusScraper:
    """Scraper for Indian Railways train running status"""

    def __init__(self):
        self.base_url = "https://enquiry.indianrail.gov.in/mntes/tr"
        self.session = requests.Session()

        # Set default headers based on the curl command
        self.default_headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9',
            'Cache-Control': 'max-age=0',
            'Connection': 'keep-alive',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://enquiry.indianrail.gov.in',
            'Referer': 'https://enquiry.indianrail.gov.in/mntes/',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"'
        }

        # Set cookies from the curl command
        self.cookies = {
            'JSESSIONID': 'Ma3hP-JGSKWoK1YMxnkmXffGaLSv8itWh45nwa5M.ntes_host2:host2_server1',
            'TS0161a678': '01ee28b444f05b00d902e507ce514cdf9610bee666af0f06f1a9c871508e414a17505aa00b7a5e95303ae00f4d666ec1ec199eb582',
            'SERVERID': 'cch7fw87sfs2',
            'TS012f81d3': '01ee28b444609ea0ed0ef0b6d6165e77f884a7ba2882a280cdf6b19263c38e120bdda77b72478b9bc90b7fa3917ace9f52324a447e'
        }

    def format_train_number(self, train_no):
        """Format train number with proper spacing as expected by the server"""
        train_str = str(train_no)
        # Pad with spaces to match the format: 01139-+NGP+MAO+SPECIAL++++++++++++++++++++++++++++++++
        formatted = f"{train_str:0>5}"  # Zero-pad to 5 digits
        return formatted + "+" * 50  # Add padding spaces

    def get_train_status(self, train_no, date=None, language='en'):
        """
        Get train running status

        Args:
            train_no (str): Train number (e.g., '01139')
            date (str): Date in DD-MMM-YYYY format (e.g., '31-Aug-2025')
            language (str): Language code ('en' for English)

        Returns:
            dict: Response containing train status information
        """
        if date is None:
            # Default to today's date if not provided
            today = datetime.now()
            date = today.strftime('%d-%b-%Y')

        # Prepare form data
        form_data = {
            'lan': language,
            'jDate': date,
            'trainNo': self.format_train_number(train_no)
        }

        # Prepare URL with parameters
        params = {
            'opt': 'TrainRunning',
            'subOpt': 'FindRunningInstance'
        }

        try:
            # Make the request
            response = self.session.post(
                self.base_url,
                params=params,
                data=form_data,
                headers=self.default_headers,
                cookies=self.cookies,
                timeout=30
            )

            # Check if request was successful
            response.raise_for_status()

            return {
                'success': True,
                'status_code': response.status_code,
                'content': response.text,
                'url': response.url,
                'headers': dict(response.headers),
                'train_no': train_no,
                'date': date,
                'request_data': form_data
            }

        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': str(e),
                'train_no': train_no,
                'date': date
            }

    def get_multiple_trains_status(self, train_list, date=None):
        """
        Get status for multiple trains

        Args:
            train_list (list): List of train numbers
            date (str): Date for all trains

        Returns:
            list: List of responses for each train
        """
        results = []
        for train_no in train_list:
            print(f"Fetching status for train {train_no}...")
            result = self.get_train_status(train_no, date)
            results.append(result)

            # Add small delay between requests to be respectful
            import time
            time.sleep(1)

        return results

    def save_response_to_file(self, response, filename=None):
        """Save response content to file"""
        if not response.get('success'):
            print("Cannot save failed response")
            return

        if filename is None:
            train_no = response.get('train_no', 'unknown')
            date = response.get('date', 'unknown')
            filename = f"train_{train_no}_{date.replace('-', '_')}.html"

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response['content'])
            print(f"Response saved to {filename}")
        except Exception as e:
            print(f"Error saving file: {e}")

    def extract_train_info_from_html(self, html_content):
        """Extract train information from HTML response (basic parsing)"""
        # This is a basic implementation - you might want to use BeautifulSoup for better parsing
        import re

        train_info = {}

        # Look for train name patterns
        train_name_match = re.search(r'<title>(.*?)</title>', html_content, re.IGNORECASE)
        if train_name_match:
            train_info['page_title'] = train_name_match.group(1)

        # Look for station information
        station_matches = re.findall(r'<td[^>]*>([^<]*)</td>', html_content, re.IGNORECASE)
        if station_matches:
            train_info['stations_found'] = len(station_matches)

        return train_info


def main():
    """Main function for command line usage"""
    parser = argparse.ArgumentParser(description='Fetch Indian Railways train running status')
    parser.add_argument('train_no', help='Train number (e.g., 01139)')
    parser.add_argument('-d', '--date', help='Date in DD-MMM-YYYY format (e.g., 31-Aug-2025)')
    parser.add_argument('-o', '--output', help='Output file for HTML response')
    parser.add_argument('-j', '--json', action='store_true', help='Output JSON format')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    scraper = TrainStatusScraper()

    if args.verbose:
        print(f"Fetching status for train {args.train_no} on {args.date or 'today'}")

    response = scraper.get_train_status(args.train_no, args.date)

    if response['success']:
        if args.json:
            print(json.dumps(response, indent=2))
        else:
            print(f"✅ Successfully fetched data for train {args.train_no}")
            print(f"Status Code: {response['status_code']}")
            print(f"Content Length: {len(response['content'])} characters")
            print(f"URL: {response['url']}")

            # Try to extract basic info
            train_info = scraper.extract_train_info_from_html(response['content'])
            if train_info:
                print("Extracted Info:")
                for key, value in train_info.items():
                    print(f"  {key}: {value}")

        if args.output:
            scraper.save_response_to_file(response, args.output)
    else:
        print(f"❌ Failed to fetch data: {response['error']}")
        sys.exit(1)


def example_usage():
    """Example of how to use the scraper programmatically"""
    scraper = TrainStatusScraper()

    # Single train
    print("Example 1: Single train status")
    response = scraper.get_train_status('01139', '31-Aug-2025')
    if response['success']:
        print(f"Got {len(response['content'])} characters of data")
        scraper.save_response_to_file(response, 'train_01139_status.html')

    # Multiple trains
    print("\nExample 2: Multiple trains")
    train_numbers = ['01139', '01039', '01140']  # Add more train numbers as needed
    responses = scraper.get_multiple_trains_status(train_numbers, '31-Aug-2025')

    for resp in responses:
        if resp['success']:
            print(f"✅ Train {resp['train_no']}: {len(resp['content'])} chars")
        else:
            print(f"❌ Train {resp['train_no']}: {resp['error']}")

    # Save all responses
    for i, resp in enumerate(responses):
        if resp['success']:
            filename = f"train_{resp['train_no']}_{resp['date'].replace('-', '_')}.html"
            scraper.save_response_to_file(resp, filename)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No arguments provided, show example usage
        print("No arguments provided. Running example usage...")
        example_usage()
    else:
        # Command line usage
        main()
