CREATE OR REPLACE TABLE `review-intelligence-518106.reviews.reviews_clean` AS
SELECT
  review_id,
  order_id,
  customer_id,
  product_id,
  TRIM(product_name)                               AS product_name,
  product_category,
  marketplace,
  order_date,
  review_date,
  DATE_TRUNC(review_date, WEEK(MONDAY))            AS review_week,
  days_to_review,
  rating,
  CASE
    WHEN rating <= 2 THEN 'Negative'
    WHEN rating  = 3 THEN 'Neutral'
    ELSE 'Positive'
  END                                              AS rating_bucket,
  sentiment                                        AS sentiment_source,
  primary_aspect                                   AS primary_aspect_source,
  issue_tag                                        AS issue_tag_source,
  TRIM(review_title)                               AS review_title,
  TRIM(review_text)                                AS review_text,
  review_word_count,
  media_type,
  helpful_votes,
  seller_responded,
  response_time_minutes
FROM `review-intelligence-518106.reviews.reviews_raw`
WHERE review_date <= DATE '2026-12-18'
  AND review_date >= order_date
  AND TRIM(review_text) != '';

SELECT
  COUNT(*)                        AS baris,
  COUNT(DISTINCT customer_id)     AS pelanggan,
  COUNT(DISTINCT review_week)     AS jumlah_minggu,
  MIN(review_date)                AS ulasan_pertama,
  MAX(review_date)                AS ulasan_terakhir,
  ROUND(AVG(rating), 3)           AS rata_rating,
  COUNTIF(rating <= 2)            AS ulasan_negatif
FROM `review-intelligence-518106.reviews.reviews_clean`;