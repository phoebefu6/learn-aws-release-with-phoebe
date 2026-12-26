"""Make one week of numbers from the online booking of Brackenhall Clinics. Everything is constructed.

numbers.csv  one line for every five minutes in which something was measured: time, requests, errors, test
             test is 1 if the test booking, which runs every five minutes, day and night, got an answer
             At night there may be no request at all. Then requests and errors are empty.
             If the whole service is down, there is no line.
another_week.csv  the same faults, other numbers
faults.csv   what really went wrong
"""
import ast
import csv
import random
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "starter/session-01"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
FAULTS = [("bad release", "Tue 10:00", "Tue 10:45"), ("silence", "Thu 08:10", "Thu 09:00"), ("slow leak", "Fri 13:00", "Fri 16:30")]
BLIPS = [("Mon", 9, 35), ("Mon", 15, 10), ("Wed", 11, 20), ("Wed", 16, 40), ("Thu", 14, 5), ("Fri", 10, 25), ("Sat", 11, 0)]


def at(text):
    d, t = text.split(); h, m = map(int, t.split(":"))
    return DAYS.index(d) * 1440 + h * 60 + m


def make(seed=13):
    r = random.Random(seed); rows = []
    for t in range(0, 7 * 1440, 5):
        d, h, m = t // 1440, t % 1440 // 60, t % 60
        fault = next((f[0] for f in FAULTS if at(f[1]) <= t < at(f[2])), None)
        if fault == "silence":
            continue
        weekend = d > 4
        mean = (75 if 8 <= h < 18 else 32 if 7 <= h < 22 else 1.2) * (0.5 if weekend and h >= 7 and h < 22 else 1)
        n = max(0, round(r.gauss(mean, mean ** 0.5)))
        p = {"bad release": 0.14, "slow leak": 0.045}.get(fault, 0.004)
        if (DAYS[d], h, m) in BLIPS:
            p = 0.13
        if h == 3 and m in (0, 5, 10):  # the nightly copy makes the booking table slow for a few people
            n, p = max(n, 2), 0.6
        e = sum(r.random() < p for _ in range(n))
        if (DAYS[d], h, m) in BLIPS:
            e = max(e, 6)
        rows.append([f"{DAYS[d]} {h:02d}:{m:02d}", n or "", e if n else "", 1])
    return rows


def blank(folder):
    """drill.py is solution.py without the bodies of the functions that are not marked as given."""
    text = (folder / "solution.py").read_text(); lines = text.split("\n")
    for f in reversed([n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)]):
        if not ast.get_docstring(f).startswith("Given"):
            lines[f.body[0].end_lineno:f.end_lineno] = ["    raise NotImplementedError"]
    out = "\n".join(lines).replace("One worked answer. Try drill.py first. To run the tests against this file:\n    DRILL=solution python3 -m unittest -v", "Fill in the functions that raise NotImplementedError. Then run:\n    python3 -m unittest -v")
    (folder / "drill.py").write_text(out)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, head, rows in (("numbers.csv", ["time", "requests", "errors", "test"], make()), ("another_week.csv", ["time", "requests", "errors", "test"], make(8)), ("faults.csv", ["fault", "start", "end"], FAULTS)):
        with (OUT / name).open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
        print(name, len(rows))
    week = {r[0]: r for r in make()}  # the exercise on the page uses the same week: "requests.errors" for each step, "x" if nothing was measured
    steps = [week.get(f"{d} {m // 60:02d}:{m % 60:02d}") for d in DAYS for m in range(0, 1440, 5)]
    code = ",".join("x" if r is None else f"{r[1]}.{r[2]}" if r[1] else "" for r in steps)
    (OUT.parent.parent / "assets/week.js").write_text("/* One constructed week, made by materials/make_week.py */\nvar WEEK = \"" + code + "\";\nif (typeof module !== \"undefined\") module.exports = WEEK;\n")
    blank(OUT)
