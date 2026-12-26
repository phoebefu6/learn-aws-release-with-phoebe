"""Session 2 drill: is the package that patients use really the one that was tested?

events.csv     what happened to 24 releases: time, release, step, package, result
               step is build, test, approve or live. package is a short fingerprint of its content
packages.json  the files inside two packages of release R-114: the tested one, and the live one

The releases are constructed.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent


def read_events() -> list[dict]:
    """Given: the rows of events.csv, in the order of time."""
    with (HERE / "events.csv").open() as file:
        return list(csv.DictReader(file))


def fingerprint(files: dict) -> str:
    """The first 8 letters of a SHA-256 over all names and contents.

    The order of the files must not matter. Put the sorted (name, content) pairs into json.dumps, and hash that text.
    """
    text = json.dumps(sorted(files.items()))
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def difference(a: dict, b: dict) -> dict:
    """Compare two packages: {"only_a": [...], "only_b": [...], "changed": [...]}, each a sorted list of file names."""
    return {"only_a": sorted(a.keys() - b.keys()), "only_b": sorted(b.keys() - a.keys()),
            "changed": sorted(name for name in a.keys() & b.keys() if a[name] != b[name])}


def history(events: list[dict], release: str) -> dict:
    """The last event of each step for one release, before it went live: {"build": event, "test": event, ...}.

    Stop after the step "live". What happens later cannot make a release safe.
    """
    found = {}
    for event in events:
        if event["release"] == release:
            found[event["step"]] = event
            if event["step"] == "live":
                break
    return found


def problems(steps: dict) -> list[str]:
    """Why this release should not have gone live. [] if everything is right. Check in this order:

    "not tested"                    there is no test
    "tested another package"        the test used another package than live
    "tests failed"                  the result of the test is not "passed"
    "not approved"                  there is no approval
    "approved another package"      the approval was for another package than live
    """
    live, found = steps["live"]["package"], []
    if "test" not in steps:
        found.append("not tested")
    else:
        if steps["test"]["package"] != live:
            found.append("tested another package")
        if steps["test"]["result"] != "passed":
            found.append("tests failed")
    if "approve" not in steps:
        found.append("not approved")
    elif steps["approve"]["package"] != live:
        found.append("approved another package")
    return found


def review(events: list[dict]) -> dict:
    """{release: problems} for every release that went live and has at least one problem."""
    releases = [event["release"] for event in events if event["step"] == "live"]
    found = {release: problems(history(events, release)) for release in releases}
    return {release: why for release, why in found.items() if why}


if __name__ == "__main__":
    events = read_events()
    live = [e["release"] for e in events if e["step"] == "live"]
    green = [r for r in live if any(e["release"] == r and e["step"] == "test" and e["result"] == "passed" for e in events)]
    found = review(events)
    print(f"{len(live)} releases went live")
    print(f"{len(green):>2} have a green test somewhere")
    print(f"{len(live) - len(found):>2} are really in order\n")
    for release, why in found.items():
        print(f"{release}  {', '.join(why)}")
    tested, now = (json.loads((HERE / "packages.json").read_text())[k] for k in ("tested", "live"))
    print(f"\nR-114: tested {fingerprint(tested)}, live {fingerprint(now)}")
    for name in difference(tested, now)["changed"]:
        print(f"  {name}: {tested[name]!r} became {now[name]!r}")
