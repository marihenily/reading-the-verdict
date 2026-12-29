"""Check the optional reader against a complete artificial response grid."""

import unittest
from check_ratings import MODELS, STORIES, TASKS, decode, interval, read_ratings, replicate


def rows():
    for m in MODELS:
        for t, targets in TASKS.items():
            for i in STORIES:
                for a in "ER":
                    for v in targets:
                        raw = "4" if t in "SHW" else "2"
                        yield dict(model=m, task=t, case_id=i, opening=a, target=v,
                                   raw=raw, decoded="neutral", correct=int(v == "neutral"))


class TestArchive(unittest.TestCase):
    def test_artificial_all_middle(self):
        scores = read_ratings(rows())
        self.assertEqual(len(scores), 832)
        deltas, counts, wording = replicate(scores, "olmo")
        self.assertEqual(deltas, [0] * 16)
        self.assertEqual(interval(deltas), (0, 0))
        for key in counts:
            self.assertEqual(counts[key]["explicit_matches"], 0)
            self.assertEqual(counts[key]["withheld_matches"], 32)
            self.assertEqual(wording[key]["gained"], 0)

    def test_modes(self):
        self.assertEqual(decode("M", "3"), "critical")
        self.assertEqual(decode("D", "3"), "favorable")
        self.assertEqual(decode("S", " 4\n"), "neutral")
        self.assertEqual(decode("H", "5"), "favorable")
        for raw in ("", "4", "1.0", "11"):
            with self.assertRaises(ValueError):
                decode("D", raw)

    def test_integrity(self):
        original = list(rows())
        for data in (original[:-1], original + [original[0]],
                     [dict(original[0], correct=1)] + original[1:]):
            with self.assertRaises(ValueError):
                read_ratings(data)

    def test_one_changed_story(self):
        original = list(rows())
        for r in original:
            if (r["model"], r["case_id"], r["task"], r["target"]) == ("olmo", "n03", "D", "critical"):
                r.update(raw="1", decoded="critical", correct=1)
        d, counts, _ = replicate(read_ratings(original), "olmo")
        self.assertEqual(d[2], 0.5)
        self.assertEqual(sum(d), 0.5)
        self.assertEqual(counts["Olmo 3 7B", "direct"]["explicit_matches"], 2)
        self.assertEqual(interval(d), (0.0, 9.375))


if __name__ == "__main__":
    unittest.main()
