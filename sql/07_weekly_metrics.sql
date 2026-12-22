-- Stage 7: weekly topic metrics with a simple anomaly rule.
--
-- Input : reviews.reviews_clean          (1,665 rows, one row per review)
--         reviews.ai_labels_full         (review_id, topic_1, polarity_1,
--                                         topic_2, polarity_2)
-- Output: reviews.weekly_topic_metrics
--
-- A review is counted once per (topic, polarity) pair, even if the same pair
-- appears in both aspect slots.

CREATE OR REPLACE TABLE `review-intelligence-518106.reviews.weekly_topic_metrics` AS

WITH labelled AS (
  SELECT
    c.review_id,
    c.review_week,
    l.topic_1, l.polarity_1,
    l.topic_2, l.polarity_2
  FROM `review-intelligence-518106.reviews.reviews_clean`   AS c
  JOIN `review-intelligence-518106.reviews.ai_labels_full`  AS l
    USING (review_id)
),

-- one row per review per aspect, both slots stacked
unpivoted AS (
  SELECT review_id, review_week, topic_1 AS topic, polarity_1 AS polarity
  FROM labelled
  WHERE topic_1 IS NOT NULL AND topic_1 != ''
  UNION ALL
  SELECT review_id, review_week, topic_2, polarity_2
  FROM labelled
  WHERE topic_2 IS NOT NULL AND topic_2 != ''
),

deduped AS (
  SELECT DISTINCT review_id, review_week, topic, polarity
  FROM unpivoted
),

week_size AS (
  SELECT review_week, COUNT(*) AS reviews_in_week
  FROM `review-intelligence-518106.reviews.reviews_clean`
  GROUP BY review_week
),

weekly AS (
  SELECT
    d.review_week,
    d.topic,
    d.polarity,
    COUNT(*)                                   AS mentions,
    w.reviews_in_week,
    COUNT(*) / w.reviews_in_week               AS share
  FROM deduped AS d
  JOIN week_size AS w USING (review_week)
  GROUP BY d.review_week, d.topic, d.polarity, w.reviews_in_week
),

-- baseline = mean share of the same topic+polarity over the previous 4 weeks
with_baseline AS (
  SELECT
    *,
    AVG(share) OVER (
      PARTITION BY topic, polarity
      ORDER BY review_week
      ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING
    ) AS baseline_share,
    COUNT(*) OVER (
      PARTITION BY topic, polarity
      ORDER BY review_week
      ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING
    ) AS baseline_weeks
  FROM weekly
)

SELECT
  review_week,
  topic,
  polarity,
  mentions,
  reviews_in_week,
  ROUND(share * 100, 1)          AS share_pct,
  ROUND(baseline_share * 100, 1) AS baseline_pct,
  -- Flag a week only when all four conditions hold, so that one or two
  -- reviews in a quiet week cannot raise an alert:
  --   negative sentiment, at least 3 mentions, at least 12 reviews that week,
  --   a full 4-week baseline, and more than double that baseline.
  (
        polarity = 'NEG'
    AND mentions >= 3
    AND reviews_in_week >= 12
    AND baseline_weeks = 4
    AND baseline_share > 0
    AND share > 2 * baseline_share
  ) AS is_anomaly
FROM with_baseline
ORDER BY review_week, topic, polarity;
