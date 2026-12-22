# Stage 7 - Weekly topic metrics

Source: 1,665 cleaned reviews, 111 weeks, 2024-11-04 to 2026-12-14.
Labels: labels/ai_labels_full.csv (see scripts/label_reviews.py for method).
Query: sql/07_weekly_metrics.sql
Full series: report/weekly_topic_metrics.csv

## Topic mix across the whole table

A review is counted once per topic, in either aspect slot. Percentages are of
all 1,665 reviews, so they sum to more than 100%: most reviews mention two
aspects.

| Topic | Reviews | Share | Negative |
|---|---:|---:|---:|
| USABILITY_COMFORT | 990 | 59.5% | 1.8% |
| EFFECTIVENESS | 399 | 24.0% | 2.5% |
| BUILD_QUALITY | 264 | 15.9% | 30.3% |
| DESCRIPTION_MATCH | 237 | 14.2% | 25.7% |
| DELIVERY | 196 | 11.8% | 56.1% |
| PACKAGING | 191 | 11.5% | 44.0% |
| SELLER_SERVICE | 185 | 11.1% | 35.1% |
| PRICE_VALUE | 181 | 10.9% | 6.1% |
| DURABILITY | 82 | 4.9% | 47.6% |
| MATERIAL_ODOR | 51 | 3.1% | 100.0% |
| POWER_BATTERY | 37 | 2.2% | 62.2% |

Two things stand out. The topics customers raise most often are the ones they
are happy with, while the topics that are almost always complaints are rare:
MATERIAL_ODOR is negative in 100% of its mentions but appears in only 3% of
reviews, and DELIVERY is negative in 56% of its 196 mentions. A dashboard
built on volume alone would show odour as a non-issue; a dashboard built on
complaint rate puts it first. Both views are needed.

Note also that these proportions come from the full table, not from the
250-review evaluation sample. That sample deliberately over-sampled low
ratings and is not representative of topic frequency.

## Anomaly rule

A week is flagged when all of the following hold:

1. polarity is NEG
2. at least 3 mentions of that topic in the week
3. at least 12 reviews in the week
4. a full 4-week baseline exists
5. the week's share is more than twice the mean share of the previous 4 weeks

Conditions 2 and 3 exist because review volume per week is small: without
them, a single complaint in a quiet week would raise an alert. The rule is
deliberately one line of arithmetic rather than a statistical model, so that
the reason for any alert can be explained to a non-technical reader in one
sentence.

## Weeks flagged: 21 of 111

| Week | Topic | Mentions | Share | Baseline | Factor |
|---|---|---:|---:|---:|---:|
| 2024-12-02 | BUILD_QUALITY | 3 | 18.8% | 3.6% | 5.2x |
| 2024-12-09 | SELLER_SERVICE | 3 | 18.8% | 2.6% | 7.2x |
| 2025-01-27 | DESCRIPTION_MATCH | 3 | 15.8% | 1.9% | 8.3x |
| 2025-03-03 | SELLER_SERVICE | 3 | 16.7% | 5.8% | 2.9x |
| 2025-09-15 | BUILD_QUALITY | 3 | 18.8% | 6.3% | 3.0x |
| 2025-10-13 | MATERIAL_ODOR | 3 | 12.5% | 2.8% | 4.5x |
| 2025-11-03 | PACKAGING | 3 | 23.1% | 1.0% | 23.1x |
| 2025-11-10 | DELIVERY | 3 | 13.6% | 6.0% | 2.3x |
| 2025-12-01 | MATERIAL_ODOR | 3 | 17.6% | 2.3% | 7.7x |
| 2025-12-15 | DELIVERY | 4 | 13.3% | 3.8% | 3.5x |
| 2025-12-29 | MATERIAL_ODOR | 3 | 12.0% | 5.2% | 2.3x |
| 2026-01-05 | SELLER_SERVICE | 3 | 18.8% | 4.0% | 4.7x |
| 2026-01-26 | BUILD_QUALITY | 3 | 15.8% | 2.6% | 6.1x |
| 2026-02-09 | BUILD_QUALITY | 4 | 19.0% | 3.9% | 4.9x |
| 2026-06-15 | DELIVERY | 4 | 25.0% | 1.7% | 14.7x |
| 2026-07-13 | DESCRIPTION_MATCH | 3 | 17.6% | 1.6% | 11.0x |
| 2026-08-03 | DELIVERY | 3 | 16.7% | 4.5% | 3.7x |
| 2026-08-03 | PACKAGING | 3 | 16.7% | 7.2% | 2.3x |
| 2026-10-12 | DELIVERY | 3 | 20.0% | 7.9% | 2.5x |
| 2026-11-23 | PACKAGING | 4 | 16.0% | 7.7% | 2.1x |
| 2026-12-14 | DELIVERY | 3 | 8.6% | 4.0% | 2.1x |

Roughly one flag every five weeks, which is a workable alert volume for a
person to review by hand. DELIVERY accounts for 6 of the 21 flags and clusters
around Q4 in both years, consistent with peak-season courier load. PACKAGING
and BUILD_QUALITY follow with 3 and 4.

## Limitations

- Weekly volume is small: a flagged week typically rests on 3 or 4 mentions.
  The rule finds candidates worth a human look, not proof of a problem.
- Labels for the full table come from a phrase-rule labeller distilled from
  the LLM labels, not from the LLM itself. Accuracy outside the 250-review
  evaluation sample has not been measured.
- Review date, not purchase date, drives the weekly bucket. A delivery
  complaint lands in the week the customer wrote, up to several weeks after
  the order.
