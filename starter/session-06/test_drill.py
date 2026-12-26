import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def booking(number, time="10:00", clinic="Mill Lane"):
    return {"id": f"B-{number}", "clinic": clinic, "time": time, "patient": "P-1"}


def flow(source, target, port, action):
    return f"2 123456789012 eni-1 {source} {target} 49152 {port} 6 3 180 1 2 {action} OK"


class WhatHappened(unittest.TestCase):
    EVENTS = [{"time": t, "who": "x", "what": "y", "from": f} for t, f in (("08:20", "change"), ("08:58", "change"), ("09:00", "change"), ("09:05", "alarm"), ("09:30", "change"))]

    def test_one_list_in_order(self):
        rows = drill.timeline({"alarm": [{"time": "09:15"}], "change": [{"time": "09:00"}, {"time": "09:20"}]})
        self.assertEqual(rows, [{"time": "09:00", "from": "change"}, {"time": "09:15", "from": "alarm"}, {"time": "09:20", "from": "change"}])

    def test_the_newest_change_comes_first(self):
        self.assertEqual([e["time"] for e in drill.suspects(self.EVENTS, "09:06")], ["09:00", "08:58"])

    def test_minutes_for_the_report(self):
        self.assertEqual(drill.times("08:50", "09:10", "10:00"), {"to notice": 20, "to repair": 50, "patients waited": 70})


class Network(unittest.TestCase):
    def test_only_refused_and_only_ours(self):
        lines = [flow("10.0.2.15", "10.0.3.9", 5432, "REJECT")] * 2 + [flow("10.0.1.20", "10.0.3.9", 5432, "ACCEPT"), flow("203.0.113.8", "10.0.1.20", 22, "REJECT")]
        self.assertEqual(drill.blocked(lines), {("10.0.2.15", "10.0.3.9", 5432): 2})


class Bookings(unittest.TestCase):
    def test_lost_ones_come_back_and_live_wins(self):
        moved = booking(1, "15:00")
        r = drill.put_back([moved], [booking(1), booking(2, "11:00")], set())
        self.assertEqual(r["bookings"], [moved, booking(2, "11:00")])
        self.assertEqual(r["returned"], ["B-2"])

    def test_cancelled_ones_stay_away(self):
        self.assertEqual(drill.put_back([], [booking(1)], {"B-1"}), {"bookings": [], "returned": [], "call": []})

    def test_somebody_else_has_the_time_now(self):
        r = drill.put_back([booking(9)], [booking(1), booking(2, clinic="Station View")], set())
        self.assertEqual((r["returned"], r["call"]), (["B-2"], ["B-1"]))


if __name__ == "__main__":
    unittest.main()
