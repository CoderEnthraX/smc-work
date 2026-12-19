# SMC OrderFlow settings study (Dec 2026) - scripts saved mid-study

Goal (user): best settings of SMC_OrderFlow_by_EnthraX_v1.0 per chart (1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M) and combined.

Pipeline (paths in the scripts point to the session scratchpad /tmp/claude-0/s/.../scratchpad - fix the paths:
deps/ = copies of scratchpad sof/ (sofrun, p_*.pine, build.py, indep.py), of12/ofrun.py, m3/bench.py (bench_m3.py ->
put back as m3/bench.py), ob/p2p.py (needs tools/ea/pine2py.py)):
1. record.py - runs the indicator's OWN Pine (sofrun + test rewrites) and stores per candle: order-flow fires (15 bits per
   side), fOk, HTF trend, ATR, and EVERY candidate setup (side, points as bit flags via weights 1,2,4..256, type, tier, grade,
   HTF-PB window flag). recordx.py = same for 1h / 4h / D / W / M (m3x/bench.py: session-aligned candles 17:00 NY,
   D/W/M timeframe flags, lower-tf candles grouped to the requested size).
2. replay.py / fast.py - the indicator's signal rule rebuilt from the records for ANY scoring setting.
   CHECKED: replay = the indicator's own signals 9/9 (1m / 5m / 15m x defaults / all tiers lower min / A only + early);
   fast.Book.sig = replay 25/25 random settings.
3. outcome.py - trade result on the 1m path (entry = signal close, stop beyond the signal candle + buffer, stop first,
   300-candle cut = mark to market), costs = FxPro spread at entry + 0.14/oz. = a naive loop 3000/3000.
4. pool.py / lift.py / model.py - every candidate as a feature row; lift per item in 2021-23 vs 2024-26; ridge +
   LightGBM fit on 2021-23, tested on 2024-26.
5. search.py - random search + hill climb on 2021-23 (t-score), reports 2024-26. runall.py / runx.py = recordings.

FINDINGS SO FAR (15m fully, 1h / 4h / D / W / M defaults only; 1m / 5m recordings were still running):
- 15m defaults: 600 signals (0.4 a day), -0.15R per signal after costs at every target, both halves negative.
- Costs dominate: median stop 2.04 (signal candle + 1.0 buffer), costs 0.18R a trade. BEFORE costs the whole 15m pool of
  setups is about 0R; bigger buffers only lose less (buffer 3: -0.07R).
- Items with a small lift in BOTH halves: HTF bias, HTF zone, HTF agrees, strong leg, HTF PB, swing sweep. Worse in both:
  no supply / demand, absorption, day/week/month sweep, strong delta (slightly).
- Linear model top picks: 2021-23 +0.02..+0.05R -> 2024-26 -0.05..-0.12R (overfit). LightGBM with everything: 2024-26
  top 1-2% only +0.02..+0.05R = the ceiling on 15m is tiny.
- 1h defaults 173 signals (30/yr) about +0.03R at 2R (mixed years); 4h 21 signals; 1D 1; 1W / 1M 0 (min 15 too high).
NEXT: finish 1m (60_base_2023 lost to an out-of-memory kill - rerun runall.py with Pool(2)), run search.py per chart
(minA ~150 for 1m-15m, ~60 1h, ~25 4h, small for D/W/M = not provable), combined portfolio of the per-chart picks, noise
check, report page. Never promise profit; say clearly when a result is likely luck.

15m SEARCH RESULT (6 structure variants x ~2,700 settings, chosen on 2021-23 only; search_900_*.pkl has every setting):
top 10 by 2021-23: 2021-23 avg +0.12..+1.05R -> 2024-26 -0.11..+0.44R (big drop = selection luck). Held best in 2024-26:
base, London-close kill zone (10-12 NY), 3R, buffer 3: A 662 tr +0.42R, B 797 tr +0.29R (1 a day); lv38 3R buffer 3 no kill
zone: A +0.69 B +0.20 (0.5 a day); lv62 NY 4R: B +0.44 on 117 trades only. Common: buffer 3 (wide stop), 3-4R. NOT yet checked
with noise / neighbours; 16,000 settings tried -> some of this is luck.

## CHECKPOINT 19 Dec 2026 (session limit ~96%)
- research.py (per chart: item usefulness with vs without in both halves; best points per item with ALL
  items ON by coordinate descent on 2021-23, then the 2024-26 check) -> results/research_<cs>.txt.
  Done: 1h (3600), 4h (14400), D (86400). 15m / 5m were still running (rerun: `python3 research.py 900 150`,
  `python3 research.py 300 300`).
- FINDING so far: the descent picks look great on 2021-23 (1h 2R: +0.59R, 55% win) but 2024-26 falls to
  +0.14R (2R) / about 0R (3R, 4R) = overfitting. 1h items useful in BOTH halves: delta divergence, MFI /
  RSI divergence, effort vs result (rare), HTF bias, chart FVG, strong leg, CONT type, main tier.
  Harmful in both: chart OB point, equal highs/lows sweep, deep point, PB type, HTF PB type, inner tier,
  no supply / demand (at buffer 1).
- atr.py = stop = entry -/+ k x ATR14 (mode E) or candle + k x ATR (mode C), k 0.5-5, R 1-4, on the
  indicator defaults / every setup / research best -> results/atr_<cs>.txt (run per chart after research).

## FINISHED 19 Dec 2026 (all charts 1m .. 1D; 1W / 1M have 0 signals)
- results/final.txt = the answer (also the 'FINAL ANSWER' sheet of SMC_OrderFlow_Settings_Study.xlsx, built by mkxlsx.py).
- robust.py (bootstrap range, +-1 neighbours, SIMPLE = default points + only min score / trigger), combo.py + mkcombo.py
  (charts together), swap.py (swap estimate 4% / 1% a year).
- Verdict: 1m / 5m / 15m no edge; 1h SIMPLE (min 14, trigger 5, 2R, buffer 3) +0.16 / +0.26R (after swap +0.10 / +0.19),
  147 trades; 4h about 0 after swap; 1D negative after swap. Tuned points = overfitting (2024-26 falls to ~0).
