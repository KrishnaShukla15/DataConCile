import unittest
from matching import compare, distance


class MatchingTests(unittest.TestCase):
    def test_distance(self):
        self.assertEqual(distance("kitten", "sitting"), 3)

    def test_inclusive_cutoff(self):
        a = ["a" * 50]
        b = ["a" * 33 + "b" * 17]
        self.assertEqual(compare(a, b, 66).iloc[0]["Similarity %"], 66)
        self.assertEqual(compare(a, b, 67).Status.tolist(), ["Left only", "Right only"])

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
        app.selectbox[-1].select("Duplicate key").run()
        self.assertEqual(len(app.dataframe[-1].value), 3)
        app.slider[0].set_value(80).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[2].value, "0")

    def test_review(self):
        from matching import apply_reviews
        data = compare(["abcde", "abcdf"], ["abcdg"], 70)
        with self.assertRaises(ValueError):
            apply_reviews(data, {0: "Accepted", 1: "Accepted"})
        self.assertEqual(apply_reviews(data, {0: "Accepted", 1: "Rejected"}).Status.tolist(),
                         ["Accepted", "Rejected"])

    def test_buttons(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("app.py").run(timeout=30)
        for label, expected in [("Accept", "Accepted"), ("Reject", "Rejected"), ("Undo", "Review suggestion")]:
            next(b for b in app.button if b.label == label).click().run()
            self.assertFalse(app.exception)
            self.assertTrue(app.dataframe[-1].value.Status.str.contains(expected).any())
