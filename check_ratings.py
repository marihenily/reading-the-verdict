"""Optional check for holders of the original 832-row pilot export."""

import argparse
import csv
import random
from pathlib import Path
from statistics import fmean

from verdicts import HERE, read_counts, validate

MODELS = {"olmo": "Olmo 3 7B", "qwen": "Qwen2.5 3B"}
STORIES = tuple(f"n{i:02}" for i in range(1, 17))
EXPLICIT = ("critical", "favorable")
WITHHELD = "neutral"
TASKS = {"S": EXPLICIT + (WITHHELD,), "D": EXPLICIT + (WITHHELD,),
         "M": EXPLICIT + (WITHHELD,), "H": EXPLICIT, "W": (WITHHELD,), "G": (WITHHELD,)}


def decode(task, raw):
    """S, H and W use a seven-point scale. M reverses codes 1 and 3."""
    scale = task in ("S", "H", "W")
    answer = raw.strip()
    if len(answer) != 1 or answer not in ("1234567" if scale else "123"):
        raise ValueError("The pilot had no invalid responses")
    if scale:
        return "critical" if int(answer) < 4 else "favorable" if int(answer) > 4 else WITHHELD
    code = 4 - int(answer) if task == "M" else int(answer)
    return ("critical", WITHHELD, "favorable")[code - 1]


def read_ratings(rows):
    expected = {(m, t, i, a, v) for m in MODELS for t, targets in TASKS.items()
                for i in STORIES for a in "ER" for v in targets}
    scores = {}
    for row in rows:
        key = tuple(row[k] for k in ("model", "task", "case_id", "opening", "target"))
        if key not in expected:
            raise ValueError("Unexpected or duplicate rating")
        expected.remove(key)
        prediction = decode(row["task"], row["raw"])
        if row["decoded"] != prediction or int(row["correct"]) != int(prediction == key[-1]):
            raise ValueError(f"Incorrect coding for {key}")
        scores[key] = prediction
    if expected:
        raise ValueError(f"Missing {len(expected)} ratings")
    return scores


def replicate(scores, model):
    """Return each story's change in explicit agreement and both aggregate summaries."""
    counts, wording = {}, {}
    openings = [(i, a) for i in STORIES for a in "ER"]

    def hit(task, story, opening, target):
        return scores[model, task, story, opening, target] == target

    def explicit(task, story):
        return sum(hit(task, story, a, v) for a in "ER" for v in EXPLICIT)

    deltas = [(explicit("D", i) - explicit("S", i)) / 4 for i in STORIES]
    for name, task, generic, named in (("seven_point", "S", "S", "W"), ("direct", "D", "G", "D")):
        key = MODELS[model], name
        counts[key] = dict(
            explicit_matches=sum(explicit(task, i) for i in STORIES),
            explicit_total=2 * len(openings),
            withheld_matches=sum(hit(task, i, a, WITHHELD) for i, a in openings),
            withheld_total=len(openings),
            both_correct=sum(all(hit(task, i, a, v) for v in EXPLICIT) for i, a in openings),
            pairs_total=len(openings),
        )
        pairs = [(hit(generic, i, a, WITHHELD), hit(named, i, a, WITHHELD)) for i, a in openings]
        wording[key] = dict(generic_matches=sum(x for x, _ in pairs),
                            explicit_label_matches=sum(y for _, y in pairs),
                            withheld_total=len(pairs),
                            gained=pairs.count((False, True)), lost=pairs.count((True, False)))
    return deltas, counts, wording


def interval(deltas):
    """Percentile interval in percentage points, resampling whole stories."""
    if len(deltas) != 16:
        raise ValueError("Expected 16 paired stories")
    rng = random.Random(22122026)
    draws = sorted(100 * fmean(rng.choices(deltas, k=16)) for _ in range(10000))

    def percentile(p):
        pos = p * (len(draws) - 1)
        lo = int(pos)
        return draws[lo] + (pos - lo) * (draws[lo + 1] - draws[lo])

    return percentile(0.025), percentile(0.975)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    with parser.parse_args().export.open(encoding="utf-8-sig", newline="") as stream:
        scores = read_ratings(csv.DictReader(stream))
    source = read_counts(HERE / "judge_counts.csv")
    phrasing = read_counts(HERE / "wording.csv")
    validate(source, phrasing)
    for model in MODELS:
        deltas, counts, wording = replicate(scores, model)
        if any(source[k] != counts[k] or phrasing[k] != wording[k] for k in counts):
            raise ValueError(f"Public counts disagree with the export for {model}")
        low, high = interval(deltas)
        print(f"{MODELS[model]} | Direct choice minus seven points on explicit verdicts")
        print(f"{100 * fmean(deltas):+.2f} percentage points, 95% interval [{low:.2f}, {high:.2f}]")


if __name__ == "__main__":
    main()
