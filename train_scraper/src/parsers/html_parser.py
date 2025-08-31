#!/usr/bin/env python3
"""
HTML Parser for Indian Railways Train Status Response

This script parses the HTML response from Indian Railways website
and converts it into a structured JSON format for train information.
"""

import re
import json
from bs4 import BeautifulSoup
import argparse
from datetime import datetime


class TrainStatusParser:
    """Parser for Indian Railways train status HTML"""

    def __init__(self):
        self.train_info = {}

    def parse_html_file(self, html_file_path):
        """Parse HTML file and extract train information"""
        try:
            with open(html_file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            return self.parse_html_content(html_content)
        except Exception as e:
            return {'error': f'Failed to read HTML file: {str(e)}'}

    def parse_html_content(self, html_content):
        """Parse HTML content and extract structured train data"""
        soup = BeautifulSoup(html_content, 'html.parser')

        # Extract basic train information
        train_info = self._extract_train_info(soup)

        # Extract route information
        route_info = self._extract_route_info(soup)

        # Extract coach information
        coach_info = self._extract_coach_info(soup)

        # Combine all information
        result = {
            'train_info': train_info,
            'route': route_info,
            'coaches': coach_info,
            'metadata': {
                'parsed_at': datetime.now().isoformat(),
                'source': 'Indian Railways NTES'
            }
        }

        return result

    def _extract_train_info(self, soup):
        """Extract basic train information"""
        train_info = {}

        # Find train number and name - look for the specific one with train number
        # First try to find the one with the margin style (the correct one)
        train_header = soup.find('div', {'class': 'w3-panel w3-round w3-blue', 'style': re.compile(r'margin-left.*margin-right')})

        # If not found, look for any div with the class that contains a train number
        if not train_header:
            all_headers = soup.find_all('div', class_='w3-panel w3-round w3-blue')
            for header in all_headers:
                h3_tag = header.find('h3')
                if h3_tag:
                    train_text = h3_tag.get_text().strip()
                    # Check if the text starts with a train number (digits)
                    if re.match(r'^\d+', train_text):
                        train_header = header
                        break

        if train_header:
            h3_tag = train_header.find('h3')
            if h3_tag:
                train_text = h3_tag.get_text().strip()
                # Extract train number and name (e.g., "01139 NGP MAO SPECIAL")
                parts = train_text.split()
                if len(parts) >= 2:
                    train_info['train_number'] = parts[0]
                    train_info['train_name'] = ' '.join(parts[1:])

        # Extract date from input field or other elements
        date_input = soup.find('input', {'name': 'jDate'})
        if date_input and date_input.get('value'):
            train_info['journey_date'] = date_input['value']

        # Find source and destination if available
        # This might be in the header or other elements

        return train_info

    def _extract_route_info(self, soup):
        """Extract route and station information"""
        stations = []

        # Find all station containers
        # Stations are typically in divs with specific styling
        station_containers = soup.find_all('div', class_='w3-container', style=re.compile(r'float:left.*flex:1'))

        for i, container in enumerate(station_containers):
            station_data = self._extract_station_data(container)
            if station_data:
                station_data['sequence'] = i + 1
                stations.append(station_data)

        return stations

    def _extract_station_data(self, container):
        """Extract data for a single station"""
        station_data = {}

        try:
            # Extract station name
            station_name_elem = container.find('b')
            if station_name_elem:
                station_name_text = station_name_elem.get_text().strip()
                # Clean up the text (remove extra spaces, platform info)
                station_name = re.sub(r'\s+', ' ', station_name_text).strip()
                station_data['station_name'] = station_name

            # Extract station code and platform info
            platform_info = container.find('div', style=re.compile(r'float:left.*padding.*0px'))
            if platform_info:
                platform_text = platform_info.get_text().strip()
                # Extract station code (e.g., "NGP", "WR", etc.)
                station_code_match = re.search(r'\b([A-Z]{2,})\s+', platform_text)
                if station_code_match:
                    station_data['station_code'] = station_code_match.group(1)

                # Extract platform info
                platform_match = re.search(r'PF\s+(\d+|\d+\*)', platform_text)
                if platform_match:
                    station_data['platform'] = f"PF {platform_match.group(1)}"

            # Extract distance
            distance_elem = container.find('b', string=re.compile(r'\d+\s*KMs'))
            if distance_elem:
                distance_text = distance_elem.get_text().strip()
                distance = int(re.search(r'(\d+)', distance_text).group(1))
                station_data['distance'] = distance

            # Extract timing information
            timing_container = container.find_next_sibling('div', class_='w3-container', style=re.compile(r'float:right'))
            if timing_container:
                timing_data = self._extract_timing_data(timing_container)
                station_data.update(timing_data)

            # Add sequence number (we'll use the order they appear)
            # Note: sequence will be set by the calling method

        except Exception as e:
            print(f"Error extracting station data: {e}")
            return None

        return station_data if station_data else None

    def _extract_timing_data(self, timing_container):
        """Extract arrival, departure, and delay information"""
        timing_data = {}

        try:
            # Get all text from timing container
            full_text = timing_container.get_text()

            # Extract date
            date_match = re.search(r'(\d{2}-\w{3})', full_text)
            if date_match:
                timing_data['date'] = date_match.group(1)

            # Find all time entries with patterns like "16:12 30-Aug"
            time_matches = re.findall(r'(\d{2}:\d{2})\s+(\d{2}-\w{3})', full_text)

            if len(time_matches) >= 2:
                # First time is usually arrival
                timing_data['scheduled_arrival'] = f"{time_matches[0][0]} {time_matches[0][1]}"
                # Second time is usually departure
                timing_data['scheduled_departure'] = f"{time_matches[1][0]} {time_matches[1][1]}"
            elif len(time_matches) == 1:
                # Single time might be arrival or departure depending on context
                timing_data['scheduled_arrival'] = f"{time_matches[0][0]} {time_matches[0][1]}"

            # Look for delay information (usually in red span)
            delay_span = timing_container.find('span', class_='w3-round w3-red')
            if delay_span:
                delay_text = delay_span.get_text().strip()
                # Extract just the delay duration (e.g., "24 Min" -> "24")
                delay_match = re.search(r'(\d+)', delay_text)
                if delay_match:
                    timing_data['delay_minutes'] = int(delay_match.group(1))
                    timing_data['delay_text'] = delay_text

            # Check if this is a departure-only station (no arrival time)
            if '00:00:00' in full_text:
                timing_data['is_source_station'] = True

        except Exception as e:
            print(f"Error extracting timing data: {e}")

        return timing_data

    def _extract_coach_info(self, soup):
        """Extract coach position information"""
        coaches = []

        # Find coach position modals
        coach_modals = soup.find_all('div', class_='modal', id=re.compile(r'cpos'))

        for modal in coach_modals:
            coach_data = self._extract_coach_data(modal)
            if coach_data:
                coaches.append(coach_data)

        return coaches

    def _extract_coach_data(self, modal):
        """Extract data for a single coach position"""
        coach_data = {}

        try:
            # Extract station and train info from modal header
            header = modal.find('div', class_='w3-panel w3-round w3-orange')
            if header:
                header_text = header.get_text().strip()
                # Parse header like "Coach Position : 01139 | WARDHA JN | 30-Aug | PF : 2"
                parts = header_text.split('|')
                if len(parts) >= 4:
                    coach_data['train_number'] = parts[0].replace('Coach Position :', '').strip()
                    coach_data['station_name'] = parts[1].strip()
                    coach_data['date'] = parts[2].strip()
                    coach_data['platform'] = parts[3].replace('PF :', '').strip()

            # Extract coach details from the table
            coach_table = modal.find('table', class_='w3-table-all')
            if coach_table:
                coach_list = []
                coach_divs = coach_table.find_all('div', style=re.compile(r'width:45px'))

                for div in coach_divs:
                    coach_info = self._extract_single_coach_info(div)
                    if coach_info:
                        coach_list.append(coach_info)

                coach_data['coaches'] = coach_list

        except Exception as e:
            print(f"Error extracting coach data: {e}")

        return coach_data

    def _extract_single_coach_info(self, coach_div):
        """Extract information for a single coach"""
        coach_info = {}

        try:
            # Extract coach type (ENG, GEN, SL, etc.)
            coach_type_div = coach_div.find('div', string=re.compile(r'ENG|GEN|SL|AC|CC'))
            if coach_type_div:
                coach_info['coach_type'] = coach_type_div.get_text().strip()

            # Extract coach number (ENG, GEN, S1, S2, etc.)
            coach_number_div = coach_div.find('div', style=re.compile(r'border.*solid'))
            if coach_number_div:
                coach_number = coach_number_div.find('b')
                if coach_number:
                    coach_info['coach_number'] = coach_number.get_text().strip()

            # Extract position number
            position_div = coach_div.find_all('div')
            if len(position_div) >= 3:
                position_text = position_div[2].get_text().strip()
                if position_text.isdigit():
                    coach_info['position'] = int(position_text)

        except Exception as e:
            print(f"Error extracting single coach info: {e}")

        return coach_info

    def save_to_json(self, data, output_file):
        """Save parsed data to JSON file"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"✅ JSON data saved to {output_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving JSON: {e}")
            return False

    def print_summary(self, data):
        """Print a summary of the parsed data"""
        if 'error' in data:
            print(f"❌ Parsing Error: {data['error']}")
            return

        train_info = data.get('train_info', {})
        route = data.get('route', [])
        coaches = data.get('coaches', [])

        print("🚂 Train Status Summary")
        print("=" * 50)
        print(f"Train: {train_info.get('train_number', 'N/A')} - {train_info.get('train_name', 'N/A')}")
        print(f"Date: {train_info.get('journey_date', 'N/A')}")
        print(f"Stations: {len(route)}")
        print(f"Coach Positions: {len(coaches)}")

        if route:
            print("\n📍 Route Information:")
            for station in route[:5]:  # Show first 5 stations
                print(f"  • {station.get('station_name', 'N/A')} ({station.get('station_code', 'N/A')}) - {station.get('distance', 0)} KMs")

        if len(route) > 5:
            print(f"  ... and {len(route) - 5} more stations")


def main():
    """Main function for command line usage"""
    parser = argparse.ArgumentParser(description='Parse Indian Railways HTML to JSON')
    parser.add_argument('input_file', help='Input HTML file path')
    parser.add_argument('-o', '--output', help='Output JSON file path')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    parser.add_argument('-s', '--summary', action='store_true', help='Show summary only')

    args = parser.parse_args()

    parser = TrainStatusParser()

    if args.verbose:
        print(f"Parsing HTML file: {args.input_file}")

    # Parse the HTML
    data = parser.parse_html_file(args.input_file)

    # Print summary
    parser.print_summary(data)

    # Save to JSON if output file specified
    if args.output:
        success = parser.save_to_json(data, args.output)
        if success and not args.summary:
            print(f"\n📄 Full JSON structure saved to: {args.output}")
    elif not args.summary:
        # Print JSON to console
        print("\n📄 JSON Output:")
        print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
