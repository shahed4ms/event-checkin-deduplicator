# Event Check-in Deduplicator

Event staff can audit a scanner export for repeat check-ins. The report keeps the earliest scan for each attendee at each event and counts all subsequent scan records for that pair.

## Skills demonstrated

Python CSV validation and SQLite aggregation. The CLI validates UTC timestamps and loads rows with parameterized inserts. SQL groups scans by event and attendee, so an attendee can appear separately at multiple events.

## Setup and sample

Requires Python 3.10 or later with its standard SQLite module. From the project directory:

```sh
python3 audit.py demo.csv
python3 -m unittest -v
```

The included CSV is synthetic. It contains four scan records. These two rows arrive out of order:

```csv
event,attendee,scanned_at
workshop,A01,2026-12-01T09:05:00Z
workshop,A01,2026-12-01T09:00:00Z
```

The full demo produces:

```csv
event,attendee,first_scan,repeat_scans
talk,A01,2026-12-01T11:00:00Z,0
workshop,A01,2026-12-01T09:00:00Z,1
workshop,A02,2026-12-01T09:03:00Z,0
```

## Limitations

Input must use UTC timestamps at whole-second precision. Identical records count as repeat scans because the export has no scanner record ID. The database is in memory, so this tool is intended for small exports.

## Resume bullet

Built a Python and SQLite CLI that consolidates repeat event check-ins and reports first arrivals. Verified out-of-order scans, separate events, and rejection of invalid input before any report is emitted.
