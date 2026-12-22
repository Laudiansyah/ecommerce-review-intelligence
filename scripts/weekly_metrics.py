"""
Stage 7/8 - build the weekly topic metrics table and a short summary.

Usage:
    python weekly_metrics.py data/reviews_clean.csv labels/ai_labels_full.csv \
        report/weekly_topic_metrics.csv report/weekly_summary.md

Reads the cleaned reviews and their labels, counts each review once per
(topic, polarity) pair per week, and flags a week when a negative topic more
than doubles its 4-week baseline. Thresholds are the constants below.
"""

import csv
import io
import statistics
import sys
from collections import Counter, defaultdict

MIN_MENTIONS = 3        # ignore topics with fewer mentions in the week
MIN_WEEK_SIZE = 12      # ignore weeks with fewer reviews than this
BASELINE_WEEKS = 4      # how many previous weeks form the baseline
FACTOR = 2.0            # how many times the baseline counts as an anomaly


def load(path):
    raw = open(path, encoding="utf-8-sig", newline="").read()
    head = raw.split("\n", 1)[0]
    delim = ";" if head.count(";") > head.count(",") else ","
    return list(csv.DictReader(io.StringIO(raw), delimiter=delim))


def main(reviews_path, labels_path, out_csv, out_md):
    reviews = load(reviews_path)
    labels = {r["review_id"]: r for r in load(labels_path)}

    week_size = Counter()
    cell = Counter()
    for r in reviews:
        wk = r["review_week"]
        week_size[wk] += 1
        lab = labels.get(r["review_id"])
        if not lab:
            continue
        pairs = set()
        for t, p in (("topic_1", "polarity_1"), ("topic_2", "polarity_2")):
            if (lab.get(t) or "").strip():
                pairs.add((lab[t].strip(), (lab.get(p) or "").strip()))
        for pair in pairs:
            cell[(wk, pair[0], pair[1])] += 1

    weeks = sorted(week_size)
    pos = {w: i for i, w in enumerate(weeks)}
    share = {k: c / week_size[k[0]] for k, c in cell.items()}

    rows, flags = [], []
    for (wk, topic, pol), mentions in sorted(cell.items()):
        s = share[(wk, topic, pol)]
        i = pos[wk]
        prev = [share.get((weeks[j], topic, pol), 0.0)
                for j in range(i - BASELINE_WEEKS, i) if j >= 0]
        base = statistics.mean(prev) if len(prev) == BASELINE_WEEKS else None
        flag = (
            pol == "NEG"
            and mentions >= MIN_MENTIONS
            and week_size[wk] >= MIN_WEEK_SIZE
            and base is not None and base > 0
            and s > FACTOR * base
        )
        rows.append([wk, topic, pol, mentions, week_size[wk],
                     f"{s * 100:.1f}", "" if base is None else f"{base * 100:.1f}",
                     "TRUE" if flag else "FALSE"])
        if flag:
            flags.append((wk, topic, mentions, s, base, s / base))

    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["review_week", "topic", "polarity", "mentions",
                    "reviews_in_week", "share_pct", "baseline_pct", "is_anomaly"])
        w.writerows(rows)

    totals, negs = Counter(), Counter()
    for (wk, topic, pol), c in cell.items():
        totals[topic] += c
        if pol == "NEG":
            negs[topic] += c

    latest = weeks[-1]
    recent = [f for f in flags if f[0] == latest]
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("# Weekly review summary\n\n")
        f.write(f"Latest week: {latest} ({week_size[latest]} reviews)\n\n")
        if recent:
            f.write("## Flagged this week\n\n")
            for wk, topic, m, s, b, x in recent:
                f.write(f"- **{topic}** - {m} complaints, {s*100:.1f}% of the week's "
                        f"reviews, against a 4-week baseline of {b*100:.1f}% ({x:.1f}x)\n")
        else:
            f.write("No topic exceeded its 4-week baseline this week.\n")
        f.write(f"\n## Complaint rate across all {len(reviews)} reviews\n\n")
        f.write("| Topic | Mentions | Negative |\n|---|---:|---:|\n")
        for topic, c in totals.most_common():
            f.write(f"| {topic} | {c} | {negs[topic] / c * 100:.1f}% |\n")
        f.write(f"\nWeeks flagged in total: {len(flags)} of {len(weeks)}.\n")

    print(f"{len(rows)} metric rows, {len(flags)} flagged weeks -> {out_csv}, {out_md}")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
