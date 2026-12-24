# Checking the labels

Drug type and disease area are assigned by keyword rules (`src/classify.py`). They were checked in two rounds of 50 randomly drawn designations.

| Round | Rules tested | Drug type | Disease area |
|---|---|---|---|
| 1 | Original | 46/50 (92%) | 44/50 (88%) |
| 2 (new rows) | After fixing the errors from round 1 | 48/50 (96%) | 47/50 (94%) |

**Who reviewed:** Claude, an AI model, which also helped write the rules. It assigned labels from the drug name and designation text before seeing the rules' answers. This is not an independent human check, and 50 rows is a small sample: 96% has a 95% interval of roughly 87-99%, and 94% of roughly 84-98%.

`round1_before_fixes.csv` is kept as a record. Scoring it now gives a higher figure than the table, because the rules were corrected using it. Round 2 is the fair test.

To repeat with your own labels, run `python validation/make_sample.py`, fill in the blank columns, then run `python validation/score.py validation/round2_blank.csv`.
