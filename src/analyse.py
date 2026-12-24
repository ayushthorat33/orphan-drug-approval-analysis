"""Step 3. How likely is approval, how long does it take, what expires next?

The key idea
------------
Dividing approvals by designations understates success, because a drug designated
last year has had no time to be approved. We instead estimate the chance of
approval WITHIN t YEARS of designation (the cumulative incidence).

Withdrawn designations can never be approved, so they are a "competing event",
not ordinary censoring. We know exactly how long every designation could have been
followed (to the data cutoff), so the correct handling is simple: a withdrawn
designation stays in the denominator, unapproved, until the cutoff. This also
avoids needing withdrawal dates, which FDA only shows after 12 Aug 2013.
"""
import re
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter
from clean import CUTOFF, ROOT

OUT = ROOT / "results"
YEAR = 365.25
HORIZONS = [5, 10, 15, 20]
ERAS = [(1983, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2026)]


def prepare():
    d = pd.read_csv(ROOT / "data/processed/designations.csv", dtype={"id": str},
                    parse_dates=["designated", "first_approved"])
    d["disease_group"] = d.area.eq("Cancer").map({True: "Cancer", False: "Non-cancer"})
    d["era"] = d.designated.dt.year.map(
        lambda y: next(f"{a}-{b}" for a, b in ERAS if a <= y <= b))
    d = d[~d.approved_before_designation].copy()
    end = d.first_approved.fillna(CUTOFF)
    d["years"] = ((end - d.designated).dt.days / YEAR).clip(lower=0.001)
    d["event"] = d.is_approved.astype(int)
    d["follow_up"] = (CUTOFF - d.designated).dt.days / YEAR
    return d


def curve(g):
    return KaplanMeierFitter().fit(g.years, g.event)


def incidence(g, group, label):
    """% approved within each horizon, only where someone was followed that long."""
    km, rows = curve(g), []
    ci = 1 - km.confidence_interval_
    for t in HORIZONS:
        if g.follow_up.max() < t:
            continue
        i = km.survival_function_.index.asof(t)
        rows.append(dict(group=group, label=label, n=len(g), approved=int(g.event.sum()), years=t,
                         pct=100 * (1 - km.survival_function_.loc[i].iloc[0]),
                         low=100 * ci.loc[i].iloc[1], high=100 * ci.loc[i].iloc[0],
                         still_followed=int((g.follow_up >= t).sum())))
    return rows


def norm(name):
    """Same drug, same key: drop case and the 4-letter biologic suffix (-cdon)."""
    return re.sub(r"(?<=mab|ept)-[a-z]{4}$", "", str(name).lower().strip())


def calendar():
    a = pd.read_csv(ROOT / "data/processed/approvals.csv", dtype={"id": str},
                    parse_dates=["designated", "approved", "exclusivity_end"])
    a = a[a.exclusivity_end > CUTOFF].copy()
    a["drug"] = a.generic_name.map(norm)
    a["last_orphan_expiry_for_drug"] = a.groupby("drug").exclusivity_end.transform("max")
    a["is_last_for_drug"] = a.exclusivity_end == a.last_orphan_expiry_for_drug
    a["months_left"] = ((a.exclusivity_end - CUTOFF).dt.days / 30.44).round(1)
    cols = ["exclusivity_end", "months_left", "generic_name", "trade_name", "sponsor", "designation",
            "protected_indication", "approved", "is_last_for_drug", "last_orphan_expiry_for_drug", "id"]
    d = pd.read_csv(ROOT / "data/processed/designations.csv", dtype={"id": str})[["id", "drug_type", "area"]]
    return a.sort_values(["exclusivity_end", "drug"])[cols].merge(d, on="id")


def main():
    OUT.mkdir(exist_ok=True)
    d = prepare()
    rows = incidence(d, "All", "All designations")
    for col in ["disease_group", "drug_type", "era", "area"]:
        for label, g in d.groupby(col):
            rows += incidence(g, col, label)
    inc = pd.DataFrame(rows).round(1)
    inc.to_csv(OUT / "approval_chance.csv", index=False)

    # Adjusted comparison. Same drug can hold many designations -> cluster by drug.
    x = pd.DataFrame({
        "years": d.years, "event": d.event, "drug": d.generic_name.map(norm),
        "cancer": (d.disease_group == "Cancer").astype(int),
        "antibody_or_protein": (d.drug_type == "Antibody or protein").astype(int),
        "cell_or_gene": (d.drug_type == "Cell or gene therapy").astype(int),
        "rna_oligo": (d.drug_type == "RNA / oligonucleotide").astype(int),
        **{f"era_{e}": (d.era == e).astype(int) for e in sorted(d.era.unique()) if e != "2000-2009"}})
    cox = CoxPHFitter().fit(x, "years", "event", cluster_col="drug", robust=True)
    s = cox.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]]
    s.columns = ["hazard_ratio", "low", "high", "p"]
    s.round(4).to_csv(OUT / "adjusted_comparison.csv")

    cal = calendar()
    cal.to_csv(OUT / "exclusivity_calendar.csv", index=False)
    print(inc[inc.years.isin([5, 10, 15])].to_string()); print(s.round(3).to_string())
    print("active exclusivities", len(cal), cal.exclusivity_end.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
