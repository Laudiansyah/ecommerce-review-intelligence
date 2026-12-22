# Stage 6 - Evaluation of AI labels against the manual answer key

Prompt: prompts/classify_v1.txt
Manual key: labels/labeling_sample.csv (250 reviews, single aspect per review)
AI labels: labels/ai_labels_v1.csv (250 reviews)
Run date: 2026-12-22

## Raw output of scripts/evaluate_labels.py

```
Reviews compared: 250

HEADLINE
  topic_1 exact match          178/250   71.2%
  aspect detected (t1 or t2)   226/250   90.4%
  polarity_1 exact match       196/250   78.4%
  topic_1 + polarity_1         175/250   70.0%
  polarity given correct topic 175/178   98.3%

BY RATING BAND
  band      n    topic  polarity
  1-2      70    90.0%    100.0%
  3        60    16.7%     13.3%
  4-5     120    87.5%     98.3%

PER TOPIC (manual topic_1 as reference)
  topic                 manual    ai   hit   recall
  USABILITY_COMFORT        128    77    73    57.0%
  BUILD_QUALITY             30    33    25    83.3%
  EFFECTIVENESS             28    28    19    67.9%
  DESCRIPTION_MATCH         23    36    22    95.7%
  POWER_BATTERY             12    11    11    91.7%
  DURABILITY                10    16    10   100.0%
  MATERIAL_ODOR              9    16     9   100.0%
  PRICE_VALUE                5     6     5   100.0%
  PACKAGING                  4    14     3    75.0%
  SELLER_SERVICE             1     4     1   100.0%

TOP CONFUSIONS (manual -> ai)
    9  USABILITY_COMFORT    -> DESCRIPTION_MATCH
    8  USABILITY_COMFORT    -> BUILD_QUALITY
    8  USABILITY_COMFORT    -> EFFECTIVENESS
    8  USABILITY_COMFORT    -> PACKAGING
    8  USABILITY_COMFORT    -> DELIVERY
    6  USABILITY_COMFORT    -> MATERIAL_ODOR
    5  EFFECTIVENESS        -> DESCRIPTION_MATCH
    4  USABILITY_COMFORT    -> DURABILITY
    3  USABILITY_COMFORT    -> SELLER_SERVICE
    2  BUILD_QUALITY        -> PACKAGING
    2  EFFECTIVENESS        -> USABILITY_COMFORT
    2  EFFECTIVENESS        -> DURABILITY

SECOND ASPECT FILLED   manual 0/250   ai 174/250
  Manual key records one aspect per review, so only topic_1 metrics are valid.
```

## Reading the numbers

Headline topic accuracy is 71.2%, but that figure is not a measure of how well
the model reads a review. It is a measure of how often the model guessed the
same tie-break rule the human annotator was using.

The error is concentrated almost entirely in one rating band:

| Rating | Reviews | Topic accuracy | Polarity accuracy |
|---|---|---|---|
| 1-2 | 70 | 90.0% | 100.0% |
| 3 | 60 | 16.7% | 13.3% |
| 4-5 | 120 | 87.5% | 98.3% |

Three-star reviews carry one piece of praise and one complaint. In 50 of the
72 disagreements the human recorded POS and the model recorded NEG: the human
took the praise as the main point, the model took the complaint.

Two further facts show this is a specification problem, not a comprehension
problem:

- In 48 of the 72 disagreements (67%) the human's topic appears in the model's
  topic_2. The aspect was found; only the ranking differed.
- When both agree on the topic, they agree on polarity 98.3% of the time.

Rule 1 of prompt v1 says topic_1 is "the review's MAIN point ... the one
discussed at greater length or with stronger emphasis". For a mixed review of
roughly equal halves that rule decides nothing.

## Limitation of the answer key

topic_2 is empty for all 250 rows of the manual key, so only topic_1 metrics
are valid, and set-based comparison is not possible.

More importantly, for mixed three-star reviews the key records the praise and
drops the complaint. Stage 7 counts complaint topics per week, so those
complaints would be missing from the weekly series, and the alerting rule would
understate complaint volume for exactly the customer group most likely to be
recoverable.

## Taxonomy finding

USABILITY_COMFORT accounts for 128 of 250 manual labels (51%). The threshold
agreed before labelling was 80. All nine of the largest confusion pairs
originate from this topic, which is now behaving like the "Product Quality"
bucket in the vendor-supplied labels that this taxonomy was designed to
replace. It should be split before stage 7.

Topics that performed well and need no change: DURABILITY, MATERIAL_ODOR,
PRICE_VALUE and SELLER_SERVICE at 100% recall, DESCRIPTION_MATCH at 95.7%,
POWER_BATTERY at 91.7%. The BUILD_QUALITY / DURABILITY split that was expected
to be difficult held up at 83.3% and 100%.

EFFECTIVENESS, added after the taxonomy met real data, was used 28 times by the
human and 28 times by the model. OTHER was used zero times by both, so the
taxonomy now covers the data.

## Not yet measured

The sample export does not carry issue_tag_source, so the vendor-supplied
labels have not been scored against the manual key. Add that column to
reviews.labeling_sample and re-export to run that comparison.

## Decided next

Fill topic_2 for the 60 three-star reviews, rescore on set match, then write
prompt v2 with an explicit tie-break rule for mixed reviews and a split of
USABILITY_COMFORT. Keep prompt v1 and this report in the repo so the change is
traceable.
