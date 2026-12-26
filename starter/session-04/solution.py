"""Session 4 drill: read a change before it happens.

file.json   what the template says today: {resource: {"type": ..., "keep": true or false, "set": {property: value}}}
            "keep" is true if the template protects the resource when it is removed or replaced
live.json   what is really there: {resource: {property: value}}. AWS adds properties that the file never mentioned
new.json    the template after the change that a colleague wants to make
effects.json  what a change does: {type: {property: "none", "short stop" or "replace"}}

The system is constructed. The effects are from the CloudFormation documentation.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
HOLDS_DATA = {"AWS::RDS::DBInstance", "AWS::DynamoDB::Table", "AWS::S3::Bucket"}


def read(name: str) -> dict:
    """Given: one of the JSON files."""
    return json.loads((HERE / name).read_text())


def drift(file: dict, live: dict) -> dict:
    """What somebody changed by hand: {resource: {property: (in the file, really)}}, or {resource: "gone"}.

    Compare only the properties that the file sets. Leave out resources without a difference.
    """
    found = {}
    for name, resource in file.items():
        if name not in live:
            found[name] = "gone"
            continue
        changed = {p: (v, live[name].get(p)) for p, v in resource["set"].items() if live[name].get(p) != v}
        if changed:
            found[name] = changed
    return found


def plan(file: dict, new: dict, effects: dict) -> dict:
    """What the change will do: {resource: "add", "remove", "none", "short stop" or "replace"}. Leave out what stays the same.

    If several properties change, the worst effect counts. If a property is not in `effects`, expect the worst: "replace".
    """
    order, found = ["none", "short stop", "replace"], {}
    for name in sorted(file.keys() | new.keys()):
        if name not in new:
            found[name] = "remove"
        elif name not in file:
            found[name] = "add"
        else:
            a, b = file[name]["set"], new[name]["set"]
            changed = [p for p in a.keys() | b.keys() if a.get(p) != b.get(p)]
            if changed:
                known = effects.get(new[name]["type"], {})
                found[name] = max((known.get(p, "replace") for p in changed), key=order.index)
    return found


def danger(steps: dict, file: dict) -> list[str]:
    """Resources that hold data, and would be removed or replaced without protection ("keep" is false). Sorted."""
    return sorted(name for name, what in steps.items() if what in ("remove", "replace") and file[name]["type"] in HOLDS_DATA and not file[name]["keep"])


def overwritten(by_hand: dict, file: dict, new: dict) -> list[tuple]:
    """Changes made by hand that this change would undo: [(resource, property)], sorted.

    A normal update only touches properties that are different between the old and the new file.
    """
    return sorted((name, p) for name, changed in by_hand.items() if changed != "gone" and name in new
                  for p in changed if file[name]["set"].get(p) != new[name]["set"].get(p))


def answer(dangerous: list, undone: list) -> str:
    """"stop" if data is in danger, "ask" if work done by hand would be undone, or else "go"."""
    return "stop" if dangerous else "ask" if undone else "go"


if __name__ == "__main__":
    file, live, new, effects = (read(f"{name}.json") for name in ("file", "live", "new", "effects"))
    by_hand, steps = drift(file, live), plan(file, new, effects)
    print("Changed by hand since the last release")
    for name, changed in by_hand.items():
        for p, (a, b) in changed.items():
            print(f"  {name:<14}{p}: the file says {a}, really {b}")
    print("\nWhat the new file will do")
    for name, what in steps.items():
        print(f"  {name:<14}{what}")
    risk, undone = danger(steps, file), overwritten(by_hand, file, new)
    print(f"\nData in danger:        {', '.join(risk) or 'nothing'}")
    print(f"Work that is undone:   {', '.join(f'{n} {p}' for n, p in undone) or 'nothing'}")
    print(f"Answer:                {answer(risk, undone)}")
