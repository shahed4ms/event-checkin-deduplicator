"""Report the earliest check-in per attendee and count repeat scans."""

import argparse
import csv
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

FIELDS = ["event", "attendee", "scanned_at"]
REPORT = """
SELECT event, attendee, MIN(scanned_at) AS first_scan,
       COUNT(*) - 1 AS repeat_scans
FROM scans
GROUP BY event, attendee
ORDER BY event, first_scan, attendee
"""


def read_scans(path):
    with path.open(encoding="utf-8", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != FIELDS:
            raise ValueError("expected header: " + ",".join(FIELDS))
        for number, row in enumerate(rows, 2):
            try:
                event, attendee, scanned_at = (value.strip() for value in row)
                parsed = datetime.strptime(scanned_at, "%Y-%m-%dT%H:%M:%SZ")
                if not event or not attendee or scanned_at != parsed.isoformat() + "Z":
                    raise ValueError
            except ValueError:
                raise ValueError(f"row {number}: expected event, attendee and UTC timestamp") from None
            yield event, attendee, scanned_at


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    db = sqlite3.connect(":memory:")
    try:
        with db:
            db.execute("CREATE TABLE scans (event TEXT, attendee TEXT, scanned_at TEXT)")
            db.executemany("INSERT INTO scans VALUES (?, ?, ?)", read_scans(args.csv))
            rows = db.execute(REPORT).fetchall()
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    finally:
        db.close()

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["event", "attendee", "first_scan", "repeat_scans"])
    writer.writerows(rows)


if __name__ == "__main__":
    main()
