"""
Stage 6 - evaluate AI labels against the manual answer key.

Usage:
    python evaluate_labels.py labels/labeling_sample.csv labels/ai_labels_v1.csv

Both files must contain review_id, topic_1, polarity_1, topic_2, polarity_2.
The manual file may carry extra columns (rating, review_text, notes); they are
ignored except for `rating`, which is used only to break accuracy down by
rating band. The delimiter (comma or semicolon) is detected automatically.
"""

import csv
import io
import sys
from collections import Counter, defaultdict


def load(path):
    raw = open(path, encoding="utf-8-sig", newline="").read()
    head = raw.split("\n", 1)[0]
    delim = ";" if head.count(";") > head.count(",") else ","
    return list(csv.DictReader(io.StringIO(raw), delimiter=delim))


def val(row, key):
    return (row.get(key) or "").strip().upper()


def band(row):
    try:
        r = int(float(row.get("rating") or 0))
    except ValueError:
        return "all"
    return "1-2" if r <= 2 else ("3" if r == 3 else "4-5")


def main(manual_path, ai_path):
    manual = load(manual_path)
    ai_rows = {val(r, "review_id"): r for r in load(ai_path)}

    missing = [val(r, "review_id") for r in manual if val(r, "review_id") not in ai_rows]
    if missing:
        sys.exit(f"{len(missing)} review_id(s) missing from AI file, e.g. {missing[:5]}")

    n = len(manual)
    topic_hit = polarity_hit = both_hit = detected = 0
    polarity_given_topic = [0, 0]
    per_topic = defaultdict(lambda: [0, 0])     # manual topic -> [hit, total]
    ai_predicted = Counter()
    confusion = Counter()
    by_band = defaultdict(lambda: [0, 0, 0])    # band -> [topic hit, polarity hit, total]

    for m in manual:
        a = ai_rows[val(m, "review_id")]
        mt1, mp1 = val(m, "topic_1"), val(m, "polarity_1")
        at1, ap1 = val(a, "topic_1"), val(a, "polarity_1")
        at2 = val(a, "topic_2")
        b = band(m)

        per_topic[mt1][1] += 1
        ai_predicted[at1] += 1
        by_band[b][2] += 1

        if mt1 == at1:
            topic_hit += 1
            per_topic[mt1][0] += 1
            by_band[b][0] += 1
            polarity_given_topic[1] += 1
            if mp1 == ap1:
                polarity_given_topic[0] += 1
        else:
            confusion[(mt1, at1)] += 1

        # the manual aspect was found by the model, but ranked second
        if mt1 in (at1, at2):
            detected += 1
        if mp1 == ap1:
            polarity_hit += 1
            by_band[b][1] += 1
        if mt1 == at1 and mp1 == ap1:
            both_hit += 1

    pct = lambda x, t: f"{x / t * 100:5.1f}%" if t else "    n/a"

    print(f"Reviews compared: {n}\n")
    print("HEADLINE")
    print(f"  topic_1 exact match          {topic_hit:3d}/{n}  {pct(topic_hit, n)}")
    print(f"  aspect detected (t1 or t2)   {detected:3d}/{n}  {pct(detected, n)}")
    print(f"  polarity_1 exact match       {polarity_hit:3d}/{n}  {pct(polarity_hit, n)}")
    print(f"  topic_1 + polarity_1         {both_hit:3d}/{n}  {pct(both_hit, n)}")
    c, t = polarity_given_topic
    print(f"  polarity given correct topic {c:3d}/{t}  {pct(c, t)}")

    print("\nBY RATING BAND")
    print(f"  {'band':6s} {'n':>4s} {'topic':>8s} {'polarity':>9s}")
    for b in ("1-2", "3", "4-5", "all"):
        if b in by_band:
            th, ph, tot = by_band[b]
            print(f"  {b:6s} {tot:4d} {pct(th, tot):>8s} {pct(ph, tot):>9s}")

    print("\nPER TOPIC (manual topic_1 as reference)")
    print(f"  {'topic':20s} {'manual':>7s} {'ai':>5s} {'hit':>5s} {'recall':>8s}")
    for tp, (hit, tot) in sorted(per_topic.items(), key=lambda kv: -kv[1][1]):
        print(f"  {tp:20s} {tot:7d} {ai_predicted.get(tp, 0):5d} {hit:5d} {pct(hit, tot):>8s}")

    print("\nTOP CONFUSIONS (manual -> ai)")
    for (mt, at), count in confusion.most_common(12):
        print(f"  {count:3d}  {mt:20s} -> {at}")

    manual_t2 = sum(1 for m in manual if val(m, "topic_2"))
    ai_t2 = sum(1 for m in manual if val(ai_rows[val(m, "review_id")], "topic_2"))
    print(f"\nSECOND ASPECT FILLED   manual {manual_t2}/{n}   ai {ai_t2}/{n}")
    if manual_t2 == 0:
        print("  Manual key records one aspect per review, so only topic_1 metrics are valid.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
