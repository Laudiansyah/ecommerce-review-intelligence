# Project Progress

Last updated: 2026-12-22

## Where things live

| Thing | Location |
|---|---|
| Repo | github.com/laudiansyah/ecommerce-review-intelligence |
| Local clone | Documents/Other/Project Notion/ecommerce-review-intelligence |
| BigQuery project ID | review-intelligence-518106 |
| BigQuery dataset | reviews (US multi-region, sandbox, no billing) |
| Raw table | reviews.reviews_raw (1,897 rows) |
| Clean table | reviews.reviews_clean (1,665 rows) |
| Labelling sample | reviews.labeling_sample (250 rows) |

BigQuery sandbox deletes tables after 60 days (around mid-February 2027). The
pipeline no longer depends on them: `data/clean/reviews_clean.csv` is committed, and
every script reads from it. To rebuild BigQuery, re-upload
`data/raw/customer_reviews.csv` as `reviews_raw` and re-run
`sql/02_create_clean.sql`, then `sql/03_labeling_sample.sql`.

## Stages

| Stage | Status |
|---|---|
| 0. Data profiling | Done |
| 1. GitHub setup | Done |
| 2. BigQuery load | Done |
| 3. SQL cleaning | Done |
| 4. Taxonomy + manual labelling | Done - 250 reviews, 12 topics |
| 5. LLM classification | Done - prompts/classify_v1.txt |
| 6. Evaluation | Done - reports/stage6_evaluation.md |
| 7. Weekly metrics | Done - reports/weekly_metrics.md |
| 8. Scheduled report (GitHub Actions) | Done - runs Mondays 02:00 UTC |
| 9. Portfolio: README, case study, demo video | README and case study done; video outstanding |

## Results

| Measure | Result |
|---|---|
| LLM topic accuracy, strict | 71.2% |
| Aspect found in either slot | 90.4% |
| Polarity when topic agrees | 98.3% |
| Accuracy on 1-2 star | 90.0% |
| Accuracy on 3 star | 16.7% |
| Accuracy on 4-5 star | 87.5% |
| Weeks flagged by the anomaly rule | 21 of 111 |

## Key decisions already made

1. Excluded 232 reviews dated after the 2026-12-18 extraction date.
   See docs/cleaning_decisions.md.
2. The raw table is never modified. All transformations use
   CREATE TABLE AS SELECT, so the pipeline rebuilds from the CSV.
3. The dataset shipped with sentiment / primary_aspect / issue_tag columns.
   These were renamed to *_source and are treated as an existing system to be
   evaluated against, NOT as ground truth.
4. A 12-topic taxonomy was designed from the review text, with polarity kept
   in a separate column. EFFECTIVENESS was added mid-labelling after reviews
   about results had no home in the first eleven. OTHER was never used.
5. The 250-row sample over-samples low ratings, so topic proportions in it are
   not representative. It measures accuracy only; population proportions come
   from the full table.
6. Reviews are shuffled before batching. An unshuffled batch returned NEG for
   all 25 reviews and all 17 second aspects, because the file was still sorted
   by rating and the model was reading sentiment off batch composition.
7. Only review_id and review_text are exposed to the model. The rating column
   is withheld, since rule 3 requires polarity to come from the text.
8. AI labels were produced in an assisted session where the taxonomy and
   worked examples had already been discussed, not in a clean-slate chat with
   the prompt alone. Stage 6 accuracy is therefore an upper bound for v1.
9. Full-table labels come from a phrase-rule labeller distilled from the LLM
   labels (scripts/label_reviews.py), not from the LLM. It agrees with the LLM
   labels on 95.6% of aspect presence. Running the LLM over all 1,665 reviews
   was not worth the cost for a portfolio project.
10. The weekly anomaly rule is deliberately one line of arithmetic, with
    volume floors, so any alert can be explained in a sentence.

## Known gaps, left open on purpose

- topic_2 is empty for all 250 rows of the manual key, so only topic_1 metrics
  are valid and set-based comparison is not possible.
- USABILITY_COMFORT carries 51% of the manual labels against a threshold of 80
  set before labelling. It should be split before the next iteration.
- issue_tag_source has not been scored against the key; the sample export did
  not carry the column.

## If this is picked up again

Prompt v2 is the next piece of work:

1. Add an explicit tie-break rule for mixed reviews, which is the single
   biggest source of disagreement in stage 6.
2. Split USABILITY_COMFORT into at least grip and noise.
3. Fill topic_2 for the 60 three-star reviews, then rescore on set match.
4. Keep prompts/classify_v1.txt in the repo so the change stays visible.
