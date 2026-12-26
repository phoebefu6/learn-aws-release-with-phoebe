import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
EFFECTS = {"db": {"size": "none", "class": "short stop", "name": "replace"}, "AWS::S3::Bucket": {"name": "replace"}}


def thing(kind="db", keep=False, **properties):
    return {"type": kind, "keep": keep, "set": properties}


class ByHand(unittest.TestCase):
    def test_only_what_the_file_sets(self):
        file = {"a": thing(size=1, name="x"), "b": thing(size=1)}
        self.assertEqual(drill.drift(file, {"a": {"size": 5, "name": "x", "extra": 9}, "b": {"size": 1, "extra": 9}}), {"a": {"size": (1, 5)}})

    def test_something_is_gone(self):
        self.assertEqual(drill.drift({"a": thing(size=1)}, {}), {"a": "gone"})

    def test_what_an_update_would_undo(self):
        file, new = {"a": thing(size=1, name="x")}, {"a": thing(size=2, name="x")}
        self.assertEqual(drill.overwritten({"a": {"size": (1, 5), "name": ("x", "y")}}, file, new), [("a", "size")])
        self.assertEqual(drill.overwritten({"a": "gone"}, file, new), [])


class Change(unittest.TestCase):
    def test_add_remove_and_stay(self):
        self.assertEqual(drill.plan({"a": thing(), "b": thing()}, {"b": thing(), "c": thing()}, EFFECTS), {"a": "remove", "c": "add"})

    def test_the_worst_effect_counts(self):
        file = {"a": thing(size=1, **{"class": "s"}), "b": thing(size=1), "c": thing(odd=1)}
        new = {"a": thing(size=2, **{"class": "m"}), "b": thing(size=2), "c": thing(odd=2)}
        self.assertEqual(drill.plan(file, new, EFFECTS), {"a": "short stop", "b": "none", "c": "replace"})

    def test_data_in_danger(self):
        bucket = "AWS::S3::Bucket"
        file = {"a": thing(bucket), "b": thing(bucket, keep=True), "c": thing("function"), "d": thing(bucket)}
        self.assertEqual(drill.danger({"a": "replace", "b": "remove", "c": "replace", "d": "none", "e": "add"}, file), ["a"])

    def test_the_answer(self):
        self.assertEqual([drill.answer(["a"], [("b", "size")]), drill.answer([], [("b", "size")]), drill.answer([], [])], ["stop", "ask", "go"])


if __name__ == "__main__":
    unittest.main()
