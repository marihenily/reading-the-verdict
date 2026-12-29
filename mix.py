"""Reweight existing matches. No new replies or model calls are needed."""

import argparse
from dataclasses import dataclass
from fractions import Fraction

from verdicts import HERE, read_counts, validate

QUESTIONS = {"seven_point": "Seven-point rating", "direct": "Direct choice"}


@dataclass(frozen=True)
class Rates:
    explicit: Fraction
    withheld: Fraction

    @classmethod
    def from_row(cls, row):
        return cls(Fraction(row["explicit_matches"], row["explicit_total"]),
                   Fraction(row["withheld_matches"], row["withheld_total"]))

    def at(self, share):
        """Expected fraction of matches when 'share' of replies give no verdict."""
        if not 0 <= share <= 1:
            raise ValueError("The share must lie between zero and one")
        return (1 - share) * self.explicit + share * self.withheld


def crossover(olmo, qwen):
    """Solve (1 - p) * explicit_gap + p * withheld_gap = 0 exactly."""
    explicit_gap = olmo.explicit - qwen.explicit
    withheld_gap = olmo.withheld - qwen.withheld
    if explicit_gap == withheld_gap:
        return None  # The lines are either parallel or identical.
    p = explicit_gap / (explicit_gap - withheld_gap)
    return p if 0 <= p <= 1 else None


def percent(n):
    return f"{float(n):.2%}"


def user_share(text):
    try:
        share = Fraction(text) / 100
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError("Enter a percentage such as 40 or 12.5")
    if not 0 <= share <= 1:
        raise argparse.ArgumentTypeError("Enter a percentage from 0 to 100")
    return share


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--withheld", type=user_share, default=Fraction(2, 5),
                        metavar="PERCENT", help="share without a verdict (default 40)")
    args = parser.parse_args()
    counts = read_counts(HERE / "judge_counts.csv")
    validate(counts, read_counts(HERE / "wording.csv"))
    print("Within each group the models keep their observed match rates.")
    for key, label in QUESTIONS.items():
        rows = [counts[model, key] for model in ("Olmo 3 7B", "Qwen2.5 3B")]
        olmo, qwen = map(Rates.from_row, rows)
        n = rows[0]["withheld_total"]
        observed = Fraction(n, n + rows[0]["explicit_total"])
        tie = crossover(olmo, qwen)
        print(f"\n{label}")
        print(f"{'Weight':<13} {'No verdict':>12} {'Olmo':>10} {'Qwen':>10}")
        for name, p in [("Pilot", observed), ("Equal rates", tie), ("Your choice", args.withheld)]:
            if p is not None:
                print(f"{name:<13} {percent(p):>12} {percent(olmo.at(p)):>10} {percent(qwen.at(p)):>10}")
        if tie is not None:
            print(f"The two rates coincide at exactly {tie} of the weight.")
        else:
            print("There is no unique crossing.")
    print("\nOnly the pilot row uses the original mix of 64 explicit and 32 withheld replies.")


if __name__ == "__main__":
    main()
