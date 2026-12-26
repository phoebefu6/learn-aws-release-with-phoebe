"""Session 6 drill: a live incident. Something is broken, and people are waiting.

message-1.md, message-2.md, message-3.md   what people tell you. Open them at the minute that the guide says
alarms.csv, changes.csv, reports.csv       time, who, what
flow.log       the network log of the clinics' private network, in the default format of VPC flow logs
hosts.json     which address is what
live.csv       the bookings as they are now
copy.csv       the bookings as they were at 08:59, from a restored copy of the table
cancelled.csv  bookings that patients cancelled themselves after 08:59

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example. The people do not exist.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).parent


def read(name: str) -> list[dict]:
    """Given: the rows of one CSV file."""
    with (HERE / f"{name}.csv").open() as file:
        return list(csv.DictReader(file))


def minute(time: str) -> int:
    """Given: "09:15" is minute 555 of the day."""
    return int(time[:2]) * 60 + int(time[3:5])


def timeline(sources: dict) -> list[dict]:
    """One list from several: {"alarm": [...], "change": [...]}. Add "from" (the name of the source). Sort by time."""
    return sorted(({**row, "from": name} for name, rows in sources.items() for row in rows), key=lambda row: row["time"])


def suspects(events: list[dict], start: str, within: int = 30) -> list[dict]:
    """The changes (from "change") in the last `within` minutes before the trouble started. The newest comes first."""
    return [e for e in reversed(events) if e["from"] == "change" and 0 <= minute(start) - minute(e["time"]) <= within]


def blocked(lines: list[str], inside: str = "10.0.") -> dict:
    """Refused connections between our own machines: {(source, destination, port): how many lines}.

    The fields of a line are: version, account, interface, source, destination, source port, destination port,
    protocol, packets, bytes, start, end, action, status. Refused lines have the action REJECT.
    Leave out sources that are not `inside`. Strangers on the internet knock on every door, all day.
    """
    found: dict = {}
    for line in lines:
        field = line.split()
        if field[12] == "REJECT" and field[3].startswith(inside):
            key = (field[3], field[4], int(field[6]))
            found[key] = found.get(key, 0) + 1
    return found


def put_back(live: list[dict], copy: list[dict], cancelled: set) -> dict:
    """Repair the lost bookings: {"bookings": all bookings afterwards, "returned": [ids], "call": [ids]}.

    live wins     if a booking is in both, keep it as it is now. Somebody may have moved it
    cancelled     do not bring back what a patient cancelled
    call          somebody else has the same clinic and time now. Do not put it back. Call the patient
    Take the lost ones in the order of `copy`.
    """
    bookings, returned, call = list(live), [], []
    known = {b["id"] for b in live}
    taken = {(b["clinic"], b["time"]) for b in live}
    for b in copy:
        if b["id"] in known or b["id"] in cancelled:
            continue
        if (b["clinic"], b["time"]) in taken:
            call.append(b["id"])
        else:
            returned.append(b["id"])
            bookings.append(b)
    return {"bookings": bookings, "returned": returned, "call": call}


def times(start: str, noticed: str, better: str) -> dict:
    """{"to notice": minutes, "to repair": minutes, "patients waited": minutes} from start to noticed, noticed to better, and start to better."""
    a, b, c = minute(start), minute(noticed), minute(better)
    return {"to notice": b - a, "to repair": c - b, "patients waited": c - a}


if __name__ == "__main__":
    events = timeline({"alarm": read("alarms"), "change": read("changes"), "report": read("reports")})
    print("What happened")
    for e in events:
        print(f"  {e['time']}  {e['from']:<8}{e['who']}: {e['what']}")
    print("\nChanges shortly before 09:06")
    for e in suspects(events, "09:06"):
        print(f"  {e['time']}  {e['who']}: {e['what']}")
    host = json.loads((HERE / "hosts.json").read_text())
    print("\nRefused inside our network")
    for (a, b, port), n in blocked((HERE / "flow.log").read_text().splitlines()).items():
        print(f"  {host[a]} to {host[b]}, port {port}: {n} times")
    live, copy, cancelled = read("live"), read("copy"), {b["id"] for b in read("cancelled")}
    r = put_back(live, copy, cancelled)
    print(f"\nBookings: {len(copy)} at 08:59, {len(live)} now, {len(r['bookings'])} after the repair")
    print(f"  put back: {len(r['returned'])}   cancelled by patients: {len(cancelled)}   call: {', '.join(r['call'])}")
    print("\nFailed bookings:", ", ".join(f"{k} {v} min" for k, v in times("09:06", "09:15", "09:21").items()))
