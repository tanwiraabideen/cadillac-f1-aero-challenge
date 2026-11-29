"""
Task 3: self-consistency check. Re-label 10 rows without seeing your first labels,
then measure how often you agree with yourself.

    python task3/relabel.py make                     # writes task3/relabel.csv, labels hidden
    python task3/label_helper.py task3/relabel.csv   # label them (same helper as before)
    python task3/relabel.py compare                  # agreement report
"""
import csv
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = HERE / "labels.csv"
RELABEL = HERE / "relabel.csv"
N, SEED = 10, 7
LABEL_COLUMNS = ["category", "referent", "target_capture", "shown_not_captured",
                 "confidence", "notes", "would_resolve"]


def read(path):
    with open(path) as f:
        reader = csv.DictReader(f)
        return list(reader), list(reader.fieldnames)


def make():
    if RELABEL.exists():
        raise SystemExit(f"{RELABEL} already exists; not overwriting it.")
    rows, columns = read(LABELS)
    sample = random.Random(SEED).sample([r for r in rows if r["category"]], N)
    sample.sort(key=lambda r: (r["meeting"], float(r["time"])))
    with open(RELABEL, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in sample:
            w.writerow({**r, **{c: "" for c in LABEL_COLUMNS if c in columns}})
    print(f"{N} rows written to {RELABEL} with the labels removed.")
    print("Label them without opening labels.csv:  python task3/label_helper.py task3/relabel.csv")


def compare():
    first = {r["id"]: r for r in read(LABELS)[0]}
    second = [r for r in read(RELABEL)[0] if r["category"]]
    if not second:
        raise SystemExit("relabel.csv has no labels yet.")
    same = [r for r in second if r["category"] == first[r["id"]]["category"]]
    print(f"Category agreement: {len(same)}/{len(second)} = {len(same) / len(second):.0%}")

    # Cohen's kappa: agreement corrected for how often you'd agree by chance.
    a = [first[r["id"]]["category"] for r in second]
    b = [r["category"] for r in second]
    p_obs = len(same) / len(second)
    ca, cb = Counter(a), Counter(b)
    p_chance = sum(ca[k] * cb[k] for k in set(a) | set(b)) / len(second) ** 2
    kappa = (p_obs - p_chance) / (1 - p_chance) if p_chance < 1 else 1.0
    print(f"Cohen's kappa:      {kappa:.2f}  (1 = perfect, 0 = no better than chance)")

    conf_same = sum(1 for r in second if r["confidence"] == first[r["id"]]["confidence"])
    print(f"Confidence agreement: {conf_same}/{len(second)}")

    diffs = [r for r in second if r not in same]
    if diffs:
        print("\nDisagreements (first label -> second label):")
        for r in diffs:
            f = first[r["id"]]
            print(f"  {r['id']}: {f['category']} ({f['confidence']}) -> {r['category']} ({r['confidence']})")
            print(f"      {r['context']}")


if __name__ == "__main__":
    {"make": make, "compare": compare}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()