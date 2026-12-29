import tempfile
import unittest
from pathlib import Path

from verdicts import HERE, change, read_counts, validate


class TestVerdicts(unittest.TestCase):
    def setUp(self):
        self.counts = read_counts(HERE / "judge_counts.csv")
        self.wording = read_counts(HERE / "wording.csv")

    def test_explicit_verdicts(self):
        validate(self.counts, self.wording)
        self.assertEqual(len(self.counts), 4)
        for model, start, end, delta in [
            ("Olmo 3 7B", 36, 53, 26.5625), ("Qwen2.5 3B", 64, 64, 0)
        ]:
            first = self.counts[model, "seven_point"]
            second = self.counts[model, "direct"]
            self.assertEqual((first["explicit_matches"], second["explicit_matches"]),
                             (start, end))
            self.assertEqual(change(start, end, first["explicit_total"]), delta)

    def test_different_denominators(self):
        olmo = self.counts["Olmo 3 7B", "seven_point"]
        qwen = self.counts["Qwen2.5 3B", "seven_point"]
        self.assertEqual(olmo["explicit_matches"] + olmo["withheld_matches"], 68)
        self.assertEqual(qwen["explicit_matches"] + qwen["withheld_matches"], 70)
        self.assertEqual(olmo["both_correct"], 5)
        self.assertEqual(self.counts["Olmo 3 7B", "direct"]["both_correct"], 22)

    def test_impossible_pairs(self):
        self.counts["Olmo 3 7B", "seven_point"]["both_correct"] = 19
        with self.assertRaises(ValueError):
            validate(self.counts, self.wording)

    def test_follow_up_must_match_original_counts(self):
        self.counts["Qwen2.5 3B", "direct"]["withheld_matches"] = 23
        with self.assertRaises(ValueError):
            validate(self.counts, self.wording)

    def test_gains_and_losses(self):
        self.wording["Qwen2.5 3B", "direct"]["gained"] = 6
        with self.assertRaises(ValueError):
            validate(self.counts, self.wording)

    def test_repeated_or_incomplete_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            test = Path(folder) / "counts.csv"
            for n in (1, 2):
                test.write_text("model,format,n\n" + "A,direct,1\n" * n,
                                encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_counts(test)


if __name__ == "__main__":
    unittest.main()
