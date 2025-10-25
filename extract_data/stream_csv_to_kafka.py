import csv
import json
import time
import argparse
from kafka import KafkaProducer
from datetime import datetime

# Kafka configuration
kafka_broker = 'localhost:9092'
kafka_topic = 'wikipedia-events'

# Initialize Kafka Producer
producer = KafkaProducer(
    bootstrap_servers=kafka_broker,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

def stream_csv_to_kafka(csv_file_path, num_rows):
    start_time = datetime.utcnow().isoformat()  # Capture the start time
    print(f"Kafka Processing Start Time: {start_time}")
    
    with open(csv_file_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for i, row in enumerate(reader):
            if i >= num_rows:
                break
            # Transform CSV row to the expected format
            event = {
                "id": row['id'],
                "domain": row['domain'],
                "namespace": row['namespace'],
                "title": row['title'],
                "timestamp": row['timestamp'],
                "user_name": row['user_name'],
                "user_type": row['user_type'],
                "old_length": row['old_length'],
                "new_length": row['new_length']
            }
            producer.send(kafka_topic, event)
            producer.flush()
            print(f"Sent event to Kafka: {event}")
            time.sleep(0.01)  # Slight delay to simulate streaming
    
    return start_time

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stream data from a CSV file to Kafka.")
    parser.add_argument("--csv_file", type=str, help="Path to the CSV file.")
    parser.add_argument("--num_rows", type=int, help="Number of rows to stream.")
    
    args = parser.parse_args()
    
    start_time = stream_csv_to_kafka(args.csv_file, args.num_rows)
    print(f"Data streaming completed. Kafka Processing Start Time: {start_time}")
