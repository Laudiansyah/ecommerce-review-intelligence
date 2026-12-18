# E-Commerce Review Intelligence

Turning 1,897 Indonesian marketplace reviews into weekly, topic-level
signals that a seller can act on.

## Problem

Sellers on Shopee, Tokopedia, and TikTok Shop receive hundreds of reviews
per month. Star ratings alone do not say what went wrong, and reading
every review does not scale. This project builds a repeatable pipeline
that classifies each review into a complaint or praise topic, tracks
those topics weekly, and flags unusual spikes.

## Data

| Property | Value |
|---|---|
| Rows | 1,897 reviews |
| Period | Nov 2024 - Mar 2027 |
| Marketplaces | Shopee, Tokopedia, TikTok Shop |
| Products | 20 fitness products across 7 categories |
| Language | Bahasa Indonesia, informal, with slang |

This is a synthetic dataset created for portfolio purposes. It contains
no real customer data: reviewers are represented by anonymous IDs only,
and no names, emails, or phone numbers appear in any field. Some review
dates fall in the future, which is an artifact of how the data was
generated.

## Pipeline

| Stage | What it does | Status |
|---|---|---|
| 0 | Data profiling | Done |
| 1 | Repository setup | Done |
| 2 | Load to BigQuery | Not started |
| 3 | SQL cleaning | Not started |
| 4 | Manual topic labeling | Not started |
| 5 | LLM classification | Not started |
| 6 | Accuracy evaluation | Not started |
| 7 | Weekly metrics | Not started |
| 8 | Automated report | Not started |
| 9 | Case study write-up | Not started |

## Stack

BigQuery (SQL), Python, LLM API, GitHub Actions

## Limitations

To be filled in as the project develops.