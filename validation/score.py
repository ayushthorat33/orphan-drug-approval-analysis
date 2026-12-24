"""Compare your hand labels with the keyword rules:  python validation/score.py"""
from pathlib import Path
import pandas as pd
here = Path(__file__).parent
mine = pd.read_csv(here / "label_check.csv", dtype=str, encoding="utf-8-sig").fillna("")
rules = pd.read_csv(here.parent / "data/processed/designations.csv", dtype=str)[["id", "drug_type", "area"]]
m = mine.merge(rules, on="id")
for a, b in [("my_drug_type", "drug_type"), ("my_area", "area")]:
    done = m[m[a].str.strip() != ""]
    if done.empty:
        print(f"{b}: nothing labelled yet"); continue
    ok = done[a].str.strip().str.lower() == done[b].str.lower()
    print(f"{b}: {ok.sum()}/{len(done)} agree ({100 * ok.mean():.0f}%)")
    for _, r in done[~ok].iterrows():
        print(f"   {r.id}: you said '{r[a]}', rules said '{r[b]}'  | {r.generic_name[:60]}")
