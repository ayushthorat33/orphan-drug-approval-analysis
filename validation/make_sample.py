"""Draw the two 50-row samples used to test the labels (blank, for a new reviewer).

Usage:  python validation/make_sample.py      writes round1_blank.csv, round2_blank.csv
Round 2 excludes every row used in round 1.
"""
from pathlib import Path
import pandas as pd

here = Path(__file__).parent
d = pd.read_csv(here.parent / "data/processed/designations.csv", dtype={"id": str}).sort_values("id")
one = d.sample(50, random_state=2026)
two = d[~d.id.isin(one.id)].sample(50, random_state=2027)
for name, s in [("round1", one), ("round2", two)]:
    s = s[["id", "generic_name", "designation"]].assign(reviewer_drug_type="", reviewer_area="")
    s.to_csv(here / f"{name}_blank.csv", index=False, encoding="utf-8-sig")
