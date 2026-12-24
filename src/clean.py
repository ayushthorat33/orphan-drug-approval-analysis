"""Step 1. Read FDA's export and make two tidy tables.

FDA's "Excel" download is really an HTML table with one row per APPROVAL, so a
designation with three approvals appears three times. We split it into
  designations.csv  one row per designation (the unit of analysis)
  approvals.csv     one row per approval of a designated use
"""
import gzip, re
from pathlib import Path
import lxml.html
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/fda_orphan_designations_2026-12-23.html.gz"
OUT = ROOT / "data/processed"
CUTOFF = pd.Timestamp("2026-12-23")      # last day covered by the export

NAMES = ["generic_name", "trade_name", "designated", "designation", "status",
         "withdrawn", "approval_status", "labeled_indication", "approved",
         "exclusivity_end", "protected_indication", "sponsor", "addr1", "addr2",
         "city", "state", "zip", "country", "id"]


def text(cell):
    return re.sub(r"\s+", " ", cell.text_content().replace("\xa0", " ")).strip()


def load():
    page = lxml.html.fromstring(gzip.open(RAW, "rt", encoding="utf-8").read())
    rows = [[text(c) for c in r.xpath("./td")] for r in page.xpath("//tr")[1:]]
    df = pd.DataFrame(rows, columns=NAMES)
    for c in ["designated", "withdrawn", "approved", "exclusivity_end"]:
        df[c] = pd.to_datetime(df[c].replace("", None), format="%m/%d/%Y")
    return df.drop(columns=["addr1", "addr2", "city", "state", "zip", "approval_status"])


def main():
    df = load()
    approvals = df[df.approved.notna()].sort_values(["id", "approved"])
    des = df.sort_values("approved").drop_duplicates("id")   # earliest approval kept
    des = des.rename(columns={"approved": "first_approved"})
    des["is_withdrawn"] = des.status.str.contains("Withdrawn")
    des["is_approved"] = des.first_approved.notna()
    # A few products were already approved when the designation was granted.
    des["approved_before_designation"] = des.first_approved < des.designated
    des = des.drop(columns=["exclusivity_end", "protected_indication", "labeled_indication"])
    OUT.mkdir(parents=True, exist_ok=True)
    des.sort_values(["designated", "id"]).to_csv(OUT / "designations.csv", index=False)
    approvals.drop(columns=["withdrawn"]).to_csv(OUT / "approvals.csv", index=False)
    print(f"{len(df)} rows -> {len(des)} designations, {len(approvals)} approvals")


if __name__ == "__main__":
    main()
