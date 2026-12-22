# Case study: measuring an LLM classifier instead of trusting it

## The problem

A marketplace seller of home fitness equipment collects a few hundred reviews
a month across Shopee, Tokopedia and TikTok Shop. Star ratings tell them how
customers feel but not what about, and nobody reads 1,665 reviews looking for
a pattern. The question worth answering is narrower: which complaint is rising
this week, and is the rise large enough to be worth someone's attention?

The dataset arrived with its own `sentiment`, `primary_aspect` and `issue_tag`
columns. That looked like the problem was already solved, until I counted:
1,393 of 1,897 reviews sat in a single bucket called "Product Quality". A
label that covers three quarters of the data cannot drive a decision. I
renamed those columns to `*_source` and treated them as an existing system to
be measured against, not as truth.

## Method

**Cleaning.** 232 reviews carried dates after the extraction date, so I
excluded them and wrote down why. 1,665 remained. The raw table is never
modified; every transformation is a `CREATE TABLE AS SELECT`, so the pipeline
rebuilds from the CSV.

**Taxonomy.** I read reviews until categories emerged, rather than importing a
generic aspect list, and ended with eleven topics plus `OTHER`, with polarity
in its own column so that "sturdy material" and "material broke" share a topic.

**Answer key.** I drew 250 reviews stratified by rating and labelled them by
hand, before running any model. At the true negative rate of 7.6% a
proportional sample would have held about 19 negative reviews, too few to test
complaint detection, so low ratings were deliberately over-sampled. The
consequence is written into the documentation: that sample measures accuracy,
never topic frequency.

Labelling surfaced a gap. Reviews saying the product worked — "betis yang
biasanya kaku tiap pagi sekarang jauh lebih enteng" — had no home in the
eleven topics. Rather than force them into `OTHER`, I added `EFFECTIVENESS`.
It ended up used 28 times by me and 28 times by the model, and `OTHER` was
never used by either.

**Classification.** A fixed prompt, applied in batches, output constrained to
pipe-delimited rows so the result drops straight into a spreadsheet.

## A measurement bug, found before the measurement

The first batch came back with `NEG` on all 25 reviews and on all 17 second
aspects. The file was still sorted by rating from the labelling session, so
that batch was entirely 1-2 star reviews. Twenty-five negative reviews in a
row and the model stopped judging each one on its own text.

I shuffled the reviews so every batch held a mix of ratings and ran it again.
The same prompt then returned a balanced spread of positive and negative, with
several reviews negative on the main point and positive on the second. The
model had not changed; the batch composition had been doing the work.

I also withheld the rating column from the model, since the prompt's own rule
3 requires polarity to come from the text.

## Results

| Measure | Result |
|---|---|
| Topic accuracy, strict | 71.2% |
| Aspect found in either slot | 90.4% |
| Polarity accuracy | 78.4% |
| Polarity when the topic agrees | 98.3% |

Broken down by rating, the 71.2% turns out to be an average over two different
situations:

| Rating | Reviews | Topic accuracy |
|---|---:|---:|
| 1-2 | 70 | 90.0% |
| 3 | 60 | 16.7% |
| 4-5 | 120 | 87.5% |

Three-star reviews carry one piece of praise and one complaint. In 50 of the
72 disagreements I had recorded `POS` and the model `NEG`: I took the praise
as the main point, the model took the complaint. And in 48 of those 72, my
topic was sitting in the model's second slot.

So the model was reading the reviews correctly. What it could not do was guess
a tie-break rule that existed only in my head. Rule 1 of the prompt said
`topic_1` is "the main point ... the one discussed at greater length or with
stronger emphasis", which decides nothing for a review made of two equal
halves.

That reframes the result. 71.2% is not a measure of comprehension; it is a
measure of how often the model guessed my convention. The number to improve is
not the model's but the specification's.

## What the evaluation revealed about my own work

Two findings pointed back at me rather than at the model.

`USABILITY_COMFORT` carried 128 of my 250 labels, 51% of the sample, against a
threshold of 80 that I had set before labelling precisely to catch this. I had
rebuilt the "Product Quality" bucket I set out to replace, under a different
name. All nine of the largest confusion pairs start there.

And `topic_2` is empty across all 250 rows of my key. For three-star reviews I
recorded the praise and dropped the complaint, which means the key is not just
incomplete but biased in a specific direction.

Neither of these is visible from the accuracy number alone. Both came out of
the confusion analysis.

## Validation

Accuracy is measured against 250 reviews labelled before any model ran, by a
different process, with the model never seeing those labels. When the model
labels were produced, only `review_id` and `review_text` were exposed; the
rating column was withheld so that polarity could not be inferred from it.

The labels were produced in a session where the taxonomy and worked examples
had already been discussed, not in a clean-slate run with the prompt alone.
The accuracy figures should be read as an upper bound for prompt v1, and the
repository says so.

## Weekly signal

Each review is counted once per topic per week. A week is flagged when a
negative topic has at least three mentions, the week has at least twelve
reviews, and the share is more than twice the mean of the previous four weeks.
The volume thresholds exist because weekly counts are small; without them one
complaint in a quiet week raises an alert.

That rule flags 21 weeks out of 111, about one every five weeks, which a
person can actually read. `DELIVERY` accounts for 6 of the 21 and clusters
around the fourth quarter of both years.

The rule is one line of arithmetic on purpose. An alert nobody can explain is
an alert nobody acts on.

## Limitations

- A flagged week usually rests on three or four mentions. The rule finds
  candidates, not conclusions.
- Full-table labels come from a phrase-rule labeller distilled from the LLM
  labels, not from the LLM itself. It agrees with them on 95.6% of aspect
  presence, but its accuracy outside the 250-review sample is unmeasured.
- The weekly bucket uses review date, not order date, so a delivery complaint
  can land weeks after the shipment it describes.
- The vendor's own `issue_tag_source` has still not been scored against the
  key; the sample export did not carry the column.

## What I would do next

Write prompt v2 with an explicit tie-break rule for mixed reviews, split
`USABILITY_COMFORT` into at least grip and noise, fill `topic_2` on the sixty
three-star reviews, and re-score. Keeping prompt v1 and this report in the
repository is the point: the improvement should be visible, not just claimed.
