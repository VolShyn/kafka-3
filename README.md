main pipeline: `History.json` → `convert_history.py` → `generator.py` → kafka → `streams_app.py` (faust) → top 5 root domains

Root domain = the TLD part(`news.ukr.net` → `net`), as required by the task (com, ua, org, edu, ...)

## Run

```bash
pip install confluent-kafka faust-streaming

docker compose up -d            # 3-broker kafka (same as task 1/2)

python3 convert_history.py --input History.json --out history.csv

# terminal 1: streaming app (create the topic implicitly or beforehand)
docker exec kafka-1 /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka-1:9092 \
  --create --topic browser-history --partitions 1 --replication-factor 3
python3 streams_app.py worker -l info

# terminal 2: feed the history
python3 generator.py
```

Every 10 s the worker prints the current top 5