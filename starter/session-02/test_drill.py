import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def event(step, package="aaaa", result="", release="R-1"):
    return {"time": "", "release": release, "step": step, "package": package, "result": result}


GOOD = [event("build"), event("test", result="passed"), event("approve"), event("live")]


def why(*events):
    return drill.problems({e["step"]: e for e in events})


class Package(unittest.TestCase):
    def test_the_order_of_the_files_does_not_matter(self):
        a = drill.fingerprint({"app.py": "one", "text.py": "two"})
        self.assertEqual(a, drill.fingerprint({"text.py": "two", "app.py": "one"}))
        self.assertEqual(len(a), 8)
        self.assertNotEqual(a, drill.fingerprint({"app.py": "two", "text.py": "one"}))

    def test_what_is_different(self):
        self.assertEqual(drill.difference({"a": "1", "b": "1", "c": "1"}, {"b": "2", "c": "1", "d": "1"}),
                         {"only_a": ["a"], "only_b": ["d"], "changed": ["b"]})


class Release(unittest.TestCase):
    def test_the_last_step_counts_until_it_is_live(self):
        events = [event("test", "aaaa", "failed"), event("test", "bbbb", "passed"), event("live", "bbbb"), event("test", "cccc", "passed"), event("test", "dddd", release="R-2")]
        steps = drill.history(events, "R-1")
        self.assertEqual(steps["test"]["package"], "bbbb")
        self.assertEqual(set(steps), {"test", "live"})

    def test_everything_in_order(self):
        self.assertEqual(why(*GOOD), [])

    def test_another_package_is_live(self):
        self.assertEqual(why(*GOOD[:3], event("live", "bbbb")), ["tested another package", "approved another package"])

    def test_missing_or_failed_steps(self):
        self.assertEqual(why(event("live")), ["not tested", "not approved"])
        self.assertEqual(why(event("test", result="failed"), event("approve"), event("live")), ["tests failed"])

    def test_review_shows_only_problems(self):
        bad = [event("test", result="passed", release="R-2"), event("live", release="R-2"), event("build", release="R-3")]
        self.assertEqual(drill.review(GOOD + bad), {"R-2": ["not approved"]})


if __name__ == "__main__":
    unittest.main()
