# Test bench for SMC_Fractal_Strategy_by_EnthraX_v1.0.txt (checkpoint, 20 Dec 2026)

Copied from the session scratchpad so the work is not lost. Keep the folder layout (scripts import ../m3, ../of12, ../ob).
Run from `tools/sfs_test/sfs/` with python3 (numpy needed). Data: the repo's tools/data/*.npz (gold candles).

- `sfsrun.py`  runs the strategy's OWN Pine (translated by ob/p2p.py, executed by m3/bench.py) with a TradingView-style broker.
- `sdata.py`   4h / 1D chart candles aligned to the 17:00 New York session (like TradingView OANDA).
- `ref.py`     separate model of the HTF sweep check (the SMC indicator file run on each timeframe's candles + the wait rule).
- `cmp_eng.py` / `suite_eng.py`  engines with the sweep check OFF = the SMC indicator file (every level, event, strong mark).
- `cmp_swp.py` / `suite_swp.py`  engines WITH the sweep check = ref.py (per bar: view, waiting flag, events, candles).
- `indep.py`   every strategy rule written again in plain Python (zones, legs, taps, setups R / W, entries A-G, targets,
               cancels, money: risk / floor / pause / daily loss / force close / Friday close / reverse, messages).
- `cmp_ind.py` / `suite_ind.py`  strategy vs indep.py per bar (setup states, labels, every strategy.* call) + the trades.
- `planted.py` 24 small bugs planted in the Pine; each must be caught.  `live.py` drawing on every bar (500-object limit).
- `fcchk.py`   force close / Friday close: every force moment caught once, also when no candle closes at that minute.

Results so far: suite_eng / suite_swp / suite_ind = 0 differences on every run (see the .json / .log files);
force-close checks 0 missed. Still to run at the checkpoint: planted.py, live.py on more settings, final suite after
the tick-rounding change (suite_ind2 / suite_swp2 were running).
