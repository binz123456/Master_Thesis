import json
import argparse
import csv
import requests
from sseclient import SSEClient
from datetime import datetime
import time

def construct_event(event_data, user_types, namespace_dict):
    try:
        event_data['namespace'] = namespace_dict[event_data['namespace']]
    except KeyError:
        event_data['namespace'] = 'unknown'

    user_type = user_types[event_data['bot']]

    try:
        return {
            "id": event_data['id'],
            "domain": event_data['meta']['domain'],
            "namespace": event_data['namespace'],
            "title": event_data['title'],
            "timestamp": event_data['meta']['dt'],
            "user_name": event_data['user'],
            "user_type": user_type,
            "old_length": event_data['length']['old'],
            "new_length": event_data['length']['new']
        }
    except KeyError:
        return {}

def init_namespaces():
    return {
        -2: 'Media', -1: 'Special', 0: 'main namespace', 1: 'Talk', 2: 'User', 3: 'User Talk',
        4: 'Wikipedia', 5: 'Wikipedia Talk', 6: 'File', 7: 'File Talk', 8: 'MediaWiki', 9: 'MediaWiki Talk',
        10: 'Template', 11: 'Template Talk', 12: 'Help', 13: 'Help Talk', 14: 'Category', 15: 'Category Talk',
        100: 'Portal', 101: 'Portal Talk', 108: 'Book', 109: 'Book Talk', 118: 'Draft', 119: 'Draft Talk',
        446: 'Education Program', 447: 'Education Program Talk', 710: 'TimedText', 711: 'TimedText Talk',
        828: 'Module', 829: 'Module Talk', 2300: 'Gadget', 2301: 'Gadget Talk',
        2302: 'Gadget definition', 2303: 'Gadget definition Talk'
    }

def parse_command_line_arguments():
    parser = argparse.ArgumentParser(description='EventStreams CSV writer')
    parser.add_argument('--output_file', default='events.csv', help='Output CSV file name', type=str)
    parser.add_argument('--events_to_produce', help='Stop after n events have been produced', type=int, default=50)
    parser.add_argument('--showDistinctCount', help='Show distinct user count', action='store_true')
    return parser.parse_args()

def load_existing_users(csv_file):
    existing_users = set()
    try:
        with open(csv_file, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                existing_users.add(row['user_name'])
    except FileNotFoundError:
        pass
    return existing_users

def connect_to_eventstream(url, retries=5, delay=5):
    for attempt in range(retries):
        try:
            print(f"Connecting to EventStream, attempt {attempt + 1}/{retries}...")
            response = requests.get(url, stream=True, timeout=10)
            response.raise_for_status()
            print("Connected to EventStream")
            return response
        except requests.exceptions.RequestException as e:
            print(f"Error connecting to EventStream: {e}")
            if attempt < retries - 1:
                print(f"Retrying in {delay} seconds...")
                time.sleep(delay)
            else:
                print("Max retries reached. Exiting...")
                exit(1)

def get_csv_row_count_and_last_rows(csv_file, num_rows=3):
    with open(csv_file, mode='r', newline='', encoding='utf-8') as file:
        reader = list(csv.DictReader(file))
        row_count = len(reader)
        last_rows = reader[-num_rows:] if row_count >= num_rows else reader
        return row_count, last_rows

if __name__ == "__main__":
    print("Parsing command line arguments...")
    args = parse_command_line_arguments()
    
    if args.showDistinctCount:
        print("Loading existing users from CSV file...")
        existing_users = load_existing_users(args.output_file)
        total_unique_users = len(existing_users)
        row_count, last_rows = get_csv_row_count_and_last_rows(args.output_file)
        print(f"{datetime.now()}: Number of unique users: {total_unique_users}")
        print(f"Number of rows in CSV file: {row_count}")
        print(f"Last {len(last_rows)} rows in CSV file: {last_rows}")
    else:
        print("Initializing namespaces...")
        namespace_dict = init_namespaces()
        user_types = {True: 'bot', False: 'human'}
        url = 'https://stream.wikimedia.org/v2/stream/recentchange'
        
        current_users = set()

        log_interval = 60  # log every 60 seconds
        last_log_time = time.time()

        print("Opening CSV file for writing...")
        with open(args.output_file, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=[
                "id", "domain", "namespace", "title", "timestamp", "user_name", "user_type", "old_length", "new_length"
            ])
            
            # Write header only if file is empty
            if file.tell() == 0:
                print("Writing CSV header...")
                writer.writeheader()
            else:
                print("CSV header already exists...")

            response = connect_to_eventstream(url)

            print("Starting event consumption...")
            client = SSEClient(response)
            messages_count = 0
            batch_size = 100  # Batch size for writing to CSV
            event_batch = []

            for event in client.events():
                if event.event == 'message':
                    try:
                        event_data = json.loads(event.data)
                    except ValueError:
                        continue

                    if event_data.get('type') == 'edit':
                        event_to_send = construct_event(event_data, user_types, namespace_dict)
                        if event_to_send:
                            event_batch.append(event_to_send)
                            current_users.add(event_to_send['user_name'])
                            messages_count += 1
                            print(f"Prepared row {messages_count}: {event_to_send}")

                            if len(event_batch) >= batch_size:
                                writer.writerows(event_batch)
                                event_batch = []
                                print(f"Written {batch_size} rows to CSV")

                current_time = time.time()
                if current_time - last_log_time >= log_interval:
                    total_unique_users = len(current_users)
                    print(f"{datetime.now()}: Number of unique users: {total_unique_users}")
                    last_log_time = current_time

                if messages_count >= args.events_to_produce:
                    if event_batch:
                        writer.writerows(event_batch)
                        print(f"Written remaining {len(event_batch)} rows to CSV")
                    print(f'CSV writer will stop as {args.events_to_produce} events were processed')
                    break

        print("Script execution completed.")
