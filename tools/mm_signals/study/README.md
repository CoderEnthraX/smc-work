# Accuracy study for Major Minor Signals (28 - 29 Dec 2026)

Question of the user: how can the arrows of `Major_Minor_Signals_by_EnthraX_v1.0.txt` become more accurate? Any method allowed.
Report page (private, the user's account): https://claude.ai/artifact/FpZ3GCrdxfC83BqXo6dVWg  (source: `final/page/`).
A new indicator version needs the user's WRITTEN OK. Nothing in the product files was changed by this study.

## 1. The result in one table
Gold 15m, June 2005 - 22 Dec 2026, every signal counted, entry = next open, stop first in a tie. R after spread, commission and a swap guess.

| Signal | a year | 1R win | 2R win | 3R win | 1R | 2R | 3R |
|---|---|---|---|---|---|---|---|
| old Minor arrow | 432 | 50.3% | 34.2% | 26.0% | -0.05R | -0.03R | -0.02R |
| old Major arrow | 162 | 49.8% | 33.7% | 25.1% | -0.05R | -0.04R | -0.05R |
| new DOT | 220 | 56.6% | 40.4% | 31.5% | +0.10R | +0.17R | +0.20R |
| new STAR | 34 | 66.9% | 55.4% | 45.8% | +0.30R | +0.61R | +0.75R |

67% of the old Minor and 86% of the old Major arrows are deleted later (= their stop loss), so the arrows left on a chart look far better than
they are. One trade at a time: star 177 trades 66.1% at 1R (longest losing run 4), dot 1,135 trades 55.8% (7).

## 2. The final rule (exact text: `final/separate_program/RULE2.md` sections 1-4 and 7 + `RULE3.md`)
15m candle close. Days and weeks start 17:00 New York (weeks on Sunday). At least 250 closed days before.
- Direction: price now against the close of the 60th, 120th and 250th last closed day: all three up = only buys, all three down = only sells.
- Timing: close in the top 10% (buy) / bottom 10% (sell) of the high-low range of the last 50 candles, first candle of a run, at least 16
  candles after the last signal of that side. Exactly 90% counts -> compare with a tolerance of 1e-9.
- DOT = direction + timing. STAR = dot and, at that candle:
  (a) |ln(price / close 250 days ago)| / (1.2533 x mean |daily ln change| of the last 60 closed days x sqrt(250)) >= 0.8;
  (b) calm: mean true range in % of the close, last 14 closed days / last 250 < 1.0;
  (c) average place in 8 ranges (today so far, yesterday, this week so far, last 10, 20, 50, 100, 200 closed days; each -0.5 .. +0.5) >= 0.37 in the
  direction (= 87%).
- Entry next open, stop = lowest low (highest high) of the last 100 candles, targets 1R / 2R / 3R. Signals are never deleted.
The old sixth fact 'upper 40% of the last 20 days' was dropped: with (c) it changes nothing (`final/red.py`).

## 3. How it was found (honest order)
1. Settings, filters, hours, stops, targets for the old arrows; 176 measurements + trees / linear models: nothing holds in other years.
2. First new rule (trend of 10 - 60 days in a quiet market): 65% on the search years, FIRST EXAM FAILED on hidden years (51.5 / 37.5 / 29.0%).
   `EXAM_PLAN.md`, `RULE.md`, `exam1_result.txt`.
3. Place in the ranges + calm, written down first (`EXAM2_PLAN.md`), SECOND EXAM PASSED on hidden gold prices June 2005 - Apr 2011: 523 signals
   55.4 / 42.5 / 32.8%, small edge (`exam2/`). Slip found later: 'this week' started on Monday 17:00; with Sunday 514 signals 56.2 / 42.7 / 31.7% (`final/wkfix.py`).
4. The yearly move and the agreement of 60 / 120 / 250 days were chosen on 57 OTHER futures markets, then checked on gold (`final/year1.py`, `agree.py`,
   `sells.py`). By then all gold years were known, so the final numbers are a bit too good; only the future is a real new test.

## 4. Checks
- Second program written only from the rule text by a separate agent (`final/separate_program/`): all 5,446 signals June 2005 - Dec 2026 identical (side,
  star, entry, stop, every value), 81 sell stars included; 4 of ~16,000 results differ, only where a price touches a level exactly (`allcmp.py`).
  Its look-ahead test: 88 cuts of the price files, 0 differences.
- Luck test (`shift.py`): signal groups moved to random dates 5,000 times, 2005-11 + 2012-25: star 0 of 5,000 as good at 1R, 2R, 3R; dot 0.00 / 0.46 / 2.88%.
- Only gold's rise? (`ctl.py`) Star clearly better than any candle of the same side and year (+0.16 .. +0.44R at 1R); the dot only a little.
- Two feeds (`feed.py`): OANDA against FxPro Feb - Sep 2026: 65 of 70 signals on the same candle, 70 of 70 within 1 hour, 192 of 195 results equal.
- 22 neighbour settings (`nb3.py`) alike. Star with its own pause counter (`owncnt.py`): 42 a year, 65.6% = no gain, not used.

## 5. Other results
- Periods (`out/fin2_*`, `tfx_*`): star 1R 64% (2005-11), 67% (2012-25), 77% (2022-26); dot 57 / 56 / 61%.
- Other timeframes with their own candles (`wholetf.py`): star 1R 15m 67%, 30m 70%, 1h 72%, 4h 81% (34 / 22 / 13 / 5 a year), dot 57 / 57 / 56 / 57%. 1m / 3m / 5m
  own candles 2022-26: star 57 / 62 / 65%, dot 52 / 54 / 56% -> below 15m show the 15m signals.
- Star phases (stars less than 10 days apart, `whole2.py`): 64, 34 with a plus at 1R; phases of 1-5 stars 8 of 30, longer ones 26 of 34. The place inside a phase
  gives no extra rule (`phase.py`).
- Bad star years 2006, 2008, 2012, 2014, 2016, 2021 (12%). No star in 2026: Jan - Apr too wild, May - Sep no common direction, since Oct year move below 0.8 or
  not calm (`why26.py`). The user's own chart Feb - 22 Dec 2026 (`thisyear.py`): old Minor 53 / 33 / 26%, old Major 54 / 39 / 29%, dots 56 / 37 / 19% = no better.
- Sells: star 81, 61.7%; dots 1,082, 53.1% (+0.05R) = weak. Exits (`trail.py`): fixed targets fine for stars; for dots a trailing stop at the lowest low of 200
  candles made more R but wins only 34-40%.
- Other markets on 15m with the final rule (`omfin.py`): 11 currency pairs star 52.0 / 35.2 / 25.9%, silver 55.8 / 43.4 / 34.5%, nothing after costs = gold only.
- A model trained on 57 other markets as grade (`mgrade.py`), dips (`dips.py`, 50-56% at 1R), the star on 60 / 120 days (`scale.py`): no help.

## 6. Data (not in the repository) and its faults
- XK = gold 15m 2004 - Sep 2025, GitHub BaseMax/XAUUSD-LSTM (`exam2/xkload.py`). No spread: cost = 0.012% of the price (assumption). HOLES: Dec 2010 / Jan 2011
  (hourly rows), Mar 2012, and most of Mar - Sep 2025 (`final/gaps.py`) -> the 21-year run uses it only to Dec 2020.
- NEW = FxPro minutes Jan 2021 - 2 Oct 2026 (`tools/data/gold_m1_utc.npz`), clean. OANDA = the user's CSVs Feb - 22 Dec 2026.
- OLD = Dukascopy ticks May 2011 - Jun 2018, GitHub FX-Data/FX-Data-XAUUSD-DS (one branch per year): `git archive <branch> | tar -xO | ./tick2m1 > d<year>.bin`.
- EJ = gold and currencies, GitHub ejtraderLabs/historical-data (`ejload.py`). Futures of 63 markets: robcarver17/pysystemtrade (`exam2/fut.py`).
- US summer time before 2007 is handled in `lib.py`; the clock was checked against the time zone database (`final/clock.py`).

## 7. Plan (saved for later)
User, 29 Dec 2026: first match the original indicator on all timeframes; then add these findings as OPTIONAL settings (OFF by default) on top of it.
The earlier v2.0 idea below had it the other way round (old arrows as the option) and was not approved.
Same look. Star = five facts, dot = direction + timing, never deleted. Entry / stop / 1R - 3R lines of the last signal. Table with the five facts (yes / no, why no
star) and the real win rate of all signals on the chart. 15m and higher charts use their own candles, smaller charts show the closed 15m signals. Old arrows as an
option (OFF). Light for the Basic plan: one static request.security of the daily values ([1] + lookahead_on: closes 60 / 120 / 250 days ago, mean |ln change| of 60 days,
A14 / A250, highs / lows of 1, 10, 20, 50, 100, 200 days, week so far, number of days) + 50 / 100-candle lookbacks.

## Files
`lib.py` data, candles, arrows, outcomes | `feats.py` 176 measurements | root scripts = search + first exam (`out/`) | `exam2/` = second exam + other markets | `final/` = the
final design (every script says in line 1 what it does; `final/out/` = printed results) | `ml1.py` is not saved (look-ahead).

## 9. Later tests (30 Dec 2026)
`early_swing.py` (signal on the swing candle itself) and `early_trend.py` (rejection candles and arrows with / against the big trend; results `out/f_*.txt`; needs all15.npz = the 15m series of `final/whole.py` without the OANDA part). Arrows with the 60 / 120 / 250 day trend: 52 / 36 / 28%, against 48 / 32 / 24%.
`loose.py` (looser strong rule, results `out/loose_*.txt`; run it beside early_swing.py saved as e.py and all15.npz). See the CLAUDE.md entry "LOOSER STRONG RULE".
