"""Rebuild every table and chart from FDA's raw file:  python run_all.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
import clean, classify, analyse, charts  # noqa: E402

for step in (clean, classify, analyse, charts):
    print(f"\n== {step.__name__}")
    step.main()
