"""Data for drills 2 to 4, and drill.py for all. Everything is constructed. Run: python3 materials/make_drills.py"""
import csv
import json
import random
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "starter/session-02")]
START = HERE.parent / "starter"


def table(path, head, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)


def two():
    from solution import fingerprint
    r, rows, minute = random.Random(5), [], 9 * 60
    tested = {"app.py": "version 114", "texts.py": "version 114", "settings.json": '{"clinic_day_ends": "18:00"}', "libraries.txt": "calendar-tools 2.4.1"}
    live = {**tested, "libraries.txt": "calendar-tools 2.5.0"}
    new = lambda: "".join(r.choice("0123456789abcdef") for _ in range(8))
    for i in range(24):
        name, a = f"R-{101 + i}", new()
        steps = [("build", a, ""), ("test", a, "passed"), ("approve", a, ""), ("live", a, "")]
        if i in (3, 9, 17):  # the first test found something, so it was built again
            b = new(); steps = [("build", a, ""), ("test", a, "failed"), ("build", b, ""), ("test", b, "passed"), ("approve", b, ""), ("live", b, "")]
        if i == 6:   # approved, then built again and tested, but nobody approved the second one
            b = new(); steps = [("build", a, ""), ("test", a, "passed"), ("approve", a, ""), ("build", b, ""), ("test", b, "passed"), ("live", b, "")]
        if i == 13:  # built again for live, with a newer library
            a, b = fingerprint(tested), fingerprint(live)
            steps = [("build", a, ""), ("test", a, "passed"), ("approve", a, ""), ("build", b, ""), ("live", b, "")]
        if i == 19:  # tested only after it was live
            steps = [("build", a, ""), ("approve", a, ""), ("live", a, ""), ("test", a, "passed")]
        if i == 21:  # the last test failed, and it went live because an earlier one was green
            steps = [("build", a, ""), ("test", a, "passed"), ("test", a, "failed"), ("approve", a, ""), ("live", a, "")]
        for step, package, result in steps:
            minute += r.randint(4, 40)
            rows.append([f"{minute // 1440 + 1:02d} Mar {minute % 1440 // 60:02d}:{minute % 60:02d}", name, step, package, result])
        minute += r.randint(200, 900)
    table(START / "session-02/events.csv", ["time", "release", "step", "package", "result"], rows)
    (START / "session-02/packages.json").write_text(json.dumps({"tested": tested, "live": live}, indent=2) + "\n")


