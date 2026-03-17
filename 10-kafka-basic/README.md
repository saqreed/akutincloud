# Kafka Basic

docker-compose up -d

# Create topic
docker exec -it <kafka-container> kafka-topics --create --topic test-topic --bootstrap-server localhost:9092 --replication-factor 1 --partitions 1

# List topics
docker exec -it <kafka-container> kafka-topics --list --bootstrap-server localhost:9092

# Produce messages
docker exec -it <kafka-container> kafka-console-producer --topic test-topic --bootstrap-server localhost:9092

# Consume messages
docker exec -it <kafka-container> kafka-console-consumer --topic test-topic --from-beginning --bootstrap-server localhost:9092
