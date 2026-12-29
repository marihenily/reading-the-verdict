import argparse
import unittest
from fractions import Fraction as F

from mix import QUESTIONS, Rates, crossover, user_share
from verdicts import HERE, read_counts


class TestMix(unittest.TestCase):
    def setUp(self):
        counts = read_counts(HERE / "judge_counts.csv")
        self.rates = {
            key: tuple(Rates.from_row(counts[model, key]) for model in ("Olmo 3 7B", "Qwen2.5 3B"))
            for key in QUESTIONS
        }

    def test_pilot_counts(self):
        for task, totals in [("seven_point", [68, 70]), ("direct", [85, 94])]:
            self.assertEqual([x.at(F(1, 3)) * 96 for x in self.rates[task]], totals)

    def test_exact_crossings_and_direction(self):
        for task, p in [("seven_point", F(7, 20)), ("direct", F(11, 15))]:
            olmo, qwen = self.rates[task]
            self.assertEqual(crossover(olmo, qwen), p)
            self.assertEqual(olmo.at(p), qwen.at(p))
            for i in range(101):
                weight = F(i, 100)
                self.assertEqual(olmo.at(weight) > qwen.at(weight), weight > p)
                self.assertEqual(olmo.at(weight) < qwen.at(weight), weight < p)

    def test_forty_percent(self):
        self.assertEqual([x.at(F(2, 5)) for x in self.rates["seven_point"]], [F(59, 80), F(27, 40)])
        self.assertEqual([x.at(F(2, 5)) for x in self.rates["direct"]], [F(287, 320), F(39, 40)])

    def test_bounds_and_decimal_input(self):
        self.assertEqual(user_share("12.5"), F(1, 8))
        for bad in ("-1", "101", "no", "1/0"):
            with self.assertRaises(argparse.ArgumentTypeError):
                user_share(bad)
        for rate in self.rates["direct"]:
            self.assertEqual(rate.at(0), rate.explicit)
            self.assertEqual(rate.at(1), rate.withheld)
            with self.assertRaises(ValueError):
                rate.at(1.01)

    def test_no_unique_crossing(self):
        a = Rates(F(1, 2), F(2, 3))
        self.assertIsNone(crossover(a, a))
        self.assertIsNone(crossover(a, Rates(F(0), F(1, 6))))
        self.assertIsNone(crossover(a, Rates(F(0), F(1, 3))))


if __name__ == "__main__":
    unittest.main()
