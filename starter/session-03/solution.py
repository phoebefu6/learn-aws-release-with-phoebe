"""Session 3 drill: continue, go back, or wait? Decide with numbers.

releases.csv  the first bookings of four releases: release, time, version (old or new), result (ok or failed)
              Some patients got the new version, and the others still got the old one

The bookings are constructed.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from math import ceil, comb
from pathlib import Path

HERE = Path(__file__).parent


def read_releases() -> dict:
    """Given: {release: [row, row, ...]}."""
    found: dict = {}
    with (HERE / "releases.csv").open() as file:
        for row in csv.DictReader(file):
            found.setdefault(row["release"], []).append(row)
    return found


def count(rows: list[dict]) -> dict:
    """{"old": (bookings, failed), "new": (bookings, failed)}."""
    return {v: (sum(r["version"] == v for r in rows), sum(r["version"] == v and r["result"] == "failed" for r in rows)) for v in ("old", "new")}


def chance(bookings: int, share: float, least: int) -> float:
    """The chance to see at least `least` failures in `bookings`, if a booking fails with the chance `share`.

    The chance of exactly i failures is comb(bookings, i) * share**i * (1 - share)**(bookings - i).
    Add them up for 0 to least - 1, and subtract the sum from 1.
    """
    return 1 - sum(comb(bookings, i) * share**i * (1 - share) ** (bookings - i) for i in range(least))


def enough(share: float, least: int, sure: float = 0.95) -> int:
    """How many bookings do you need, so that a version that fails with the chance `share` shows at least `least` failures?

    The smallest number of bookings for which chance(...) is at least `sure`.
    """
    bookings = least
    while chance(bookings, share, least) < sure:
        bookings += 1
    return bookings


def minutes(bookings: int, per_hour: int, share: float) -> int:
    """How long must you wait until the new version has had this many bookings? `share` is its part of the traffic. Round up."""
    return ceil(round(bookings / (per_hour * share) * 60, 6))


def decide(old: tuple, new: tuple, worst: float = 0.05) -> str:
    """"go back", "wait" or "continue". Check in this order:

    go back    at least two failures, and more than luck can explain: if the new version were as good as the old one,
               so many failures would have a chance below 1%. Use at least 0.005 as the share of the old version,
               because 0 is never true
    wait       there are fewer bookings than enough(worst, 1), so a bad version could still look good
    continue   there were enough bookings, and nothing strange
    """
    bookings, failed = new
    usual = max(old[1] / old[0], 0.005)
    if failed >= 2 and chance(bookings, usual, failed) < 0.01:
        return "go back"
    return "wait" if bookings < enough(worst, 1) else "continue"


if __name__ == "__main__":
    text = lambda pair: f"{pair[1]} of {pair[0]}"
    print(f"{'release':<9}{'old: failed':>13}{'new: failed':>13}   {'any failure?':<14}{'your rule'}")
    for release, rows in read_releases().items():
        c = count(rows)
        simple = "go back" if c["new"][1] else "continue"
        print(f"{release:<9}{text(c['old']):>13}{text(c['new']):>13}   {simple:<14}{decide(c['old'], c['new'])}")
    n = enough(0.05, 1)
    print(f"\nTo see a fault that hits 1 booking in 20, you need {n} bookings on the new version.")
    print(f"{'bookings an hour':<18}{'10% go first':>14}{'50% go first':>14}")
    for per_hour in (120, 1200):
        print(f"{per_hour:<18}{str(minutes(n, per_hour, 0.1)) + ' min':>14}{str(minutes(n, per_hour, 0.5)) + ' min':>14}")
