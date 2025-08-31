#!/usr/bin/env python3
"""
Data Processing Module

Handles data validation, cleaning, and transformation.
"""

import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from ..core.logger import get_logger


class DataProcessor:
    """Processes and validates train data"""

    def __init__(self):
        self.logger = get_logger(__name__)

    def validate_train_data(self, data) -> bool:
        """Validate train data structure"""
        # Handle invalid input types
        if data is None:
            self.logger.error("Data is None")
            return False

        if not isinstance(data, dict):
            self.logger.error(f"Data is not a dictionary: {type(data)}")
            return False

        required_keys = ['train_info', 'route']

        if not all(key in data for key in required_keys):
            self.logger.error("Missing required keys in train data")
            return False

        # Validate train info
        train_info = data.get('train_info', {})
        if not train_info.get('train_number'):
            self.logger.error("Missing train number")
            return False

        # Validate route
        route = data.get('route', [])
        if not route:
            self.logger.error("Empty route data")
            return False

        # Validate each station
        for station in route:
            if not self._validate_station(station):
                return False

        return True

    def _validate_station(self, station: Dict) -> bool:
        """Validate individual station data"""
        required_fields = ['station_name', 'sequence']

        for field in required_fields:
            if field not in station:
                self.logger.error(f"Missing field '{field}' in station data")
                return False

        return True

    def clean_train_data(self, data: Dict) -> Dict:
        """Clean and normalize train data"""
        # Clean train info
        if 'train_info' in data:
            data['train_info'] = self._clean_train_info(data['train_info'])

        # Clean route data
        if 'route' in data:
            data['route'] = [self._clean_station(station) for station in data['route']]

        # Clean coach data
        if 'coaches' in data:
            data['coaches'] = self._clean_coach_data(data['coaches'])

        return data

    def _clean_train_info(self, train_info: Dict) -> Dict:
        """Clean train information"""
        # Ensure train number is string and properly formatted
        if 'train_number' in train_info:
            train_info['train_number'] = str(train_info['train_number']).zfill(5)

        # Clean train name
        if 'train_name' in train_info:
            train_info['train_name'] = train_info['train_name'].strip()

        return train_info

    def _clean_station(self, station: Dict) -> Dict:
        """Clean individual station data"""
        # Clean station name
        if 'station_name' in station:
            station['station_name'] = station['station_name'].strip()

        # Clean station code
        if 'station_code' in station and station['station_code']:
            station['station_code'] = station['station_code'].strip().upper()

        # Ensure delay_minutes is integer
        if 'delay_minutes' in station:
            try:
                station['delay_minutes'] = int(station['delay_minutes'])
            except (ValueError, TypeError):
                station['delay_minutes'] = 0

        # Clean timing data
        timing_fields = ['scheduled_arrival', 'scheduled_departure']
        for field in timing_fields:
            if field in station and station[field]:
                station[field] = station[field].strip()

        return station

    def _clean_coach_data(self, coaches: List) -> List:
        """Clean coach data"""
        cleaned_coaches = []

        for coach_entry in coaches:
            if 'coaches' in coach_entry:
                coach_entry['coaches'] = [
                    self._clean_single_coach(coach)
                    for coach in coach_entry['coaches']
                ]
            cleaned_coaches.append(coach_entry)

        return cleaned_coaches

    def _clean_single_coach(self, coach: Dict) -> Dict:
        """Clean single coach data"""
        # Ensure position is integer
        if 'position' in coach:
            try:
                coach['position'] = int(coach['position'])
            except (ValueError, TypeError):
                coach['position'] = 0

        # Clean coach type
        if 'coach_type' in coach and coach['coach_type']:
            coach['coach_type'] = coach['coach_type'].strip().upper()

        # Clean coach number
        if 'coach_number' in coach and coach['coach_number']:
            coach['coach_number'] = coach['coach_number'].strip()

        return coach

    def merge_train_data(self, data_list: List[Dict]) -> Dict:
        """Merge multiple train data files"""
        if not data_list:
            return {}

        # Use first item as base
        merged = data_list[0].copy()

        # Merge additional data
        for data in data_list[1:]:
            # Merge routes if they exist
            if 'route' in data:
                if 'route' not in merged:
                    merged['route'] = []
                merged['route'].extend(data['route'])

            # Merge coaches if they exist
            if 'coaches' in data:
                if 'coaches' not in merged:
                    merged['coaches'] = []
                merged['coaches'].extend(data['coaches'])

        # Remove duplicates from routes
        if 'route' in merged:
            seen_sequences = set()
            unique_routes = []
            for route in merged['route']:
                seq = route.get('sequence')
                if seq not in seen_sequences:
                    seen_sequences.add(seq)
                    unique_routes.append(route)
            merged['route'] = sorted(unique_routes, key=lambda x: x.get('sequence', 999))

        return merged

    def export_to_csv(self, data: Dict, output_file: str):
        """Export train data to CSV format"""
        if 'route' not in data:
            self.logger.error("No route data to export")
            return

        # Convert route data to DataFrame
        df = pd.DataFrame(data['route'])

        # Add train info columns
        train_info = data.get('train_info', {})
        df['train_number'] = train_info.get('train_number', '')
        df['train_name'] = train_info.get('train_name', '')
        df['journey_date'] = train_info.get('journey_date', '')

        # Reorder columns
        columns = ['train_number', 'train_name', 'journey_date', 'sequence',
                  'station_name', 'station_code', 'platform', 'scheduled_arrival',
                  'scheduled_departure', 'delay_minutes', 'date']

        # Keep only existing columns
        available_columns = [col for col in columns if col in df.columns]
        df = df[available_columns]

        # Export to CSV
        df.to_csv(output_file, index=False)
        self.logger.info(f"Data exported to {output_file}")

    def generate_statistics(self, data: Dict) -> Dict:
        """Generate statistics for train data"""
        stats = {
            'generated_at': datetime.now().isoformat(),
            'total_stations': 0,
            'total_distance': 0,
            'average_delay': 0,
            'max_delay': 0,
            'stations_with_delay': 0
        }

        if 'route' in data:
            route = data['route']
            stats['total_stations'] = len(route)

            delays = []
            for station in route:
                if 'delay_minutes' in station and station['delay_minutes'] > 0:
                    delays.append(station['delay_minutes'])
                    stats['stations_with_delay'] += 1

                if 'distance' in station:
                    stats['total_distance'] = max(stats['total_distance'], station['distance'])

            if delays:
                stats['average_delay'] = sum(delays) / len(delays)
                stats['max_delay'] = max(delays)

        return stats

    def save_processed_data(self, data: Dict, output_file: str, format: str = 'json'):
        """Save processed data in specified format"""
        if format.lower() == 'json':
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        elif format.lower() == 'csv':
            self.export_to_csv(data, output_file)
        else:
            raise ValueError(f"Unsupported format: {format}")

        self.logger.info(f"Processed data saved to {output_file}")


def process_batch_data(input_dir: str, output_dir: str):
    """Process all train data files in a directory"""
    processor = DataProcessor()

    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Process each JSON file
    for json_file in input_path.glob('*.json'):
        if json_file.name.startswith('train_'):
            try:
                # Load data
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Validate and clean
                if processor.validate_train_data(data):
                    cleaned_data = processor.clean_train_data(data)

                    # Generate statistics
                    stats = processor.generate_statistics(cleaned_data)
                    cleaned_data['statistics'] = stats

                    # Save cleaned data
                    output_file = output_path / json_file.name
                    processor.save_processed_data(cleaned_data, str(output_file))

                    processor.logger.info(f"Processed {json_file.name}")

            except Exception as e:
                processor.logger.error(f"Error processing {json_file.name}: {e}")

    processor.logger.info("Batch processing completed")


if __name__ == "__main__":
    # Example usage
    processor = DataProcessor()

    # Test with sample data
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

    if processor.validate_train_data(sample_data):
        cleaned = processor.clean_train_data(sample_data)
        print("Data validation and cleaning successful")
        print(json.dumps(cleaned, indent=2))
    else:
        print("Data validation failed")
