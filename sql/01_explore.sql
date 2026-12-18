SELECT
  marketplace,
  COUNT(*)                                        AS total_reviews,
  COUNTIF(rating = 5)                             AS bintang_5,
  COUNTIF(rating <= 2)                            AS bintang_1_2,
  ROUND(AVG(rating), 2)                           AS rata_rating
FROM `review-intelligence-518106.reviews.reviews_raw`
GROUP BY marketplace
ORDER BY total_reviews DESC;

SELECT
  COUNTIF(review_date >  DATE '2026-12-18')       AS tanggal_masa_depan,
  COUNTIF(review_date <= DATE '2026-12-18')       AS tanggal_wajar,
  COUNTIF(review_date <  order_date)              AS ulasan_sebelum_pesanan,
  COUNT(*)                                        AS total
FROM `review-intelligence-518106.reviews.reviews_raw`;

SELECT
  issue_tag,
  COUNT(*)                                                   AS jumlah,
  ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)           AS persen
FROM `review-intelligence-518106.reviews.reviews_raw`
GROUP BY issue_tag
ORDER BY jumlah DESC;