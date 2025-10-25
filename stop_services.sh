  #!/bin/bash

echo "Stopping Apache Druid..."
ps aux | grep 'druid' | awk '{print $2}' | xargs -r kill -9

echo "Stopping Kafka..."
ps aux | grep 'kafka.Kafka' | awk '{print $2}' | xargs -r kill -9

echo "Stopping Zookeeper..."
ps aux | grep 'zookeeper' | awk '{print $2}' | xargs -r kill -9

echo "Stopping all Docker containers..."
docker stop $(docker ps -q)

echo "All services have been stopped."

