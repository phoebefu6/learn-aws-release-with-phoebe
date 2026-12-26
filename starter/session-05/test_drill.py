import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
LIMITS = {"many": 4, "tries": 2}


def line(minute, server, what="repair", problem="stuck"):
    return {"minute": minute, "time": "", "server": server, "problem": problem, "what": what}


class Update(unittest.TestCase):
    def test_every_clinic_keeps_servers(self):
        servers = ["a-1", "a-2", "a-3", "b-1", "b-2", "b-3"]
        self.assertEqual(drill.waves(servers, 2), [["a-1", "b-1"], ["a-2", "b-2"], ["a-3", "b-3"]])
        self.assertEqual(drill.waves(servers, 1), [["a-1", "a-2", "b-1", "b-2"], ["a-3", "b-3"]])

    def test_stop_after_too_many_failures(self):
        groups = [["a", "b"], ["c", "d"], ["e"]]
        self.assertEqual(drill.rollout(groups, lambda s: s in "de", 1), {"done": [], "failed": ["a", "b"], "not touched": ["c", "d", "e"]})
        self.assertEqual(drill.rollout(groups, lambda s: s != "a", 1), {"done": ["b", "c", "d", "e"], "failed": ["a"], "not touched": []})


class Repair(unittest.TestCase):
    def test_the_last_minutes(self):
        log = [line(10, "a-1"), line(11, "a-2"), line(20, "a-3")]
        self.assertEqual(drill.recent(log, 20, 10), log[1:])

    def test_a_known_problem_is_repaired_and_others_are_not(self):
        self.assertEqual(drill.decide(line(5, "a-1"), [], LIMITS), "repair")
        self.assertEqual(drill.decide(line(5, "a-1", problem="odd noise"), [], LIMITS), "ask")

    def test_many_servers_mean_another_cause(self):
        log = [line(1, "a-1"), line(2, "b-1"), line(3, "c-1", "wait")]
        self.assertEqual(drill.decide(line(5, "d-1"), log, LIMITS), "ask")
        self.assertEqual(drill.decide(line(30, "d-1"), log, LIMITS), "repair")

    def test_stop_if_it_does_not_help_and_wait_for_the_neighbour(self):
        self.assertEqual(drill.decide(line(50, "a-1"), [line(5, "a-1"), line(25, "a-1")], LIMITS), "ask")
        self.assertEqual(drill.decide(line(90, "a-1"), [line(5, "a-1"), line(25, "a-1")], LIMITS), "repair")
        self.assertEqual(drill.decide(line(9, "a-2"), [line(5, "a-1")], LIMITS), "wait")

    def test_the_whole_night(self):
        night = [{k: v for k, v in line(m, s).items() if k != "what"} for m, s in ((5, "a-1"), (6, "a-2"), (20, "a-2"))]
        self.assertEqual([x["what"] for x in drill.night(night, LIMITS)], ["repair", "wait", "repair"])


if __name__ == "__main__":
    unittest.main()
