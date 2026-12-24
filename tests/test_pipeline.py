"""Checks on the data and method. Run:  python -m pytest"""
import sys
from pathlib import Path
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analyse import OUT, curve, prepare  # noqa: E402
from clean import CUTOFF, ROOT  # noqa: E402

D = pd.read_csv(ROOT / "data/processed/designations.csv", dtype={"id": str},
                parse_dates=["designated", "first_approved"])


def test_one_row_per_designation():
    assert D.id.is_unique and len(D) == 7929


def test_close_to_fda_published_counts():
    """FDA staff reported 6,340 designations and 882 approved to end-2022
    (Fermaglich & Miller 2023, doi:10.1186/s13023-023-02790-7)."""
    end = pd.Timestamp("2022-12-31")
    n = (D.designated <= end).sum()
    a = ((D.designated <= end) & (D.first_approved <= end)).sum()
    assert n == pytest.approx(6340, rel=.01) and a == pytest.approx(882, rel=.02)


def test_curve_matches_hand_calculation():
    d, t = prepare(), 10
    alive = 1.0
    for u in sorted(d.years[(d.event == 1) & (d.years <= t)].unique()):
        alive *= 1 - ((d.years == u) & (d.event == 1)).sum() / (d.years >= u).sum()
    s = curve(d).survival_function_
    assert s.loc[s.index.asof(t)].iloc[0] == pytest.approx(alive, abs=1e-9)


def test_calendar_is_future_only():
    c = pd.read_csv(OUT / "exclusivity_calendar.csv", parse_dates=["exclusivity_end"])
    assert (c.exclusivity_end > CUTOFF).all()
