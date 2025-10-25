#!/bin/bash

waitForPort() {
    local port=$1
    local retries=60
    local count=0
    echo "Waiting for port $port to be open..."
    while ! nc -z localhost $port; do
        sleep 1
        count=$((count + 1))
        if [ $count -ge $retries ]; then
            echo "Timeout waiting for port $port to be open."
            exit 1
        fi
    done
}
echo "Starting dashboard Docker container..."
docker run -p 3000:3000 metrics-dashboard:latest &
waitForPort 3000

# Start Kafka Zookeeper
echo "$(date): Starting Kafka Zookeeper..."
cd kafka_2.13-3.7.0/
bin/zookeeper-server-start.sh config/zookeeper.properties > zookeeper.log 2>&1 &
sleep 5 # Give Zookeeper some time to start
waitForPort 2182 # Updated to Zookeeper's actual port

# # Start Kafka Server
# echo "$(date): Starting Kafka Server..."
# bin/kafka-server-start.sh config/server.properties > kafka.log 2>&1 &
# sleep 5 # Give Kafka some time to start
# waitForPort 9092 # Default Kafka port


# Start Kafka Brokers
for i in {0..2}; do
    echo "$(date): Starting Kafka Broker $i..."
    bin/kafka-server-start.sh config/server_$i.properties > kafka-$i.log 2>&1 &
    sleep 6 # Give Kafka some time to start
    waitForPort $((9092 + i)) # Wait for the corresponding broker port
done

cd - # Return to the original directory

echo "$(date): Starting Apache Druid..."
apache-druid-29.0.0/bin/start-micro-quickstart > druid.log 2>&1 &
waitForPort 8888 # Replace with the actual port Druid listens on

echo "$(date): All services have been started."
