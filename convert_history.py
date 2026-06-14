import argparse
import csv
import json
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("convert_history")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="History.json")
    ap.add_argument("--out", default="history.csv")
    args = ap.parse_args()

    with open(args.input) as f:
        data = json.load(f)

    entries = data["history"]
    with open(args.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["url", "title", "time_usec", "visit_count"])
        for e in entries:
            w.writerow([e.get("url", ""), e.get("title", ""),
                        e.get("time_usec", 0), e.get("visit_count", 1)])
    log.info("wrote %d rows to %s", len(entries), args.out)


if __name__ == "__main__":
    main()
