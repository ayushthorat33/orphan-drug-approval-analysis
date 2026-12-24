# Methods

## Estimating the chance of approval

Let *t* = 0 be the designation date. For each designation we record the time to first approval, or to the data cutoff (23 Dec 2026) if there is none. The reported figure is the **cumulative incidence of approval**: the estimated share approved within *t* years.

A designation can end in three ways: approved, withdrawn or revoked, or still open. A withdrawn designation cannot later be approved, so withdrawal is a **competing event**. Standard Kaplan-Meier would censor it, which assumes it could still succeed, and so overstates the chance of approval.

Every designation's maximum possible follow-up is known (cutoff minus designation date). In that setting the cumulative incidence can be computed by leaving competing events in the risk set until their potential censoring time (Fine & Gray, 1999), then applying the usual product-limit formula. This has a practical benefit: withdrawal *dates*, which FDA shows only after 12 Aug 2013, are not needed.

Horizons are reported only where at least one designation has been followed that long. Charts stop when fewer than 50 have.

## Adjusted comparison

A Cox model on the same risk sets (equivalent to a Fine-Gray model here) includes cancer, drug type and era, with standard errors clustered by drug name. Reference: non-cancer, small molecule / other, 2000-2009.

- Antibody or protein: 1.41 (95% CI 1.19–1.66)
- Cell or gene therapy: 0.53 (95% CI 0.35–0.80)
- Cancer: 1.02 (95% CI 0.87–1.20)

The cancer figure should not be read alone. The cancer and non-cancer curves cross near year 10, so a single ratio averages an early lead and a later deficit. Use the curves.

Designations from 2020 onward show a lower approval rate at the same age (0.58 (95% CI 0.44–0.76)). This project does not establish why. Earlier filing, a different product mix and approvals not yet recorded are all possible.

## Exclusivity calendar

Dates are FDA's own "Exclusivity End Date". `is_last_for_drug` marks the latest running orphan exclusivity for the same generic name. Names are matched after removing case and the four-letter biologic suffix, so combinations and spelling variants count as separate drugs.

## Reference

Fine JP, Gray RJ. A proportional hazards model for the subdistribution of a competing risk. *J Am Stat Assoc* 1999;94:496-509.
