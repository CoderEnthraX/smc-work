# Test bench for SMC_Fractal_Strategy_by_EnthraX_v1.0.txt (checkpoint, 20 Dec 2026)

(The v2.0 bench is in `sfs2/` - see the section at the end.)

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


# sfs2/ - test bench for SMC_Fractal_Strategy_by_EnthraX_v2.0.txt (20 Dec 2026)

Run from `tools/sfs_test/sfs2/` with python3 (numpy). Uses ../sfs (broker, 4h / 1D candles), ../m3 (Pine executor), ../ob
(Pine -> Python translator), ../of12 (environment). Data: tools/data/gold_m1_utc.npz.

- `sfs2run.py`   runs the v2.0 file's OWN Pine bar by bar (TradingView-style broker) + request.security_lower_tf (intrabars
                 of the 1-2 timeframes below the chart, rebuilt from the 1m base, session-aligned) + strict array indexes.
- `ref2.py`      separate reference for the candles of every timeframe (below the chart = intrabars, at / above = chart bars
                 grouped) and their structure (the SMC indicator file run on them + the sweep check as a timing model).
- `cmp_eng2.py` / `suite_eng2.py`  every engine of the strategy vs ref2 after every chart bar (trend, levels, leg high / low,
                 waiting flag, every event with its swing).
- `indep2.py`    the v2 rules written again in plain Python from the agreed rules (zones, leg, liquidity, retracement,
                 reactions, 2nd CHOCH, entries A-G, stops / targets / ticks, spent rules, one direction / several trades,
                 partial close, break-even, trailing stop, money, time exits, messages).
- `cmp2.py` / `suite2.py`  strategy vs indep2 after every bar: the leg (every field), reactions, waiting orders, open trades,
                 every zone of every timeframe, every strategy.* call, the labels, and at the end every closed trade.
                 `python3 suite2.py part:0/4 out.jsonl` .. `part:3/4` = 4 workers.
- `planted_v2.py` 67 small bugs planted in the Pine (zones, leg, liquidity, retracement, reactions, orders, money, engine);
                 `planted2_v2.py [name]` tries the missed ones again on other periods / charts.
- `live_v2.py`   drawing on every bar (bar_index = last_bar_index): 500-object limit, nothing auto-deleted, table filled.
- `fcchk2.py`    force close / Friday close moments.  `rates2.py` (+ rates2_list.sh) how often it trades (NOT a profit test).
- `trace.py`     every trade of a run with its reaction text.  `after_runs.py` / `after.sh` the last checks, 4 at a time.

Results (final file): suite_eng2 13 runs 0 differences (2,776 events, 0 orphans); suite2 48 runs 0 differences
(1m / 5m / 15m / 1h / 4h / 1D charts, legs 1m / 5m / 15m / 1h / 4h, every entry / option / money setting; 2,428 trades,
1,702 reactions identical); planted bugs 67: 58 caught (48 in the first pass, 10 more on the re-try runs; entryD = D placed a candle late only
on DA15, where A / G0 trades are open when a 2nd CHOCH comes), 4 cannot change anything (shown by reading the code:
zx_te, bos_renew, rcChk_k2, tgt_lower), 5 not caught: liq_tp_eq / tX_rule / lqT_eq / spent_close_eq change only exactly
equal prices or times; ag_slb needs a session that ends before its daily candle's close time (a holiday early close -
the data has none); live 8 runs (15m / 5m / 1h / 4h / 1D / 1m leg 15m, all entries, break-even / partial / trailing, 15m 2021-26 = 135,890
bars, 1,853 trades), drawing every bar: max 53 lines / 326 labels / 106 boxes, 0 auto-deleted, 0 errors; force close 2 runs (15m 02:10 IST + Friday 15:50 NY; 1m leg 15m 03:00 IST): 2,248 force moments, 0 missed.
Found by the bench: the reference dropped a candle still open at the data end (fixed in ref2); Pine-only 1m events on a
1m chart with a 1h leg (the Pine now skips timeframes below kB); a suite entry missing its leg setting (renamed + the real
case added); min R had only been tried with the R-multiple target (can never bind) - runs with Structure / Whichever added.
TradingView-only point found by reading: `x != y` with na is false in Pine v6 but true in Python -> the liquidity recompute
test is written `na(LG.lqS) or LG.SB != LG.lqS or ...` (without it TradingView would never recompute the liquidity).

Trade counts (`rates2.py`, defaults unless named, NOT a profit test; trades a month): 15m 10.0 (2021-26), 5m 8.7 (2025-26),
1h 2.0, 4h 0.6, 1D 0.1, 1m leg 15m 9.6, 1m leg 5m 9.0, 5m leg 15m 10.7, 15m leg 1h 2.0 (2021-26), 1m leg Chart 0.
WITHOUT the lower-timeframe candles (`IBL=0`): 15m chart 0 trades, 5m chart 0 trades - a leg's reactions need CHOCHs of the
timeframes below it. TradingView gives request.security_lower_tf only for about the last 100,000 intrabars (15m chart with a
15m leg: 1m candles for about the last 70 trading days) -> for long backtests use a chart 2 steps below the leg (1m chart +
leg 15m, 5m + 1h, 15m + 4h, 1h + 1D): then every timeframe comes from the chart's own candles (table row 'Data').
