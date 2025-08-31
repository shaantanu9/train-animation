import csv
import json
from collections import defaultdict
from datetime import datetime, timedelta

def calculate_journey_duration(stations):
    """Calculate total journey duration from departure of first station to arrival of last station"""
    if len(stations) < 2:
        return "00:00:00"

    try:
        # Get departure time from first station
        first_departure = stations[0]['departure_time']
        # Get arrival time from last station
        last_arrival = stations[-1]['arrival_time']

        if first_departure == "00:00:00" or last_arrival == "00:00:00":
            return "00:00:00"

        # Parse times (assuming format HH:MM:SS)
        start_time = datetime.strptime(first_departure, "%H:%M:%S")
        end_time = datetime.strptime(last_arrival, "%H:%M:%S")

        # If end time is earlier than start time, assume it's the next day
        if end_time < start_time:
            end_time += timedelta(days=1)

        duration = end_time - start_time
        hours, remainder = divmod(duration.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    except (ValueError, KeyError):
        return "00:00:00"

def process_train_data(csv_file_path):
    """Process train CSV data and convert to structured JSON"""

    # Dictionary to hold train data grouped by train number
    trains_data = defaultdict(list)

    # Read CSV file
    with open(csv_file_path, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)

        for row in csv_reader:
            train_no = row['Train No']

            # Skip invalid train numbers
            if not train_no or not train_no.isdigit():
                continue

            # Create station entry
            station_entry = {
                'sequence': int(row['SEQ']) if row['SEQ'].isdigit() else 0,
                'station_code': row['Station Code'],
                'station_name': row['Station Name'],
                'arrival_time': row['Arrival time'],
                'departure_time': row['Departure Time'],
                'distance': int(row['Distance']) if row['Distance'] and row['Distance'] != 'NA' else 0,
                'train_name': row['Train Name'],
                'source_station_code': row['Source Station'],
                'source_station_name': row['Source Station Name'],
                'destination_station_code': row['Destination Station'],
                'destination_station_name': row['Destination Station Name']
            }

            trains_data[train_no].append(station_entry)

    # Sort stations by sequence for each train
    for train_no in trains_data:
        trains_data[train_no].sort(key=lambda x: x['sequence'])

    # Create final JSON structure
    result = {
        'trains': [],
        'metadata': {
            'total_trains': len(trains_data),
            'source': 'Train_details_22122017.csv'
        }
    }

    # Process each train
    for train_no, stations in trains_data.items():
        if stations:  # Only process if there are stations
            # Get train details from first station (all stations have same train info)
            first_station = stations[0]

            train_info = {
                'train_number': train_no,
                'train_name': stations[0]['train_name'],
                'source_station': {
                    'code': stations[0]['source_station_code'],
                    'name': stations[0]['source_station_name']
                },
                'destination_station': {
                    'code': stations[0]['destination_station_code'],
                    'name': stations[0]['destination_station_name']
                },
                'total_stations': len(stations),
                'total_distance': stations[-1]['distance'] if stations else 0,
                'route': [{
                    'sequence': station['sequence'],
                    'station_code': station['station_code'],
                    'station_name': station['station_name'],
                    'arrival_time': station['arrival_time'],
                    'departure_time': station['departure_time'],
                    'distance': station['distance']
                } for station in stations],
                'journey_duration': calculate_journey_duration(stations)
            }

            result['trains'].append(train_info)

    # Sort trains by train number
    result['trains'].sort(key=lambda x: int(x['train_number']))

    return result

def main():
    csv_file = '/Users/shantanubombatkar/Documents/train_animation/Train_details_22122017.csv'
    result = process_train_data(csv_file)

    # Write to JSON file
    output_file = '/Users/shantanubombatkar/Documents/train_animation/train_data.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"Processed {result['metadata']['total_trains']} trains")
    print(f"JSON file saved to: {output_file}")

    # Print sample of first train
    if result['trains']:
        print("\nSample train structure:")
        print(json.dumps(result['trains'][0], indent=2, ensure_ascii=False)[:1000] + "...")

if __name__ == "__main__":
    main()
