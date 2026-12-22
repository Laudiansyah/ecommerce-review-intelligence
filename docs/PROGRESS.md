## Stage 5 note on labelling conditions

AI labels were produced in an assisted session where the taxonomy and
worked examples had already been discussed, not in a clean-slate chat
with the prompt alone. Accuracy measured in stage 6 should therefore be
read as an upper bound for prompt v1.

Reviews were shuffled before labelling so that each batch held a mix of
ratings. An earlier unshuffled batch returned NEG for all 25 reviews and
all 17 second aspects, which showed the model was inferring sentiment
from batch composition rather than from the text.

Only review_id and review_text were exposed to the model. The rating
column was withheld, since rule 3 requires polarity to come from the
text.