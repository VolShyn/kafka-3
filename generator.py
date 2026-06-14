import argparse
import csv
import json
import logging

from confluent_kafka import Producer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("generator")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", default="localhost:19092")
    ap.add_argument("--topic", default="browser-history")
    ap.add_argument("--input", default="history.csv")
    args = ap.parse_args()

    producer = Producer({"bootstrap.servers": args.bootstrap, "linger.ms": 5})

    sent = 0
    with open(args.input, newline="") as f:
        for row in csv.DictReader(f):
            producer.produce(args.topic, value=json.dumps(row).encode())
            producer.poll(0)
            sent += 1
    producer.flush()
    log.info("sent %d history records to %s", sent, args.topic)


if __name__ == "__main__":
    main()
