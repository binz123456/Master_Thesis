import requests
import argparse

def get_datasource_size(coordinator_host, coordinator_port, datasource_name):
    # Construct the API URL
    url = f"http://{coordinator_host}:{coordinator_port}/druid/coordinator/v1/datasources/{datasource_name}"

    # Make the GET request
    response = requests.get(url)
    data = response.json()

    # Initialize total size
    total_size = 0

    # Sum up the sizes of all segments
    for segment in data:
        total_size += segment['size']

    # Convert to a human-readable format if needed (e.g., bytes to MB)
    total_size_mb = total_size / (1024 * 1024)

    return total_size_mb

def main():
    parser = argparse.ArgumentParser(description='Get the storage size of a Druid datasource.')
    parser.add_argument('--datasource_name', type=str, help='The name of the Druid datasource')
    parser.add_argument('--host', type=str, default='localhost', help='The Druid Coordinator host (default: localhost)')
    parser.add_argument('--port', type=str, default='8081', help='The Druid Coordinator port (default: 8081)')
    
    args = parser.parse_args()
    
    size_mb = get_datasource_size(args.host, args.port, args.datasource_name)
    
    print(f"Total storage size of datasource '{args.datasource_name}': {size_mb:.2f} MB")

if __name__ == "__main__":
    main()

