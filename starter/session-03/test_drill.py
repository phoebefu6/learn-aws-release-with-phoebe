import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


class Chances(unittest.TestCase):
    def test_count_each_version(self):
        rows = [{"version": v, "result": r} for v, r in (("old", "ok"), ("old", "failed"), ("new", "ok"), ("old", "ok"))]
        self.assertEqual(drill.count(rows), {"old": (3, 1), "new": (1, 0)})

    def test_chance_to_see_a_failure(self):
        self.assertAlmostEqual(drill.chance(1, 0.05, 1), 0.05)
        self.assertAlmostEqual(drill.chance(2, 0.5, 1), 0.75)
        self.assertAlmostEqual(drill.chance(2, 0.5, 2), 0.25)

    def test_how_many_bookings_are_enough(self):
        self.assertEqual(drill.enough(0.05, 1), 59)
        self.assertGreater(drill.enough(0.05, 3), 100)

    def test_how_long_to_wait(self):
        self.assertEqual(drill.minutes(60, 120, 0.5), 60)
        self.assertEqual(drill.minutes(59, 120, 0.1), 295)


class Deciding(unittest.TestCase):
    def test_go_back_if_luck_cannot_explain_it(self):
        self.assertEqual(drill.decide((200, 1), (30, 4)), "go back")
        self.assertEqual(drill.decide((200, 0), (80, 6)), "go back")

    def test_wait_if_there_are_too_few(self):
        self.assertEqual(drill.decide((200, 1), (12, 0)), "wait")
        self.assertEqual(drill.decide((200, 1), (1, 1)), "wait")

    def test_continue_with_one_normal_failure(self):
        self.assertEqual(drill.decide((200, 1), (130, 1)), "continue")


if __name__ == "__main__":
    unittest.main()
