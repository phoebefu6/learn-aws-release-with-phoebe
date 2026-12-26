"""Session 1 drill: an alarm that finds the real faults, and lets people sleep.

numbers.csv  one week of the online booking. One line for every five minutes in which something was measured:
             time, requests, errors, test. At night there may be no request, so requests and errors are empty.
             test is 1 if the test booking got an answer. It runs every five minutes, day and night.
             If the whole service is down, there is no line at all.
another_week.csv  a different week, with faults at the same times. For the end of the drill
faults.csv   the three things that really went wrong. Your alarm should find them

The week is constructed.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).parent
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
STEP = 5  # minutes


def slot(text: str) -> int:
    """Given: 'Tue 10:05' becomes the number of the five-minute step in the week."""
    day, clock = text.split()
    hour, minute = clock.split(":")
    return (DAYS.index(day) * 1440 + int(hour) * 60 + int(minute)) // STEP


def read_week(name: str = "numbers.csv") -> list[dict]:
    """Given: 2,016 steps. A step that was not measured is {"requests": None, "errors": None, "test": None}."""
    week = [{"requests": None, "errors": None, "test": None} for _ in range(7 * 1440 // STEP)]
    with (HERE / name).open() as file:
        for row in csv.DictReader(file):
            week[slot(row["time"])] = {k: int(row[k]) if row[k] else None for k in ("requests", "errors", "test")}
    return week


def read_faults() -> list[tuple]:
    """Given: [(name, first step, step after the last)]."""
    with (HERE / "faults.csv").open() as file:
        return [(row["fault"], slot(row["start"]), slot(row["end"])) for row in csv.DictReader(file)]


def rate(row: dict, least: int = 1) -> float | None:
    """Errors for every 100 requests. None if nothing was measured, or if there were fewer than `least` requests."""
    if row["requests"] is None or row["requests"] < least:
        return None
    return 100 * row["errors"] / row["requests"]


def states(values: list, bad, m: int, n: int, missing: str = "good") -> list[str]:
    """The state of the alarm after each step: "ALARM" if at least m of the last n values are bad, or else "OK".

    `bad` is a function: bad(value) is True or False. It cannot work with None.
    `missing` says what a None counts as: "good" or "bad". Before the first value, there is nothing to count.
    """
    marks = [missing == "bad" if value is None else bad(value) for value in values]
    return ["ALARM" if sum(marks[max(0, i - n + 1):i + 1]) >= m else "OK" for i in range(len(marks))]


def either(first: list[str], second: list[str]) -> list[str]:
    """One alarm made from two: "ALARM" while at least one of them is in "ALARM"."""
    return ["ALARM" if "ALARM" in pair else "OK" for pair in zip(first, second)]


def calls(found: list[str]) -> list[int]:
    """The steps in which somebody is called: only when the state changes to "ALARM", not while it stays there."""
    return [i for i, state in enumerate(found) if state == "ALARM" and (i == 0 or found[i - 1] != "ALARM")]


def judge(called: list[int], faults: list[tuple]) -> dict:
    """Compare the calls with what really happened: {"found": {name: minutes until the first call}, "for_nothing": number}.

    A fault that got no call is not in "found". Each step ends five minutes after it starts, and the call comes at
    its end. So a call in the first step of a fault comes after 5 minutes.
    """
    found, for_nothing = {}, 0
    for step in called:
        name = next((name for name, start, end in faults if start <= step < end), None)
        if name is None:
            for_nothing += 1
        elif name not in found:
            start = next(s for f, s, _ in faults if f == name)
            found[name] = (step - start + 1) * STEP
    return {"found": found, "for_nothing": for_nothing}


if __name__ == "__main__":
    week, faults = read_week(*sys.argv[1:2]), read_faults()
    errors = lambda least, limit, m, n, missing="good": states([rate(row, least) for row in week], lambda v: v >= limit, m, n, missing)
    silent = states([row["test"] for row in week], lambda v: v < 1, 2, 2, "bad")
    tries = [("one bad step, 5%", errors(1, 5, 1, 1)), ("3 of 3, 5%", errors(1, 5, 3, 3)), ("and silence is bad", errors(1, 5, 3, 3, "bad")),
             ("3 of 5, 3%, 20 requests", errors(20, 3, 3, 5)), ("and the test booking", either(errors(20, 3, 3, 5), silent))]
    print(f"{'alarm':<25}{'calls':>6}{'for nothing':>13}" + "".join(f"{name:>13}" for name, _, _ in faults))
    for name, found in tries:
        called = calls(found)
        result = judge(called, faults)
        times = "".join(f"{str(result['found'][f]) + ' min' if f in result['found'] else 'missed':>13}" for f, _, _ in faults)
        print(f"{name:<25}{len(called):>6}{result['for_nothing']:>13}{times}")
