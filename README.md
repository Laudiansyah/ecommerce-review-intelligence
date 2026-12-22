# E-commerce Review Intelligence

Turning 1,665 Indonesian marketplace reviews of home fitness equipment into a
weekly signal a team could act on: which complaint is rising, in which week,
and by how much.

The reviews come from Shopee, Tokopedia and TikTok Shop. The dataset shipped
with its own sentiment and aspect columns; this project treats those as an
existing system to be measured, not as ground truth.

## What this repository shows

- A topic taxonomy designed by reading the reviews, not adopted from a list
- 250 reviews labelled by hand as an answer key, before any model was run
- An LLM classifier measured against that key, with the failure analysed
- Weekly topic metrics with a simple, explainable anomaly rule
- A scheduled job that rebuilds the report every Monday

## Headline results

| Measure | Result |
|---|---|
| Reviews after cleaning | 1,665 of 1,897 |
| Manual answer key | 250 reviews, stratified by rating |
| LLM topic accuracy (strict) | 71.2% |
| LLM aspect detection (topic found in either slot) | 90.4% |
| Polarity accuracy when the topic agrees | 98.3% |
| Weeks flagged by the anomaly rule | 21 of 111 |

The strict figure of 71.2% is the honest headline, but it understates what the
model can do. Accuracy was 90.0% on 1-2 star reviews and 87.5% on 4-5 star
reviews, and 16.7% on 3-star reviews. Three-star reviews carry one piece of
praise and one complaint, and prompt v1 never said which of the two counts as
the main point. In 67% of the disagreements the human's topic was sitting in
the model's second slot: the aspect was found, only the ranking differed.

That is a specification failure, not a comprehension failure, and finding it
is the most useful thing the evaluation did. See `reports/stage6_evaluation.md`.

## Pipeline

| Stage | What happens | Where |
|---|---|---|
| 0 | Profile the raw export | `docs/cleaning_decisions.md` |
| 1-2 | Load 1,897 rows to BigQuery | `sql/01_load.sql` |
| 3 | Clean to 1,665 rows | `sql/02_create_clean.sql` |
| 4 | Taxonomy, then 250 reviews labelled by hand | `docs/taxonomy.md`, `labels/labeling_sample.csv` |
| 5 | LLM classification of the same 250 | `prompts/classify_v1.txt`, `labels/ai_labels_v1.csv` |
| 6 | Measure the model against the key | `scripts/evaluate_labels.py`, `reports/stage6_evaluation.md` |
| 7 | Weekly topic metrics and anomaly rule | `sql/07_weekly_metrics.sql`, `reports/weekly_metrics.md` |
| 8 | Scheduled rebuild every Monday | `.github/workflows/weekly-report.yml` |

## Taxonomy

Twelve topics, with polarity kept in a separate column so that "sturdy
material" and "material broke" share a topic and differ only in polarity:

`BUILD_QUALITY` · `DURABILITY` · `DESCRIPTION_MATCH` · `MATERIAL_ODOR` ·
`PACKAGING` · `DELIVERY` · `SELLER_SERVICE` · `PRICE_VALUE` ·
`USABILITY_COMFORT` · `POWER_BATTERY` · `EFFECTIVENESS` · `OTHER`

`EFFECTIVENESS` was added after the taxonomy met real data: reviews saying the
product worked ("betis yang biasanya kaku sekarang jauh lebih enteng") had no
home in the first eleven. It was used 28 times by the human and 28 times by
the model, and `OTHER` was never used by either, so the taxonomy now covers
the data.

The shipped `primary_aspect` column put 1,393 of 1,897 reviews into a single
"Product Quality" bucket. This taxonomy splits that bucket into
`BUILD_QUALITY`, `DURABILITY`, `MATERIAL_ODOR` and `POWER_BATTERY`, which
surfaces complaint types the original scheme hid.

## What the weekly metrics say

| Topic | Share of reviews | Negative |
|---|---:|---:|
| USABILITY_COMFORT | 59.5% | 1.8% |
| EFFECTIVENESS | 24.0% | 2.5% |
| BUILD_QUALITY | 15.9% | 30.3% |
| DESCRIPTION_MATCH | 14.2% | 25.7% |
| DELIVERY | 11.8% | 56.1% |
| PACKAGING | 11.5% | 44.0% |
| SELLER_SERVICE | 11.1% | 35.1% |
| PRICE_VALUE | 10.9% | 6.1% |
| DURABILITY | 4.9% | 47.6% |
| MATERIAL_ODOR | 3.1% | 100.0% |
| POWER_BATTERY | 2.2% | 62.2% |

The topics customers mention most are the ones they are happy with. The
topics that are nearly always complaints are rare: `MATERIAL_ODOR` is negative
in every one of its 51 mentions but appears in only 3% of reviews. Ranking by
volume would bury it; ranking by complaint rate puts it first.

## Reproducing

```bash
python scripts/label_reviews.py   data/clean/reviews_clean.csv labels/ai_labels_full.csv
python scripts/weekly_metrics.py  data/clean/reviews_clean.csv labels/ai_labels_full.csv \
                                  reports/weekly_topic_metrics.csv reports/weekly_summary.md
python scripts/evaluate_labels.py labels/labeling_sample.csv labels/ai_labels_v1.csv
```

No dependencies beyond the Python standard library. The BigQuery versions of
the same logic are in `sql/`.

## Limitations

- The 250-review evaluation sample over-samples low ratings (70 at 1-2 stars,
  60 at 3, 50 at 4, 70 at 5). It measures accuracy only; topic proportions in
  it do not reflect real frequency. Population proportions come from the full
  table.
- `topic_2` is empty throughout the manual key, so only `topic_1` metrics are
  valid and set-based comparison is not possible.
- Labels for the full table come from a phrase-rule labeller distilled from
  the LLM labels (`scripts/label_reviews.py`), not from the LLM itself. It
  agrees with the LLM labels on 95.6% of aspect presence. Its accuracy outside
  the 250-review sample has not been measured.
- A flagged week typically rests on 3 or 4 mentions. The rule surfaces
  candidates for a human to read, not proof of a problem.
- 232 reviews dated after the extraction date were excluded; see
  `docs/cleaning_decisions.md`.
- `USABILITY_COMFORT` carries 51% of the manual labels, well past the 80-label
  threshold set before labelling. It is behaving like the "Product Quality"
  bucket this taxonomy was built to replace, and should be split before the
  next iteration.

## Repository layout

```
data/      cleaned review export
docs/      taxonomy, cleaning decisions, progress notes, case study
labels/    manual answer key and model labels
prompts/   classification prompts, versioned
scripts/   labelling, metrics and evaluation
sql/       BigQuery versions of the same logic
reports/    generated output, refreshed weekly
```
