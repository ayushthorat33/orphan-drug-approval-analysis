# Orphan Drug Approval Analysis

**How often does an FDA orphan designation become an approval, how long does it take, and which orphan exclusivities end next?**

Built from FDA's full public list: 7,929 designations and 1,483 approvals, November 1983 to 23 December 2026.

![Cancer vs non-cancer](charts/1_cancer_vs_other.png)

## Key findings

1. **About 1 in 5 designations is approved within 15 years** (18.5%). Dividing approvals by designations gives 14%, which is too low because recent designations have not had time to succeed.
2. **Approval is slow.** Only 9.6% are approved within 5 years, and 15.8% within 10.
3. **Cancer drugs are quicker, not more successful.** They lead at 5 years (11.3% vs 8.6%), are level at 10, and are slightly behind by 15 (17.2% vs 19.2%).
4. **Antibodies and proteins do best; cell and gene therapies do worst so far.** At 10 years: 21.4% vs 8.8%. The gap remains after adjusting for cancer and era.
5. **468 orphan exclusivity periods are still running, and 80 end in 2027.**

| Approved within | 5 years | 10 years | 15 years |
|---|---|---|---|
| All designations | 9.6% (8.9–10.3) | 15.8% (14.9–16.8) | 18.5% (17.4–19.6) |
| Cancer | 11.3% (10.2–12.6) | 15.8% (14.4–17.4) | 17.2% (15.6–18.9) |
| Non-cancer | 8.6% (7.8–9.4) | 15.8% (14.6–17.0) | 19.2% (17.8–20.6) |
| Antibody or protein | 13.4% (11.8–15.2) | 21.4% (19.3–23.8) | 24.0% (21.7–26.5) |
| Small molecule / other | 9.5% (8.6–10.4) | 15.1% (14.0–16.3) | 17.9% (16.6–19.2) |
| RNA / oligonucleotide | 5.9% (3.2–10.7) | 15.1% (9.8–22.8) | 18.5% (12.1–27.6) |
| Cell or gene therapy | 4.0% (2.8–5.9) | 8.8% (6.5–11.8) | 10.3% (7.6–13.8) |

*Brackets are 95% confidence intervals.*

![Drug type](charts/2_drug_type.png)
![Disease area](charts/3_disease_area.png)

## Exclusivity calendar

US orphan exclusivity normally lasts 7 years from approval and covers one drug for one use. [`results/exclusivity_calendar.csv`](results/exclusivity_calendar.csv) lists every period still running. Some whose last listed orphan exclusivity ends in 2027:

| Ends | Drug | Protected use |
|---|---|---|
| 2027-01-21 | teprotumumab (Tepezza) | Thyroid eye disease |
| 2027-04-15 | mitomycin (Jelmyto) | Low-grade upper tract urothelial cancer |
| 2027-05-06 | capmatinib (Tabrecta) | MET exon 14 non-small cell lung cancer |
| 2027-05-15 | ripretinib (Qinlock) | Gastrointestinal stromal tumour |
| 2027-11-20 | lonafarnib (Zokinvy) | Hutchinson-Gilford progeria and related disorders |
| 2027-12-03 | berotralstat (Orladeyo) | Hereditary angioedema prophylaxis |

![Exclusivity expiry](charts/4_exclusivity_expiry.png)

> **An expiry date here is not a generic launch date.** Patents, new-chemical-entity, biologic and paediatric exclusivity can all block competitors for longer. Check the Orange Book or Purple Book.

## Method in brief

- **Unit:** one designation. FDA's file repeats a designation for each approval, so 8,306 rows become 7,929 designations.
- **Event:** first approval for the designated use, timed from the designation date.
- **Withdrawn designations** stay in the count as "not approved" until the data cutoff. Dropping them would make success look better than it is.
- **Excluded:** 19 designations granted after the product was already approved.
- **Labels:** drug type and disease area come from keyword rules in [`src/classify.py`](src/classify.py), because FDA does not publish them.

**Check against published work:** FDA staff counted 6,340 designations and 882 with an approval to the end of 2022 ([Fermaglich & Miller, 2023](https://doi.org/10.1186/s13023-023-02790-7)). This dataset gives 6,339 and 889 for the same period.

Full details: [`docs/METHODS.md`](docs/METHODS.md)

## Limitations

- An orphan approval is only counted for the **designated use**. A drug may be approved for something else.
- Keyword labels contain errors, and "Small molecule / other" also holds unrecognised peptides and codenames. On 50 randomly drawn designations, the rules agreed with a blind review on 96% of drug types and 94% of disease areas. The reviewer was an AI model (Claude), not a human expert. See [`validation/`](validation/README.md).
- One drug can hold many designations, so designations are not fully independent. The unadjusted confidence intervals are somewhat too narrow.
- Groups differ in many ways not measured here. These results describe patterns, not causes.

## Run it

```bash
pip install -r requirements.txt
python run_all.py          # rebuilds all tables and charts
python -m pytest           # runs the checks
```

```
data/raw/         FDA export, unmodified (compressed)
data/processed/   one table of designations, one of approvals
src/              clean -> classify -> analyse -> charts
results/          approval chances, adjusted comparison, exclusivity calendar
validation/       two 50-row label checks and a scoring script
```

## Data and licence

Data: [FDA Orphan Drug Designations and Approvals](https://www.accessdata.fda.gov/scripts/opdlisting/oopd/), downloaded 24 December 2026. Not endorsed by FDA. Code: MIT licence. Code written with AI assistance (Claude).

**Ayush Thorat**, M.Tech Pharmaceutical Science and Engineering, IIT (ISM) Dhanbad
