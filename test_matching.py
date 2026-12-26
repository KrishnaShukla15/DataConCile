import unittest
from matching import compare, distance


class MatchingTests(unittest.TestCase):
    def test_distance(self):
        self.assertEqual(distance("kitten", "sitting"), 3)

    def test_pairing(self):
        report = compare(["001", "A-1", "abcde"], ["001", "a1", "abcdx"], 75)
        self.assertEqual(report.Status.tolist(), ["Exact", "Normalized", "Review suggestion", "Right only"])

    def test_ambiguous(self):
        r = compare(["", "a", "A"], ["a"])
        self.assertEqual(r.Status.tolist(), ["Missing key"] + ["Duplicate key"] * 3)

    def test_app(self):
        from streamlit.testing.v1 import AppTest
        self.assertFalse(AppTest.from_file("app.py").run(timeout=30).exception)
