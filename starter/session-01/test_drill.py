import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def row(requests, errors):
    return {"requests": requests, "errors": errors, "test": 1}


def high(value):
    return value >= 5


def short(states):
    return "".join("A" if s == "ALARM" else "." for s in states)


class Measuring(unittest.TestCase):
    def test_errors_for_every_100_requests(self):
        self.assertEqual(drill.rate(row(50, 3)), 6)
        self.assertEqual(drill.rate(row(50, 0)), 0)

    def test_too_few_requests_say_nothing(self):
        self.assertIsNone(drill.rate(row(None, None)))
        self.assertIsNone(drill.rate(row(2, 1), least=20))
        self.assertEqual(drill.rate(row(20, 1), least=20), 5)


class Alarm(unittest.TestCase):
    def test_three_of_the_last_five(self):
        self.assertEqual(short(drill.states([9, 0, 9, 0, 9, 0, 0, 0], high, 3, 5)), "....A...")
        self.assertEqual(short(drill.states([9, 9, 9, 0, 9], high, 3, 3)), "..A..")

    def test_nothing_measured_can_be_good_or_bad(self):
        values = [0, None, None, None, 0]
        self.assertEqual(short(drill.states(values, high, 2, 2, "good")), ".....")
        self.assertEqual(short(drill.states(values, high, 2, 2, "bad")), "..AA.")

    def test_one_alarm_from_two(self):
        self.assertEqual(drill.either(["OK", "ALARM", "ALARM", "OK"], ["OK", "OK", "ALARM", "ALARM"]), ["OK", "ALARM", "ALARM", "ALARM"])


class Calling(unittest.TestCase):
    def test_a_call_only_when_the_state_changes(self):
        self.assertEqual(drill.calls(["OK", "ALARM", "ALARM", "OK", "ALARM"]), [1, 4])
        self.assertEqual(drill.calls(["ALARM", "ALARM"]), [0])

    def test_compare_with_what_really_happened(self):
        faults = [("bad release", 10, 20), ("silence", 30, 35)]
        self.assertEqual(drill.judge([5, 12, 15, 20], faults), {"found": {"bad release": 15}, "for_nothing": 2})


if __name__ == "__main__":
    unittest.main()
