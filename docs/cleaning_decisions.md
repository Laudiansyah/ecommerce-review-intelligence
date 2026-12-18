\# Cleaning Decisions



Source table: `reviews.reviews\_raw` (1,897 rows)

Output table: `reviews.reviews\_clean` (1,665 rows)

Extraction date assumed: 2026-12-18



\## Data quality findings



| Check | Result |

|---|---|

| Duplicate review\_id | 0 |

| Duplicate review\_text | 0 |

| Missing values in key fields | 0 |

| Personal names in the data | None (customers are coded, e.g. CUST-00585) |

| Reviews dated before their order | 0 |

| Reviews dated in the future | 232 (12.2%) |



\## Decisions



\*\*1. Excluded 232 reviews dated after 2026-12-18.\*\*

A review cannot exist after the data was extracted. These rows would

distort any weekly trend, so they are excluded. They remain available

in `reviews\_raw` if the assumption is ever revisited.



\*\*2. Kept the raw table untouched.\*\*

Cleaning is done with CREATE TABLE AS SELECT, so every transformation

is reproducible from the original CSV in `data/raw/`.



\*\*3. Renamed the pre-existing label columns to `\*\_source`.\*\*

`sentiment`, `primary\_aspect` and `issue\_tag` came with the dataset.

They are treated as an existing system's output, to be evaluated

against a manually labelled gold set in stages 4-6, not as ground truth.



\*\*4. Added two derived columns.\*\*

`review\_week` (Monday of the review week) for weekly metrics, and

`rating\_bucket` (Negative 1-2 / Neutral 3 / Positive 4-5) as a

rating-based sentiment proxy, kept separate from `sentiment\_source`

so the two can be compared.



\## Result



1,665 reviews from 940 customers across 111 weeks,

6 Nov 2024 to 18 Dec 2026. Average rating 4.386.

127 reviews (7.6%) are 1-2 stars.

