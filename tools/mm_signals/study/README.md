# Accuracy study for Major Minor Signals (started 29 Dec 2026)

Question of the user: how can the arrows of `Major_Minor_Signals_by_EnthraX_v1.0.txt` become more accurate?

## Data
- NEW = FxPro minute candles Jan 2021 - 2 Oct 2026 (`tools/data/gold_m1_utc.npz`).
- OLD = Dukascopy ticks May 2011 - Jun 2018, public GitHub repository FX-Data / FX-Data-XAUUSD-DS (one branch per year).
  Get it again: add the repository to the session, clone it, then per year `git archive <branch> | tar -xO | ./tick2m1 > d<year>.bin`
  (compile `tick2m1.c` with `gcc -O2`). The .bin files lie next to `lib.py`.
- Prices are MID prices; cost of a trade = spread of the entry minute + 0.07 commission per oz.

## Rules of the study
- Periods 2011-12, 2013-14, 2021, 2022, 2023, 2024-26 are for searching.
- 2015 - Jun 2018 and the user's OANDA candles Oct - Dec 2026 are the FINAL EXAM: opened once, with one finished design.
- Every signal counts, nothing is deleted later. Entry = open of the minute after the signal candle. Stop first in a tie.
- `ml1.py` is not saved: it ranked over the whole test period (look-ahead). `ml2.py` / `model.py` are the honest ones.

## Files
lib.py data, candles, arrows, trade outcomes | feats.py 176 measurements | ic.py, evic.py, tod.py, base.py single measurements and the base table |
chk0 / chk1 / causal = checks (engine = tests/ref.py, outcomes = slow loop, no look-ahead) | ml2.py, impf.py, model.py, use1.py, arr1.py,
shap1.py = machine learning (leave one period out) | rules.py, sig.py = building blocks | simple1, t1 .. t7, g1, split = rule tests | out/ = the printed results.
