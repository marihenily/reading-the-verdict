"""Recalculate the comparisons in Reading the Verdict from aggregate counts."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMATS = ("seven_point", "direct")


def read_counts(path):
    counts = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            model, task = row.pop("model"), row.pop("format")
            key = model, task
            if not model or task not in FORMATS or key in counts:
                raise ValueError(f"Unknown or repeated model/format key {key}")
            counts[key] = {field: int(value) for field, value in row.items()}
    for model, _ in counts:
        if any((model, task) not in counts for task in FORMATS):
            raise ValueError(f"Missing comparison for {model}")
    if not counts:
        raise ValueError("No observations")
    return counts


def validate(counts, wording):
    """Check that the two summaries can describe the same set of replies."""
    if counts.keys() != wording.keys():
        raise ValueError("The files must cover the same judges and tasks")
    for key, row in counts.items():
        w = wording[key]
        if min(*row.values(), *w.values()) < 0:
            raise ValueError(f"Negative count for {key}")
        # One opening yields two explicit verdicts and one withheld judgment.
        pairs = row["pairs_total"]
        if pairs != 32 or row["explicit_total"] != 2 * pairs:
            raise ValueError(f"Unexpected number of pairs for {key}")
        if row["withheld_total"] != pairs or w["withheld_total"] != pairs:
            raise ValueError(f"Wrong number of withheld replies for {key}")
        both = row["both_correct"]
        one = row["explicit_matches"] - 2 * both
        if one < 0 or one + both > pairs:
            raise ValueError(f"Impossible pair counts for {key}")
        # The original seven-point task used the generic label. The original
        # direct task used the label that explicitly mentioned withholding.
        original = "generic_matches" if key[1] == "seven_point" else "explicit_label_matches"
        if row["withheld_matches"] != w[original]:
            raise ValueError(f"Original wording disagrees across files for {key}")
        before = w["generic_matches"]
        if w["lost"] > before or w["gained"] > pairs - before:
            raise ValueError(f"Impossible transitions for {key}")
        if w["explicit_label_matches"] != before + w["gained"] - w["lost"]:
            raise ValueError(f"Changes in wording do not add up for {key}")


def change(first, second, total):
    """Express a matched-denominator change in percentage points."""
    return 100 * (second - first) / total


def show(label, before, after, total):
    delta = change(before, after, total)
    print(f"  {label} | {before}/{total} to {after}/{total} | {delta:+.1f} pp")


def main():
    counts = read_counts(HERE / "judge_counts.csv")
    wording = read_counts(HERE / "wording.csv")
    validate(counts, wording)

    print("Seven-point rating to direct choice | pp = percentage points")
    for model in sorted({key[0] for key in counts}):
        first, second = (counts[model, task] for task in FORMATS)
        print(model)
        for label, field, total in [
            ("Explicit verdicts", "explicit_matches", "explicit_total"),
            ("Withheld judgments", "withheld_matches", "withheld_total"),
            ("Both verdicts correct", "both_correct", "pairs_total"),
        ]:
            show(label, first[field], second[field], first[total])

    print("\nExploratory | Generic to explicit middle label on withheld replies")
    for (model, task), row in wording.items():
        show(f"{model}, {task.replace('_', ' ')}", row["generic_matches"],
             row["explicit_label_matches"], row["withheld_total"])


if __name__ == "__main__":
    main()
