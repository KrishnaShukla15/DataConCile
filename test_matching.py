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
        app = AppTest.from_file("app.py").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ["1", "1", "1", "3"])
        app.selectbox[2].select("Duplicate key").run()
        self.assertEqual(len(app.dataframe[-1].value), 3)
        app.slider[0].set_value(80).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[2].value, "0")
