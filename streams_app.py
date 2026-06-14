import json
import logging
import os
from urllib.parse import urlparse

import faust

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("streams_app")

BROKER = os.getenv("BROKER", "kafka://localhost:19092")

app = faust.App(
    "history-streams",
    broker=BROKER,
    store="memory://",
    topic_partitions=1,
    consumer_auto_offset_reset="earliest",
)
history_topic = app.topic("browser-history", value_serializer="raw")
domain_counts = app.Table("domain-counts", default=int, partitions=1)


def extract_root_domain(url: str) -> str:
    """returns the root domain (tld): https://news.ukr.net/x -> net"""
    try:
        host = urlparse(url).hostname
    except ValueError:
        return ""
    if not host or host == "localhost":
        return ""
    last = host.rsplit(".", 1)[-1].lower()
    # skip raw ip addresses
    if last.isdigit():
        return ""
    return last


@app.agent(history_topic)
async def count_domains(records):
    async for raw in records:
        rec = json.loads(raw)
        root = extract_root_domain(rec.get("url", ""))
        if root:
            domain_counts[root] += int(rec.get("visit_count") or 1)


@app.timer(interval=10.0)
async def print_top5():
    top = sorted(domain_counts.items(), key=lambda kv: kv[1], reverse=True)[:5]
    if not top:
        log.info("no data yet")
        return
    log.info("=== top 5 root domains ===")
    for i, (domain, count) in enumerate(top, 1):
        log.info("%d. .%-6s %d visits", i, domain, count)


if __name__ == "__main__":
    app.main()
