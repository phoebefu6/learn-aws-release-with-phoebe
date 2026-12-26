"""Session 5 drill: a repair that runs by itself, with limits.

servers.json   the 12 servers of the old waiting-room program, three for each clinic
alarms.csv     one night of alarms: minute (counted from 22:00), time, server, problem
update.json    the servers on which a new update fails. You do not know this before you try

The night is constructed.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).parent
REPAIRS = {"stuck": "restart the program", "disk full": "delete old log files"}  # written repairs, for these two only
LIMITS = {"many": 4, "tries": 2}


def read(name: str) -> dict | list:
    """Given: one of the JSON files."""
    return json.loads((HERE / name).read_text())


def read_alarms() -> list[dict]:
    """Given: [{"minute": 70, "time": "23:10", "server": "mill-1", "problem": "stuck"}, ...]."""
    with (HERE / "alarms.csv").open() as file:
        return [{**row, "minute": int(row["minute"])} for row in csv.DictReader(file)]


def clinic(server: str) -> str:
    """Given: mill-1 belongs to mill."""
    return server.rsplit("-", 1)[0]


def waves(servers: list[str], keep: int) -> list[list[str]]:
    """Groups of servers to update one after the other, so that each clinic always keeps `keep` servers.

    With three servers and keep=2, each wave takes one server from each clinic. Keep the order of the list.
    """
    groups: dict = {}
    for server in servers:
        groups.setdefault(clinic(server), []).append(server)
    found: list[list[str]] = []
    for members in groups.values():
        step = max(len(members) - keep, 1)
        for i in range(0, len(members), step):
            if i // step == len(found):
                found.append([])
            found[i // step] += members[i:i + step]
    return found


def rollout(groups: list[list[str]], update, most: int) -> dict:
    """Update group after group. {"done": [...], "failed": [...], "not touched": [...]}.

    update(server) returns True if it worked. A group that has started is finished.
    Do not start another group after more than `most` failures.
    """
    found: dict = {"done": [], "failed": [], "not touched": []}
    for group in groups:
        if len(found["failed"]) > most:
            found["not touched"] += group
            continue
        for server in group:
            found["done" if update(server) else "failed"].append(server)
    return found


def recent(log: list[dict], now: int, minutes: int) -> list[dict]:
    """The lines of the log from the last `minutes` minutes: now - minutes < minute <= now."""
    return [line for line in log if now - minutes < line["minute"] <= now]


def decide(alarm: dict, log: list[dict], limits: dict) -> str:
    """"repair", "wait" or "ask". `log` has all earlier alarms, with the decision in "what". Check in this order:

    ask      there is no written repair for this problem
    ask      in the last 10 minutes, at least limits["many"] different servers had an alarm, this one included.
             The cause is somewhere else
    ask      this server was repaired limits["tries"] times or more in the last 60 minutes. It does not help
    wait     another server of the same clinic was repaired in the last 10 minutes. It may still be starting
    repair   everything else
    """
    now, server = alarm["minute"], alarm["server"]
    if alarm["problem"] not in REPAIRS:
        return "ask"
    if len({line["server"] for line in recent(log, now, 10)} | {server}) >= limits["many"]:
        return "ask"
    if sum(line["server"] == server and line["what"] == "repair" for line in recent(log, now, 60)) >= limits["tries"]:
        return "ask"
    if any(clinic(line["server"]) == clinic(server) and line["server"] != server and line["what"] == "repair" for line in recent(log, now, 10)):
        return "wait"
    return "repair"


def night(alarms: list[dict], limits: dict) -> list[dict]:
    """The log of the whole night: every alarm, with the decision in "what"."""
    log: list[dict] = []
    for alarm in alarms:
        log.append({**alarm, "what": decide(alarm, log, limits)})
    return log


def most_at_once(log: list[dict]) -> int:
    """Given: how many servers were being repaired in the same 10 minutes, at the worst moment."""
    repairs = [line for line in log if line["what"] == "repair"]
    return max((len({r["server"] for r in recent(repairs, line["minute"], 10)}) for line in repairs), default=0)


def calls(log: list[dict]) -> list[dict]:
    """Given: questions to a person. If the last one was less than 30 minutes ago, they are already awake."""
    found: list[dict] = []
    last = -99
    for line in log:
        if line["what"] == "ask":
            if line["minute"] - last >= 30:
                found.append(line)
            last = line["minute"]
    return found


if __name__ == "__main__":
    alarms, servers, bad = read_alarms(), read("servers.json"), read("update.json")
    before = [{**a, "what": "repair"} for a in alarms]
    after = night(alarms, LIMITS)
    print(f"{'':<24}{'restart always':>16}{'your limits':>14}")
    for name, value in (("repairs", lambda g: sum(x["what"] == "repair" for x in g)), ("at the same time", most_at_once), ("calls to a person", lambda g: len(calls(g)))):
        print(f"{name:<24}{value(before):>16}{value(after):>14}")
    print("\nWhat the person hears")
    for line in calls(after):
        print(f"  {line['time']}  {line['server']}: {line['problem']}")
    print("\nThe update")
    for name, groups, most in (("all at once", [servers], 99), ("in waves, stop early", waves(servers, 2), 1)):
        r = rollout(groups, lambda s: s not in bad, most)
        print(f"  {name:<22}{len(r['done']):>2} done  {len(r['failed']):>2} failed  {len(r['not touched']):>2} not touched")
