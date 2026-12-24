"""Compare a reviewer's labels with the keyword rules.

Usage:  python validation/score.py [file.csv]     default: round2_final_rules.csv
"""
import sys
from pathlib import Path
import pandas as pd

here = Path(__file__).parent
path = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "round2_final_rules.csv"
seen = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
rules = pd.read_csv(here.parent / "data/processed/designations.csv", dtype=str)[["id", "drug_type", "area"]]
m = seen.merge(rules, on="id")
for b in ["drug_type", "area"]:
    a = f"reviewer_{b}"
    done = m[m[a].str.strip() != ""]
    if done.empty:
        print(f"{b}: nothing labelled yet")
        continue
    ok = done[a].str.strip().str.lower() == done[b].str.lower()
    print(f"{b}: {ok.sum()}/{len(done)} agree ({100 * ok.mean():.0f}%)")
    for _, r in done[~ok].iterrows():
        print(f"   {r.id}: reviewer '{r[a]}', rules '{r[b]}'  | {r.generic_name[:50]} | {r.designation[:60]}")
