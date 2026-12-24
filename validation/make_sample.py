"""Draw the 50 designations to label by hand (fixed seed, so it is repeatable).
Refuses to overwrite a sheet that already exists."""
from pathlib import Path
import pandas as pd
here = Path(__file__).parent
out = here / "label_check.csv"
if out.exists():
    raise SystemExit("label_check.csv already exists; delete it first to start again")
d = pd.read_csv(here.parent / "data/processed/designations.csv", dtype={"id": str}).sort_values("id")
s = d.sample(50, random_state=2026)[["id", "generic_name", "designation"]]
s["my_drug_type"] = ""
s["my_area"] = ""
s.to_csv(out, index=False, encoding="utf-8-sig")