def three():
    r, rows = random.Random(3), []
    for release, old, new in (("R-125", (132, 1), (130, 1)), ("R-126", (118, 0), (64, 5)), ("R-127", (27, 0), (3, 1)), ("R-128", (108, 1), (12, 0))):
        items = [("old", "failed" if i < old[1] else "ok") for i in range(old[0])] + [("new", "failed" if i < new[1] else "ok") for i in range(new[0])]
        r.shuffle(items)
        for i, (version, result) in enumerate(items):
            t = 8 * 3600 + i * 30
            rows.append([release, f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}", version, result])
    table(START / "session-03/releases.csv", ["release", "time", "version", "result"], rows)


def four():
    thing = lambda kind, keep, **p: {"type": f"AWS::{kind}", "keep": keep, "set": p}
    file = {
        "Database": thing("RDS::DBInstance", False, DBInstanceIdentifier="booking-db", DBInstanceClass="db.t4g.small", AllocatedStorage=50, BackupRetentionPeriod=7),
        "BookingFn": thing("Lambda::Function", False, FunctionName="booking", MemorySize=512, Timeout=5),
        "TextFn": thing("Lambda::Function", False, FunctionName="texts", MemorySize=256, Timeout=10),
        "Letters": thing("S3::Bucket", True, BucketName="brackenhall-letters"),
        "Holds": thing("DynamoDB::Table", False, TableName="holds", BillingMode="PAY_PER_REQUEST"),
    }
    live = {k: {**v["set"], "Arn": f"arn:aws:example:{k.lower()}"} for k, v in file.items()}
    live["BookingFn"]["Timeout"] = 15          # somebody helped on a Friday evening
    live["Database"]["BackupRetentionPeriod"] = 14
    new = json.loads(json.dumps(file))
    new["Database"]["set"]["DBInstanceIdentifier"] = "brackenhall-booking-db"   # "only a clearer name"
    new["BookingFn"]["set"].update(MemorySize=1024, Timeout=6)
    new["Queue"] = thing("SQS::Queue", False, QueueName="texts")
    effects = {
        "AWS::RDS::DBInstance": {"DBInstanceIdentifier": "replace", "DBInstanceClass": "short stop", "AllocatedStorage": "none", "BackupRetentionPeriod": "short stop"},
        "AWS::Lambda::Function": {"FunctionName": "replace", "MemorySize": "none", "Timeout": "none"},
        "AWS::S3::Bucket": {"BucketName": "replace"},
        "AWS::DynamoDB::Table": {"TableName": "replace", "BillingMode": "none"},
    }
    for name, value in (("file", file), ("live", live), ("new", new), ("effects", effects)):
        (START / f"session-04/{name}.json").write_text(json.dumps(value, indent=2) + "\n")


CLINICS = {"mill": "Mill Lane", "station": "Station View", "harbour": "Harbour Road", "park": "Park Gate"}


def five():
    servers = [f"{c}-{i}" for c in CLINICS for i in (1, 2, 3)]
    a = [(22, "harbour-2", "stuck"), (64, "mill-1", "disk full"), (67, "mill-3", "stuck"), (77, "mill-3", "stuck")]
    a += [(m, "station-2", "stuck") for m in (130, 146, 162, 178)]                                  # a restart helps for 15 minutes only
    a += [(245 + i // 3, s, "stuck") for i, s in enumerate(servers)]                                # the database does not answer: all of them
    a += [(m + i // 4, s, "stuck") for m in (256, 267) for i, s in enumerate(servers)]
    a += [(372, "park-1", "clock is wrong"), (431, "park-2", "disk full")]
    table(START / "session-05/alarms.csv", ["minute", "time", "server", "problem"], [(m, f"{(22 + m // 60) % 24:02d}:{m % 60:02d}", s, p) for m, s, p in a])
    (START / "session-05/servers.json").write_text(json.dumps(servers) + "\n")
    (START / "session-05/update.json").write_text(json.dumps(["mill-1", "mill-2", "harbour-1", "harbour-3", "park-3"]) + "\n")


def six():
    r, out = random.Random(6), START / "session-06"
    names, slots = list(CLINICS.values()), [f"{h:02d}:{m:02d}" for h in range(10, 17) for m in (0, 20, 40)]
    free = [(c, t) for c in names for t in slots]
    r.shuffle(free)
    book = lambda n: [f"B-{n}", *free.pop(), f"P-{r.randint(1, 900):04d}"]
    copy = [book(4101 + i) for i in range(58)]
    lost = sorted(r.sample(range(58), 23))
    live = [list(b) for i, b in enumerate(copy) if i not in lost]
    live[4][1:3] = free.pop()                                                     # moved by the patient
    new = [book(4159 + i) for i in range(6)]
    for n, i in zip(new, (lost[3], lost[14])):
        n[1:3] = copy[i][1:3]                                                     # took the free time of a lost booking
    head = ["id", "clinic", "time", "patient"]
    table(out / "copy.csv", head, copy); table(out / "live.csv", head, live + new)
    table(out / "cancelled.csv", ["id", "time"], [(copy[lost[7]][0], "09:12"), (copy[lost[11]][0], "09:18"), (copy[lost[19]][0], "09:26")])
    head = ["time", "who", "what"]
    table(out / "changes.csv", head, [
        ("08:20", "L. Moreau", "new opening hours on the start page"), ("08:58", "T. Okafor", "removed old network rules in the console"),
        ("09:00", "release line", "booking R-131 is live for everybody")])
    table(out / "alarms.csv", head, [("09:15", "booking-errors", "12% of bookings have failed since 09:06")])
    table(out / "reports.csv", head, [("09:16", "Mill Lane", "patients see an error on the booking page")])
    ours, db = {"10.0.1.20": "booking app", "10.0.2.15": "text messages", "10.0.3.9": "database"}, "10.0.3.9"
    (out / "hosts.json").write_text(json.dumps(ours, indent=2) + "\n")
    lines = []
    for m in range(-12, 32):                                                      # minutes from 09:00
        start = 1791190800 + m * 60
        for source, ok in (("10.0.1.20", True), ("10.0.2.15", m < -2)):
            lines.append(f"2 123456789012 eni-0a1b2c {source} {db} {r.randint(32768, 60999)} 5432 6 {r.randint(3, 40)} {r.randint(180, 9000)} {start} {start + 59} {'ACCEPT' if ok else 'REJECT'} OK")
        if r.random() < .7:
            lines.append(f"2 123456789012 eni-0a1b2c {r.choice(['203.0.113', '198.51.100'])}.{r.randint(2, 250)} 10.0.1.20 {r.randint(32768, 60999)} {r.choice([22, 23, 3389, 8080])} 6 1 40 {start} {start + 59} REJECT OK")
    (out / "flow.log").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    from make_week import blank
    two(); three(); four(); five(); six()
    for n in range(2, 7):
        if (START / f"session-{n:02d}/solution.py").exists():
            blank(START / f"session-{n:02d}")
