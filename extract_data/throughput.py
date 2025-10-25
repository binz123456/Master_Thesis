import requests
import time
import threading
import argparse

# Druid broker URL
druid_broker_url = 'http://localhost:8082/druid/v2/sql'

# Query definitions
query1 = {
    "query": "SELECT COUNT(DISTINCT(\"user_name\")) AS unique_users FROM \"wikipedia-events\""
}
query2 = {
    "query": """
WITH user_edit_counts AS (
  SELECT
    \"user_name\",
    COUNT(\"id\") AS user_total_edits
  FROM \"wikipedia-events\"
  GROUP BY \"user_name\"
),

unique_counts AS (
  SELECT
    COUNT(DISTINCT(\"title\")) AS unique_titles,
    COUNT(DISTINCT(\"user_name\")) AS unique_users
  FROM \"wikipedia-events\"
),

aggregated_data AS (
  SELECT
    AVG(user_total_edits) AS avg_edits_per_user
  FROM user_edit_counts
)

SELECT
  (unique_counts.unique_titles * 1.0 / unique_counts.unique_users) AS avg_unique_pages_per_user,
  aggregated_data.avg_edits_per_user
FROM unique_counts, aggregated_data
"""
}

# Function to send a query to Druid
def send_query(query):
    response = requests.post(druid_broker_url, json=query)
    if response.status_code != 200:
        print(f"Error sending query: {response.status_code} {response.reason}")
        print("Response content:", response.content.decode())
    return response.status_code == 200

# Function to measure throughput
def measure_throughput(duration, query, num_threads):
    start_time = time.time()
    end_time = start_time + duration
    successful_queries = 0
    lock = threading.Lock()

    # Function to send queries continuously
    def query_worker():
        nonlocal successful_queries
        while time.time() < end_time:
            if send_query(query):
                with lock:
                    successful_queries += 1

    # Create and start threads
    threads = []
    for _ in range(num_threads):
        thread = threading.Thread(target=query_worker)
        threads.append(thread)
        thread.start()

    # Wait for all threads to finish
    for thread in threads:
        thread.join()

    # Calculate throughput
    throughput = successful_queries / duration
    return throughput

if __name__ == "__main__":
    # Argument parser for command-line arguments
    parser = argparse.ArgumentParser(description="Measure query throughput for Apache Druid")
    parser.add_argument("--duration", type=int, required=True, help="Duration of the test in seconds")
    parser.add_argument("--num_users", type=int, required=True, help="Number of concurrent users")

    args = parser.parse_args()

    duration = args.duration
    num_users = args.num_users

    # Measure throughput for query 1
    throughput_query1 = measure_throughput(duration, query1, num_users)
    print(f"Throughput for Query 1 with {num_users} concurrent users over {duration} seconds: {throughput_query1} queries per second")

    # Measure throughput for query 2
    throughput_query2 = measure_throughput(duration, query2, num_users)
    print(f"Throughput for Query 2 with {num_users} concurrent users over {duration} seconds: {throughput_query2} queries per second")
