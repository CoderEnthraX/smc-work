# SMC Structure Strategy - project memory (read this first)

## The project
- Pine Script v6 strategy for TradingView: **SMC Structure Strategy**, traded on **XAUUSD 1-minute,
  OANDA feed**, executed at **FxPro MT5** through **TheConnector** (webhook). Alternative bridges:
  `metaapi_receiver/` (Cloudflare Worker -> MetaApi, about $0.039/hour = ~$29/month per account, the
  receiver only uses the free "MetaApi API") and the MQL5 VPS guide (`SMC_Strategy_v8.3_MQL5_VPS_GUIDE.pdf`).
- Owner: **Punit** (punit7870@gmail.com). Works from a phone. Wants **simple English, short examples with
  numbers, tables**. Times are **IST** (Asia/Kolkata).
- **DELIVERED (30 Dec 2026): `Major_Minor_Signals_by_EnthraX_v2.0.txt` = a SEPARATE TEST FILE** (user's written OK: all 10 settings, all OFF). **USER'S RULE: any later work on the matching indicator (CONT, anything) starts from
  v1.10, NOT from v2.0.** 65 inputs, short title 'MM v2.0', new section 7: 1 trend signals, 2 only strong ones, 3 their entry / SL / 1R-3R lines, 4 five-check table rows, 5 alert, 6 main trade 1R-3R lines, 7 main trade
  scoreboard, 8 arrow on the open candle, 9 'both touched' text, 10 arrow scoreboard. Rule = study RULE2 / RULE3; charts below 15m show the 15m signals, above 4h none. Built by tools/mm_signals/tests_v2/build_v2.py (details + checks:
  match/NOTES.md end). NOT compiled by TradingView here. NEXT: user tries the settings one by one on gold 15m and reports errors.
- **DELIVERED (30 Dec 2026, night): `Major_Minor_Signals_by_EnthraX_v2.1.txt`** (from v2.0, user's written OK; the separate TEST line; matching work still starts from v1.12; built by tools/mm_signals/tests_v21/build_v21.py; short title 'MM v2.1'). New section 0 with 3 independent switches:
  main system (ON; OFF hides arrows, stars, lines, PDH / PDL, main rows + alerts), trend signals (only the normal ones), strong signals. Trend / strong now come from the CHART'S OWN candles on every timeframe (1m .. 1M; v2.0: 15m signals below 15m). Section 7: + 9 early
  warning (yellow dot: new Minor swing extreme, candle > 1.5 ATR, close in the best 30%, never removed), 10 only with the big trend, 11 arrows only with the big trend. Checks: 17 charts 1m .. 1W = separate rules 0 wrong, all OFF = v2.0 on 9 charts, 16 planted mistakes caught, parser OK.
  NOT compiled by TradingView here; arrows = the v1.10 rule (v1.11 / v1.12 corrections NOT in it, offered). NEXT: user tests v2.1.
- **NEWEST - DELIVERED (31 Dec 2026): `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v2.1.txt`** (= the MARKET STRUCTURE indicator v2.0 + a section SIGNALS at the top; user: 'go ahead'; built by tools/smc_signals/build21.py; 113 inputs; engine untouched, signals OFF = v2.0).
  Rule: main structure trend (last BOS / CHOCH), price pulls back >= 50% of the leg (CHOCH* level .. newest extreme), then the weighted average 14 TURNS with the trend at a candle close = BUY / SELL, one per new extreme, never removed. Grade = checks that agree: chart structure, higher timeframe structure (last closed
  candle, 1m-15m 5m-1h 15m-4h 1h-1D 4h-1W 1D-1M), daily trend (60 / 120 / 250 days). 3/3 big, 2/3 smaller, 1/3 hollow. 7 settings: show (ON), which grades (All), pullback %, stop (behind CHOCH* level / behind the pullback, + 0.1 ATR), entry / SL / 1R-3R lines, table (setup now, checks, results), alerts (Off / signals / + zone).
  Gold test, reached 2R (need 33% before costs), 3/3 against the rest: 15m 38 / 31% (+0.10R, 2.9 a month), 30m 41 / 30 (+0.22R, 1.8), 1h 42 / 26 (+0.25R, 1.0), 4h 39 / 22 (75 signals), 5m 35 / 33 (0R), 3m and 1m lose after costs. HONEST: random entries with the same trend checks do about the same = the gain is the trend
  (mostly buys, gold's rise), the pullback gives the time + a clear stop; no help on 11 currency pairs; 3rd+ BOS of a trend is worse (not built, offered). Checks: own Pine = separate rules on 1m .. 1D (10 runs), OFF = v2.0 54 of 54 runs, ON = the v2.0 part unchanged 5 of 5, 16 of 16 planted mistakes caught, parser OK, order OK, inline 0,
  token estimate at most ~94,100 (limit 100,256). NOT compiled / timed by TradingView here. NEXT: user tests v2.1 (gold 15m / 30m / 1h) + Major Minor v3.0.
- **'MORE METHODS' STUDY (2 Jan 2027, user asked: volume, other methods, combinations; test only, NOT built; tools/smc_signals/study2/)**: gold 5m - 1h, ~60 readings of the signal candle, 13 other triggers instead of the average 14, combinations of up to 4 chosen on other years, machine learning, 11 currency pairs.
  Average 14 removed = worse everywhere (BO 1, 15m -0.02 -> -0.08R); ATR distance removed + no average = much worse; other triggers no clear gain (MACD cross with BO 3 a little better on gold 15m - 1h, not on currencies). VOLUME SURGE (last 5 candles > 1.3 x the 50 before) helps the EARLY Minor arrow (BO 1): 15m 34 -> 36% at 2R, 30m 35 -> 38,
  1h 34 -> 38, better on 11 of 11 currency pairs; adds little when BO 3 + big trend are already used; no reliable help for the pullback signals alone. BEST SIMPLE: Minor arrow BO 3 + only with the big daily trend = 15m 55 / 40 / 32% (+0.18R, 4.4 a month), 30m 58 / 44 / 36 (+0.31, 2.1), 1h 54 / 39 / 32 (+0.17, 0.9), 5m 53 / 37 / 29 (+0.04, 14);
  positive in all 6 year blocks; chosen in all 6 hidden tests; 2+ more conditions = worse on hidden years (+0.126 -> +0.034 -> +0.023R); machine learning +0.06R = worse than that. These are v3.0 settings already (BO 'Best' + old arrows only with the big trend). Arrow + pullback signal the same way within 20 candles + big trend: 57 / 44 / 32%, +0.27R
  but 224 signals in all (lead). HONEST: random entries with the big trend 53 / 38 / 30 (+0.11R) = most of the gain is gold's trend, mostly buys (sells +0.02R); on currencies all lose after costs. PROPOSED v3.1: volume surge mark / filter, trigger choice (average / MACD cross), 'both agree' mark. WAITING for the written OK.
- **VOLUME SURGE TEST DELIVERED (2 Jan 2027, user asked; test only, NOT built): `Volume_Surge_Test_Gold_All_Timeframes.xlsx`** (tools/smc_signals/study2/vol/): last n candles (1-50) against the m before (20-150), limit 1.2x - 5.0x = 255,450 settings x up to 30 signal types x 9 charts 1m .. 4h, each chart its own sheet.
  Early Minor arrows (BO 1), best setting n / m / limit, wins at 2R, R with surge / without: 15m 5 / 20 / 1.2x 37% +0.07 / -0.07 (11.9 a month, 10 of 11 currency pairs), 30m 3 / 69 / 1.5x 39% +0.16 / -0.04 (4.2, 9 of 11), 1h 1 / 134 / 1.2x 38% +0.11 / -0.07 (3.7, 11 of 11) = passed luck test + hidden years; 2h 5 / 20 / 1.4x maybe;
  1m, 3m, 5m less loss but still a loss; 3h, 4h too few signals. Last 1 - 12 candles work, 15+ do not (15m); higher limits = fewer signals, not reliably better. 5m only New York 08:00-12:00 + Major BO 1, 9 / 20 / 1.5x: 64 / 49 / 37%, +0.38R, 344 signals, hidden +0.38 (strongest single result; one of 212 types, pairs not tested on 5m).
  With BO 3 + big trend the surge is NOT proven on any chart (30m 4 / 20 / 1.8x 64 / 53 / 47%, 129 signals = maybe). HONEST: on 15m - 1h most of the gain = volume is high in London / New York hours (same-hour comparison no longer clear). Best rule stays BO 3 + big trend (v3.0 settings 6 Best + 7 ON). WAITING: OK for v3.1.
- **0.5R / 1R / 1.5R / 2R + ONE SETTING FOR ALL CHARTS (2 Jan 2027, user asked; test only, NOT built; study2/vol/ sig4.py, comb9.py, rep.py)**: wins with v3.0 settings 6 Best + 7 ON: 1m 67 / 52 / 42 / 36% (loses), 3m 68 / 52 / 43 / 36 (about -0.02R at 2R), 5m 68 / 53 / 44 / 37 (+0.04),
  15m 68 / 55 / 47 / 40 (+0.18), 30m 72 / 58 / 50 / 44 (+0.31), 1h 71 / 56 / 46 / 40 (+0.18), 2h 74 / 60 / 50 / 43, 3h 69 / 58 / 50 / 43, 4h 77 / 69 / 60 / 46 (65 signals). All arrows: about 67 / 51 / 41 / 34 on every chart. 0.5R is about zero after costs on 15m / 30m / 1h, 2R the best R. One surge setting for all charts = last 6 against 150 before,
  1.2x (hidden parts picked the same, 76% of all settings help), 15m + 30m + 1h better (35 / 37.5 / 39% at 2R), 2h - 4h almost nothing; weaker than Best + big trend, and it does not reliably add to it. One BO for all: 2 or 3 + big trend nearly the same (40% at 2R average).
- **BUY / SELL VOLUME TEST DELIVERED (2 Jan 2027, user asked; test only, NOT built): `Buy_Sell_Volume_Test_Minor_Arrows.xlsx`** (tools/smc_signals/study2/bs/): 19 ways (own surge, aggression, absorption, other side dries up, user's 'own average up + other average down', group absorption, divergence, flip, climax, trapped traders ...),
  3 estimates of the split, n 1-50, m 10-200, 15 limits = 3.7 million settings on 1m - 4h + 1,179 combinations; chosen on 2011-18 + 2021-26, then tested on gold 2004-11 + 2018-20 (15m - 4h) + 11 pairs. Early Minor arrows (BO 1): own surge, aggression, absorption, climax, 'quiet then volume back' help on the new data too (11 / 11 / 11 / 11 / 10 pairs)
  but alone still about 0R. 'Other side dries up / quiet after the swing' looked great with Best BO + big trend (15m +0.15 / +0.04R) and FAILED on the new data (+0.13 / +0.19R); user's average idea not proven. On top of v3.0 settings 6 + 7 NOTHING and no combination confirmed.
  LEAD: early arrow (BO 1) + big trend + STRONG ARROW CANDLE (volume >= average of the 15 before, close in the outer 1/6 on our side): 15m 71 / 57 / 49 / 44% at 0.5 / 1 / 1.5 / 2R, +0.27R at 2R, 1.8 a month (v3.0 Best + trend 68 / 54 / 47 / 40, +0.16R, 4.4 a month); 30m 73 / 58 / 48 / 43, +0.25R (v3.0 +0.31); 1h +0.16 (101 signals);
  new years alone 15m 48% at 2R, all 60 nearby settings better than the rest; no help on 1m - 5m, pairs still lose; sells weaker. The split by candle shape = where the candle closes. No build asked / approved.
- **NEWEST - DELIVERED (2 Jan 2027): `Major_Minor_Signals_by_EnthraX_v3.1.txt`** (from v3.0, user's written OK; tools/mm_signals/tests_v31/build_v31.py; 104 inputs, short title 'MM v3.1'). New section at the top 'NEW IN v3.1 - ADD-ONS', EVERY add-on OFF at the start (also the follow arrows 1 + 2 of v3.0) = works like v2.2 / the original:
  1 sign STRONG (early arrow BO 1 + big trend + volume >= average of the 15 before + close in the last 16.7%), 2 sign BOTH (Best BO arrow and 50% pullback signal within 20 candles, either order, + big trend; the SMC main structure runs hidden only when ON), 3 sign VOLUME (last 6 against 150, 1.2x; big trend only with add-on 7),
  4 MACD 12 / 26 / 9 cross instead of the average for the old arrows (CHANGES arrows; signs, follow arrows, CONT keep the average), 5 one alert for the signs. Signs never removed, hover = reason + entry / SL / 1R-3R. Test facts: BOTH arrow second 58 / 44 / 33% (231), pullback second 59 / 42 / 32% (214); MACD only helps with Best BO (5m - 1h, big trend 56 / 40 / 32 against 54 / 39 / 31), not with BO 1.
  Checks: all new OFF = v3.0 on 8 charts (history, live, open candle, extras, follow arrows typed ON), signs ON = only new labels; signs, prices, MACD arrows = separate engine on 7 timeframes 0 wrong; 14 of 14 planted mistakes caught; max 148 labels, 0 auto-deleted; parser PARSED OK, order OK. NOT compiled by TradingView here. NEXT: user tests v3.1.
- **SAVED IDEAS - 1, 2, 3, 5 are BUILT in v3.1, see above; still open: 4, SMC 3rd BOS (user's yes, 2 Jan 2027: strong arrow candle added, own on / off; NOT built, no build OK yet; each OFF by default)**: Major Minor v3.1: 1 strong arrow candle, 2 'both agree' mark (arrow + pullback signal within 20 candles + big trend), 3 volume surge mark / filter (last 6 against 150, 1.2x; early arrows 15m - 1h),
  4 5m New York 08:00-12:00 + Major BO 1 + surge 9 / 20 / 1.5x (lead, re-test first), 5 trigger choice average / MACD cross (user 2 Jan 2027: wants it in v3.1 too; waiting for the OK of the full list; all add-ons OFF at the start). SMC file: hide signals after the 3rd BOS. v1.x: CONT limit 30.
- **USER (2 Jan 2027): v3.1 ideas (volume surge, trigger choice, 'both agree') + Best + big trend result = SAVED FOR LATER, do not build or ask again.** Volume surge test used TOTAL tick volume; buy / sell split only as an estimate (close position in the range x volume, last 1 / 5 / 14 candles) in study2/ev.py.
- **BEST SETTINGS PER TIMEFRAME (31 Dec 2026, user: 'make this our own indicator', best value of the 5 settings for each timeframe; test only, NOT built; tools/mm_signals/study/best_settings/)**: gold, 1m / 3m / 5m = May 2011 - Jun 2018 + 2021 - Oct 2026,
  15m .. 1M = 2004 - Oct 2026; ~2,300 combinations per timeframe, chosen on other years than checked (leave one year out); fast engine = v1.12 rules on 6 settings 0 different. RESULT: only the BO distance (iBo) helps, everywhere, both halves: 3 on 1m .. 30m, 2 on 1h .. 4h; Minor 120 /
  Major 360 / average 14 / ATR 14: no other value reliably better on unseen years (1h Minor 20 + average 40 + BO 4 = 44% at 2R, 478 signals = lead only, does not work on 11 currency pairs). Bigger BO on 11 currency pairs 15m: better in 11 of 11. Price: later arrow (15m: BO 1 / 2 / 3 = 6 / 10 / 19 candles after the swing), fewer arrows.
  Wins at 2R now -> best BO -> + only with the big daily trend (closes 60 / 120 / 250 days ago; signals a month, R after spread + commission, no swap): 1m 35 / 35 / 36% (74, -0.15), 3m 34 / 34 / 36% (22, -0.02), 5m 34 / 35 / 37% (13, +0.04), 15m 34 / 36 / 40% (4.5, +0.18), 30m 35 / 37 / 44% (2.1, +0.31),
  1h 34 / 36 / 40% (1.3, +0.18), 2h 36 / 38 / 43% (0.6, +0.29), 3h 35 / 36 / 43% (0.4, +0.28), 4h 34 / 38 / 46% (0.2 = 65 signals, +0.38). 1D: 78 signals in 22 years, 1W 19, 1M 2 = cannot be tested. LIMITS: buys do most of it (gold's rise; sells with the trend 15m 36%, 1h 29%); the trend rule was found on the same gold years.
  PROPOSED: new own indicator v3.0 from v2.2 (BO automatic per timeframe, big trend filter, choice Best / Earlier / Original, CONT limit 30) - WAITING for the written OK.
- **WITH-THE-TREND ARROWS (31 Dec 2026, user asked: BUY while rising, SELL while falling, keep all features; test only, NOT built; tools/mm_signals/study/with_trend/)**: rule tested = newest 360-candle extreme gives the chart trend (new high = up), then a dip / bounce of >= 2 ATR, then the
  average 14 turns back with the trend = arrow; stop = 50-candle low / high (a stop just behind the dip is worse). Gold, wins 1R / 2R / 3R (R at 2R after spread + commission, no swap), only when the big daily trend (60 / 120 / 250 days) agrees: 1m 51 / 35 / 27 (-0.09), 3m 53 / 37 / 29 (+0.04), 5m 52 / 37 / 29 (+0.06),
  15m 53 / 39 / 32 (+0.14, 6.4 a month), 30m 54 / 41 / 32 (+0.20), 1h 57 / 43 / 34 (+0.27, 2 a month), 2h 56 / 40 / 33, 3h 58 / 43 / 37, 4h 54 / 40 / 35. All arrows on 15m 50 / 34 / 27 (+0.01), against the big trend 47 / 28 / 20 (-0.17). HONEST: random entries with the big trend do nearly the same (15m 53 / 38 / 30 +0.09,
  4h random even better) = the gain is the trend (mostly gold's rise), not the arrow. 4h fall from May 2026: SELLs at 4684, 4504, 4480, 4325, 4024, 4146, then BUYs 4402 / 4389 (Aug / Sep), SELLs 4343, 4145 (Sep); the big trend was neutral all that time, so 'only with the big trend' would hide them all. ~20 versions tried.
  PROPOSED inside v3.0: own sign, own switch, bright = big trend agrees, pale = neutral, none against it. WAITING for the written OK.
- **NEWEST - DELIVERED (31 Dec 2026): `Major_Minor_Signals_by_EnthraX_v3.0.txt`** (from v2.2, user's written OK: 'all features add-on, on / off one by one, all OFF = the original'; tools/mm_signals/tests_v30/build_v30.py; 85 inputs, short title 'MM v3.0'). New section 'NEW IN v3.0 - ADD-ONS': 1 follow arrows (ON), 2 also against the big trend = empty
  arrows (ON), 3 their entry / SL / 1R-3R lines, 4 scoreboard row, 5 alert, 6 BO per timeframe Off (original) / Best (3 to 30m, 2 to 4h) / Earlier (2), 7 old arrows only with the big trend (was setting 11 of section 7), 8 main trade not against the big trend; 3 - 8 OFF; + trend 120, dip 2 ATR, SL 50 candles, size, colours. Sections 0 and 7 as in v2.2.
  Only 1 + 2 are ON at the start (my choice, told the user: they add arrows, 6 - 8 change / hide old ones). Main trade test (2021 - Oct 2026, 2R before the stop, against / not against the big trend): 5m 35 / 39%, 15m 34 / 41, 30m 36 / 43, 1h 35 / 41, 2h 32 / 38, 3h 34 / 44, 4h 29 / 41 (few trades from 1h up; almost half go away).
  Checks: all OFF = v2.2 on 9 charts (also with its extras ON, live, open candle), Best / Earlier / add-on 7 = by hand; follow arrows, results, pale / empty, labels = the study's separate code on 10 timeframes x 3 settings (only the first candles differ: no SL before N candles); object limits fine; 14 of 14 planted mistakes caught; parser OK. NOT compiled by TradingView here. NEXT: user tests v3.0.
- **PREVIEW PICTURES of the with-the-trend arrows SENT (31 Dec 2026; scripts study/with_trend/pictures/; 4h + 1m = the user's photos, 15m drawn)**: OANDA 15m candles to 22 Dec 2026 exist in scratchpad indep2/gold_p5.npz (the entry above said 2 Oct = wrong; low 3426.805 = the user's 3426.802; our engine gives the same Major arrows as both photos).
  CORRECTION: the 4h SELL list above used a 120-candle trend, not 360; with 360 the 4h fall gets SELLs only from 29 Oct -> 120 PROPOSED (4h quality the same: with the big trend 54 / 41 / 36%; 15m a little lower 51 / 37 / 30, 1h 56 / 40 / 33). 4h fall Sep - Nov with 120: 8 SELLs = 4 reached 3R, 1 2R, 1 stopped, 2 open on 22 Dec; 2 BUYs lost.
  15m 12 - 20 Nov: 8 of 10 SELLs 3R (a chosen strong fall, not normal). 1m rise 31 Dec: 1 SELL stopped, 3 BUYs (2R, 1R then stopped, stopped), all 3 against the big trend = 'hide against' would remove them -> asked: hollow or hidden. Pictures: filled / half / hollow, orange SELL, lime BUY. v3.0 BUILT, see above.
- **NEWEST TEST LINE - DELIVERED (30 Dec 2026, night): `Major_Minor_Signals_by_EnthraX_v2.2.txt`** (from v2.1, user's written OK; tools/mm_signals/tests_v22/build_v22.py; 72 inputs, short title 'MM v2.2'). New in section 0: 'Strong rule' Strict (default = v2.1) / Medium (calm < 1.2) / Loose (calm < 1.2 + place >= 0.2);
  the label hover says which rule a strong signal passes. Also in it: the v1.11 + v1.12 arrow / order / CONT corrections, CONT limit 30. Checks: 17 charts x 3 levels + 1W = separate rules 0 wrong, extras OFF = v1.12 on 9 charts, main system OFF + Strict = v2.1 on 3 charts, 11 of 11 planted mistakes caught, parser OK. NOT compiled by TradingView here.
- **3h CONT FOUND (30 Dec 2026, 8 pictures of v1.12 on EURUSD)**: 1m, 30m, 1h, 2h, 4h = the original exactly; 3h: original CONT BUY 1.06189 / 1.05929 / 1.06689 = stop 26.0 pips, our limit 25 (a guess) blocked it. True limit is between 26.0 and about 65 pips; 26 .. 50 change no other known EURUSD moment (st32L.py, wk22L.py, h3.py).
  v1.12 file NOT changed: the user types 30 in 'CONT: biggest stop in pips' (section 2). USER (31 Dec 2026 IST): 3h now the same as the original with 30. NO v1.13 only for this; the NEXT v1.x version (when the user asks for new features / changes) must have iCoX default 30.
- **v1.12 FIX 1 (30 Dec 2026, 23:30 IST, same file name; user's photo: 4 TradingView errors at 138:30 / 138:39 / 139:30 / 139:39, 'Cannot call nz with series bool')**: `not nz(avUp[1], true)` -> `not avUp[1]` (same for avDn), also in v1.11 + build21.py. v1.10 / v2.0 / v2.1 do not have it.
  Checks: old = new on every candle (gold 1D, EURUSD 5m / 15m / 1h live), separate rules 0 wrong on 11 charts (1D range of the first 61 candles differs as before), parser OK. RULE: Pine v6 nz() / na() never with a bool (a bool is never na; bool[1] on the first candle = false); tools/ea/pineorder.py now checks it.
  NEXT: user pastes the fixed v1.12 and reports.
- **LOOSER STRONG RULE (30 Dec 2026, user asked; test only, NOT built; study/loose.py)**: strong signals come in groups: empty months 175 of 257 (15m, 2005-2026), 42 of 59 on 1m / 3m / 5m (Dec 2021 - 2 Oct 2026), none in 2026 (calm failed Jan - Mar, no trend May - Aug). (My chat table said 53 of 70: wrong, 11 of those
  months were the 250-day warm-up; 1m average = 33.6 a month.) Wins 1R / 2R / 3R, a month, empty months, 15m: now 67 / 55 / 46, 2.8; calm < 1.2: 65 / 52 / 44, 4.0, 150; calm < 1.2 + place >= 0.2: 63 / 50 / 42, 7.6, 121; any 2 of 3: 60 / 46 / 37, 10.1, 75; all trend signals 58 / 42 / 33, 20.9.
  5m: 65 / 53 / 47 8.4 -> 63 / 52 / 46 13.0 -> 61 / 50 / 44 23.5; 1m: 57 / 43 / 36 33.6 -> 57 / 43 / 36 51.7 -> 55 / 40 / 34 103. Year move < 0.8 does not help (added signals 31% at 2R). ~11 variants tried, limits seen on all data; bad years stay (2016 9%, 2021 6% at 2R). Offered as an optional 'medium' choice in v2.2, waiting for the OK.
- **TREND TEST FOR ARROWS (30 Dec 2026, study/early_trend.py, gold 15m 2005 - Oct 2026, big trend = price against the closes of 60 / 120 / 250 days ago)**: rejection candles: the trend does not help (with 49 / 33 / 25%, all 50 / 34 / 26%). Minor ARROWS: with the trend
  52 / 36 / 28% (+0.06R at 2R, +0.10R at 3R, 91 a year, both halves alike), against 48 / 32 / 24% (-0.08R); 1h with 54 / 38 / 29%; 5m 2022-26 with 53 / 38 / 29%. 10 of 22 years negative at 2R = a small help, no proof. (Corrects my chat answer 'filters did not help'.)
- **SIGNAL ON THE SWING CANDLE ITSELF? (30 Dec 2026, user asked; analysis only, tools/mm_signals/study/early_swing.py, gold FxPro 2021 - Oct 2026, v1.12 arrow rule)**: 15m Minor arrows come 0 candles after the swing 4%, 1-2 27%, 3-5 33%, 6-10 27%,
  more 9% (median 4); the delay does not change the result. New extreme candles: only 7% (Minor) / 4% (Major) are the last one of their swing. Reached 1R / 2R / 3R before costs, 15m Minor: arrow 49 / 33 / 25%; signal on every new extreme
  45 / 31 / 24%; only rejection candles (close in the best 30%, > 1.5 ATR) 51 / 34 / 26%, last one 22%; 5m + 1h the same picture = earlier is possible, better is not. (The script's R values leave out most of the 0.07 commission: use the win rates.)
- **NEWEST - DELIVERED (30 Dec 2026, night): `Major_Minor_Signals_by_EnthraX_v1.12.txt`** (v1.11 + ONE correction, user's written OK; tools/mm_signals/tests22/build22.py): the CONT stop limit of 25 pips is measured from the real entry
  (open of the next candle), not from the close before it; so the weekly CONT of June 2025 (weekend jump) is there, exact. Everything else = v1.11 (gold / BTC identical). Checks OK, NOT compiled by TradingView here. Later matching work
  starts from v1.12. Told the user: CONT is not needed for trading (loses: 23 TP, 203 SL), only for matching. NEXT: user checks EURUSD, the 3h CONT of 30 Dec 21:30 IST and the 1W hover after 24 Nov 2025.
- **DELIVERED (30 Dec 2026, night): `Major_Minor_Signals_by_EnthraX_v1.11.txt`** (from v1.10; built by tools/mm_signals/tests21/build21.py; 57 inputs). From 16 weekly replay pictures: THE REAL CONT RULE = retest of a ROUND
  NUMBER (step of the main trade): candle before closed beyond it, wick within 2.5 pips or through it, closes back on the good side, stop <= 25 pips (guess), 5+ candles after the last trade; no range-half condition, also on 1D / 1W.
  Also: arrow only when the average TURNS, waiting order lives through candle 50 and is checked before the fill, ARM lines always, row 3 'Retest @'. File on the 32 known EURUSD moments 22.5 (v1.10 12.75); rest = 0.1 - 0.4 pip borders.
  Checks all OK (tests21), NOT compiled by TradingView here. Later matching work: see v1.12 (user's rule: never from v2.0). NEXT: user checks EURUSD (all timeframes); v2.0 stays separate. Details: match/NOTES.md (end).
- **v1.10, 8 more EURUSD pictures (30 Dec 2026, evening; analysis only)**: 3h arrow 29 Oct instead of 2 Nov = REAL ARROW RULE FOUND: the 14-candle average must TURN on the signal candle (v1.10: only run that way); 57 gold arrows + EURUSD counts still fit,
  1.3% of all arrows change. CONT entry / SL / TP rule right on 2 new trades, its TRIGGER still not found (6,500 more rules). Proposed: v1.11 from v1.10 = only the arrow fix, WAITING for the written OK. Details: match/NOTES.md (end).
- **v1.10 CHECKED by the user on EURUSD 1m .. 1M (30 Dec 2026, 28 pictures; analysis only)**: row 1 the same on 11 of 12 timeframes (3m differs), range the same on 12, last trade in the hover the same on 5 of 11. CONT also exists on 1W,
  1,600 more CONT rules tried = no real gain; the original can show an arrow on the OPEN candle (1h). Advice given: no v1.11 for CONT; next = STEP 2 after the user's OK. Details: match/NOTES.md (end).
- **NEWEST - DELIVERED (30 Dec 2026): `Major_Minor_Signals_by_EnthraX_v1.10.txt`** (v1.9 kept; user: 'give me a perfect working indicator this time'; built by tools/mm_signals/tests20/build20.py). 55 inputs. (1) a running MAIN trade is NEVER
  replaced (iKeT), (2) CONT ON for forex pairs below 1D (never gold / BTC), no hours: no trade / waiting order / armed setup, 7 candles after the last trade ended, own half of the range, entry next open, SL trigger candle -+ 3 pips, TP 50 pips.
  Gold + BTC the same as v1.9 on every candle (14 charts); arrows / stars / range untouched. EURUSD: 10.8 of 14 known states (v1.9: 5.4), 5m 30 Dec exact, 1m + 15m CONT one candle late. The EXACT CONT trigger is NOT found (6 trades, ~110
  features tried): close, not exact - told the user. NOT compiled by TradingView here. Details: match/NOTES.md (end).
  NEXT: user checks EURUSD with v1.10 (new indicator). Good enough -> STEP 2 (study findings, OFF) after the OK -> teach. More CONT pictures (start of a trade) would help. 98 MB file question still open.
- **DELIVERED (30 Dec 2026): `Major_Minor_Signals_by_EnthraX_v1.9.txt`** (v1.8 kept; user's written OK; built by tools/mm_signals/tests19/build19.py). 55 inputs. From the user's 18 pictures of v1.8 (range / stars / arrows
  were right): (1) setting iKeT ON: a running MAIN trade stays when the new setup has the same entry price (gold 1h 3550, EURUSD 5m 1.06250); (2) setting iZon ON: MAIN setup only when the star is in the outer 12.5% of the range (BTC 48826 =
  86.9% -> Scanning; ONE star = likely, not proven); (3) CONT OFF by default, its hours + day end removed (they were WRONG: a CONT ran 01:15 - 12:27 IST; 24,000 rules without hours tried, none fits). Checks: v1.8 vs v1.9 on 20 charts:
  arrows / stars / range the same on every candle, every trade change explained; 18 of 18 states, today's 3 BTC pictures exact, 11 of 11 planted mistakes caught, parser OK; NOT compiled by TradingView here. Details: match/NOTES.md (end).
  FOUND AFTER DELIVERY (user's HeatCharting EURUSD 1m file, 40,000 candles, good): iKeT is not enough, EURUSD 5m still differs: the original NEVER replaces a running MAIN trade (told the user; next version, with the CONT rule). User will send EURUSD CONT screenshots.
  NEXT: user checks gold + BTC (new indicator); CONT needs the EURUSD M1 file from 29 Dec 19:23 IST on + more CONT pictures. On forex the main row differs while the original runs a CONT. Then STEP 2 (study findings, OFF) after the OK -> teach.
- **DELIVERED (30 Dec 2026, night): `Major_Minor_Signals_by_EnthraX_v1.8.txt`** (v1.7 kept; user's OK 'This time I want a perfect working indicator'; built by tools/mm_signals/tests18/build18.py from v1.7). 56 inputs.
  (1) range counts the open candle (EURUSD range row was different), (2) a trade goes away at once at its SL / TP, (3) an armed MAIN setup stays until the next one or 50 candles after its star, (4) real CONT rule from 4 photos, ON by
  default: only forex pairs, 1m - 4h, never gold / silver / BTC (that check was broken in v1.7); side = newest Major swing, own half of the range, 8 candles after the last CONT, entry = next open, SL = candle before -+ 3 pips, TP 50 pips,
  entry 02:00-05:00 or 08:00-12:00 New York, ends with the trading day; (5) row 3 rule, (6) BO price never moves back. Checks: 18 of 18 states, 15 of 16 EURUSD photos, 905 open-candle moments 0 wrong, 22 of 22 planted
  mistakes caught, parser OK; NOT compiled by TradingView here. CONT loses on the user's data (5m: 77 trades, 2 TP, 63 SL). Guesses: exact CONT hours + day end, BO rule (1 example). Details: match/NOTES.md (end).
  NEXT: user adds v1.8 as a NEW indicator and checks EURUSD (all timeframes) + gold -> STEP 2 (study findings as optional settings, OFF) after the OK -> teach. OPEN: a 98 MB file (tests18/cache.pkl) went into commit 29c4f53
  by my mistake (removed after it, still in the history): cleaning needs the user's OK (forced update of both branches).
- **DELIVERED (29 Dec 2026, evening): `Major_Minor_Signals_by_EnthraX_v1.7.txt`** (v1.6 kept; user's written OK 'Yes. Build it.'; built by tools/mm_signals/tests17/build17.py). 53 inputs, same names / order / defaults.
  4 corrections after the user's check of v1.6 (12 pictures): (1) a waiting order's 50 candles count from the STAR candle, a star that old makes no order; (2) range 2h - 4h = 30 DAYS, not a calendar month; (3) a new same-side
  setup ends a running trade only when its star is beyond the trade's own star (rests on 2 charts: EURUSD 15m, BTC 3m); (4) CONT only on forex pairs, also when ON.
  Checks: 18 of 18 picture states, own Pine on the user's BTC 2h + 3m charts = the original exact, own Pine = separate rules 0 wrong (100 runs, ~1,150 open-candle moments), 40 of 41 planted mistakes caught (1 cannot change a result),
  parser OK, declared-before-use OK (a real slip found + fixed there); NOT compiled by TradingView here. Confirmed by the user on v1.6 (unchanged in v1.7): EURUSD 1m 5m 15m 1W, BTC 1W 1M, gold 1W 1M.
  NEXT: user checks v1.7 (new indicator; BTC 2h, 3m first, then BTC 3M / 1D, any CONT) -> STEP 2 (study findings as optional settings, OFF) after the OK -> teach. Details: match/NOTES.md (end).
- **DELIVERED (29 Dec 2026, corrected by v1.7 above): `Major_Minor_Signals_by_EnthraX_v1.6.txt`** (v1.5 kept; user's written OK 'you have my permission to build v1.6'; built by tools/mm_signals/tests16/build16.py). 53 inputs.
  Main trade changes: Major only when the chart has 360 candles (BTC 1M: 'Major --', no trade); a candle that fills the order AND makes a new Major swing counts as a trade; a waiting order ends after 50 candles (iExp,
  true limit is 42 .. 58) or when its target is reached first (iCan now ON); a running MAIN trade ends when a new setup of the SAME side is armed; CONT trades = setting iCon (OFF: distance 0.3 ATR / age 7 are guesses).
  Checks: 16 of 16 picture states (10 gold, 4 BTC, 2 EURUSD), own Pine = separate rules 0 wrong, 31 of 32 planted mistakes caught (1 cannot change a result), parser OK; NOT compiled by TradingView here.
  The main trade test workbook below was made with the v1.5 rule. NEXT: user checks v1.6 (new indicator) + EURUSD 15m, BTC 3M / 1D / 2h pictures, CONT examples -> STEP 2 (study findings, OFF) after the OK.
- **DELIVERED (29 Dec 2026, trade rule improved by v1.6 above): `Major_Minor_Signals_by_EnthraX_v1.5.txt`** (v1.4 kept, its replacement rule was WRONG; user: 'analyze all these together and then give me the best solution' = gold + BTC + 5 EURUSD
  pictures). FINAL MAIN TRADE RULE: Major swing -> ARM = first close beyond the whole swing candle (no arrow needed; step 2 x ATR -> 1-2-5 fixed there, number = first one beyond the swing price) -> WAIT = a close beyond the
  number -> trade when price comes back. An arrow on the other side or a new Major swing removes a waiting order; a running trade ends only at SL / TP. SL = swing -/+ 3 PIPS (forex 0.0001, yen 0.01, else the smallest step).
  'Cancel when the target is reached first' (my own invention) now OFF. New: ARM / WAIT look (dotted Plan SL, no band), row 3 rule, range window from the candle's close, own arrow for a rare Major signal (2 of 1,034) that had
  none. 48 inputs. Checks: 13 of 13 picture states (10 gold timeframes + BTC 30m / 1h / 4h), 56 of 57 arrows, own Pine = separate rules on 140,000 candles + 830 live moments 0 wrong, 30 of 30 planted mistakes caught, parser OK;
  NOT compiled by TradingView here, NO EURUSD candles here (tested with gold candles at EURUSD prices). Rules + facts: tools/mm_signals/match/NOTES.md (end), tests: tools/mm_signals/tests15/.
  NOT in v1.5: 'CONT BUY' = a second trade type of the original, seen ONCE (EURUSD 1m: BUY 1.06621, SL = TRIGGER candle's low - 3 pips); hover seen: TP = entry + exactly 50 pips (1.07121), a Major SELL does not end it; entry = OPEN of the candle after the trigger candle (13:33, its low = the old Major Low again; retest = guess, one example) ; SECOND example EURUSD 5m 18:30: 1.06634 / 1.06589 / 1.07134 = same rules, trigger low 0.3 pips above the Major Low; EURUSD MT5 data received (0.5 pip below OANDA): v1.5's own Pine
  0 wrong on 1m .. 4h; trigger LEAD = Major swing 6 / 7+ candles old, no MAIN running, low within ~0.2-0.4 ATR of the Major Low (2 examples, distance open).
  GAP IN v1.5: a running MAIN trade must end when a new setup of the SAME side ARMS (EURUSD 15m; 13 of 13 old states stay right). Both NOT built: waiting for the user's 15m EURUSD picture + written OK (v1.6).
  BTC 1W + 1M pictures = 4 more v1.6 rules (16 of 16 states): waiting order filled BEFORE a new swing of the same candle removes it; order expires after ~50 candles (42 - 58); target reached first removes it
  (when not reached yet at the start); Major only from 360 candles of history (BTC 1M: 'Major --', no trade); the opposite-arrow cancel is no longer needed.
  Details: tools/mm_signals/match/NOTES.md (end), scripts tools/mm_signals/cont/.
  NEXT: user checks v1.5 (add as a NEW indicator) + sends the CONT hover and BTCUSD 1m 5m 15m 2h 1D pictures with the mouse on the MAIN row -> then STEP 2 (study findings as optional settings, OFF) -> then TEACH everything.
  Cloud environment 'smc-work' allows api.exchange.coinbase.com (Bitcoin candles).
- **MAIN TRADE TEST (29 Dec 2026, user asked; analysis only): `Major_Minor_Main_Trade_Test_2021-2026.xlsx`** (v1.5 main trade on gold, 8 chart timeframes, every month / year / all; scripts tools/mm_signals/maintrade: run.py -> chk.py (second
  count, same) -> wb.py). Reached 1R / 2R / 3R / 5R before the stop: 15m 923 trades 56 / 38 / 28 / 18%, net after costs ~0R; 30m 492 59 / 39 / 30 / 19% about +0.10R a trade; 1h 251 61 / 38 / 31 / 19% +0.16R at 1R (95% +0.04..+0.28);
  2h - 4h 74 - 130 trades (few); 5m -0.08..-0.13R, 1m -0.32..-0.44R (costs). The indicator's OWN far TP loses on every timeframe (15m 13% hit, -0.28R a trade). 30m / 1h = lead, not proof (best of 40 combinations).
- **DELIVERED (29 Dec 2026, trade rule replaced by v1.5 above): `Major_Minor_Signals_by_EnthraX_v1.3.txt`** (v1.2 kept; user: 'give me the perfect file'): the original's MAIN TRADE RULE found from 92 pictures: no arrow needed; after a
  Major swing the first close through a round number = waiting order (one per swing), its TP (62.5% of the range) MOVES until the fill, a new extreme or the target reached first removes it; range 2h-4h 1 month,
  1D and higher 90 days of daily candles (one static daily request). Table row 3 'Breakout @' fixed, 1W Plan TP 3745.000 + 1M 3833.352 exact, star before its arrow, star 2x bigger. 48 inputs. Checks: every trade of the
  pictures 15m .. 3M exact, own Pine = separate rules, 56 of 57 arrows, parser OK; NOT compiled by TradingView. Rules: tools/mm_signals/match/NOTES.md (end). OPEN: the 2020 SELL 2000 in the 1M / 3M hover.
  NEXT: user checks v1.3 -> STEP 2 (study findings as optional settings, OFF) -> then TEACH the user the whole indicator (labels, lines, colours, table, signals; the user asked for it).
- **DELIVERED (29 Dec 2026): `Major_Minor_Signals_by_EnthraX_v1.2.txt`** (v1.1 kept; user: 'Now it's your job to give me the perfect working indicator'): fitted to the ORIGINAL on every
  timeframe from 77 pictures. Minor 120 / Major 360 candles everywhere; signal also on the swing candle; main trade = Major signal -> candle closes through a round number (step = 2 x SMA ATR 10 rounded up to
  1-2-5) -> order WAITS there -> trade starts when price comes back; TP 62.5% of the range (5m 1D, 15m 1W, 1h 2W, 4h 1M, 1D 90D); table like the original (Wait MAIN / Scanning / Breakout @, red SELL cell);
  3m runtime error fixed (lines by time, never bar_index far back). 48 inputs. Checks: 56 of 57 checkable arrows + stars (57th = feed difference), main trades 15m / 1h / 4h exact, own Pine = separate rules
  0 wrong on 20 runs; parser OK, NOT compiled by TradingView here. Rules + open points: tools/mm_signals/match/NOTES.md (end). OPEN: 1W / 1M range window (1W TP differs: ~3,530 vs 3745), windows of 3m /
  30m / 2h / 3h guessed, 'cancel in the opposite zone' guessed, arrow size 56 not seen. SEEN on TradingView 1m: compiles, arrows + trade equal;
  row 3 differs ('Breakout @' also while a trade runs). NEXT: user sends Range / MAIN hovers of 3m 30m 2h 3h 1W 1M 3M -> v1.3 (row 3 + windows), then STEP 2 (study findings as optional settings, OFF).
- **DELIVERED (29 Dec 2026): `Major_Minor_Signals_by_EnthraX_v1.1.txt`** (v1.0 kept; look only, signals identical): arrows with the same screen size at every zoom (text U+1F805 / U+1F807,
  size 32; types Triangle / Chart arrow), signal candle completely blue (line as wide as the body, goes away with the arrow like the original; option 'Painted for ever'), line texts 8 -> 10, setting for the
  distance of the signs, COMPARE MODE (section 6, OFF): own signs / colours so both indicators can be on one chart. 47 inputs. Details + checks: tools/mm_signals/README.md. Not seen on TradingView yet.
  NEXT: the user sends compare pictures per timeframe -> fit the rules (1h: TP 3746.958 vs ours 3739.899; the original's trade lines start 2 candles after the signal).
- **DELIVERED (29 Dec 2026): new indicator `Major_Minor_Signals_by_EnthraX_v1.0.txt`** (user's written OK 'Give me the trading view indicator. Pine script in a
  text file. With the same looking layout.'): copies the arrows + look of an indicator the user showed in 46 pictures (OANDA XAUUSD 15m). 36 inputs, no requests, light (Basic plan).
  Rules: Minor = new high / low of 100 candles, Major = of 7 days (at least 200 candles); BO price = swing +- 1 x WMA(TR 14) of the candle before the swing; arrow = first CLOSED candle beyond it
  with WMA(close 14) running that way; a further extreme DELETES the arrow (= its stop loss). Main trade = last Major signal: entry = round number (guess), SL = swing - 3 steps, TP = 62.5% of the
  week range. OFF by default: grey removed arrows, count row. Details + tests: `tools/mm_signals/README.md`.
  Checks: 25 of 25 arrows of the pictures, 0 extra; file's own Pine vs separate rules 1m .. 1D 0 wrong; table / lines / trade 640 moments 0 wrong; 16 of 16 planted mistakes caught; parser PARSED OK, order OK,
  inline 0. NOT compiled by TradingView here. Guesses told the user: entry rounding, 'Next zone' text, SELL cell colours, other timeframes than 15m, 'MAIN WAIT'.
  Honest facts told: 69% of all arrows are deleted later; ALL arrows (FxPro 15m 2021 - Oct 2026, costs in) 1R 49% -0.06R, 2R 33% -0.04R, 3R 25% -0.03R = loses a little; the arrows left on the
  chart 85% at 2R = only because the losers are gone.
- **DELIVERED (22 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v2.4.txt`** (v2.3 kept; user's written OK 'Yes, go ahead'). 5 new inputs
  (106), all OFF = v2.3. Everything on the LEG timeframe's candles (15m chart = 1m chart with leg 15m), day = 17:00 New York.
  (1) end of section 4: vwOn 'VWAP filter' + vwN 6: only CHOCH entries (kind 0; not A / G0 / H / I): an order waits only while a daily VWAP
  bounce was in the last 6 closed leg candles and the last close is on the right side of the weekly VWAP; price at the entry while held back =
  that entry is spent; leg <= 1h. (2) end of section 5: tpOn 'H' thin prints + day POC (tpTh 10%), orOn 'I' opening range + day POC: market
  after the leg candle that taps an own-tf FVG / OB of the leg (first close with the leg since the tap, low at / beyond the 50% line), stop =
  beyond POI part and candle + 0.1 ATR, at least 0.5 ATR (stop buffer not used), target = section 6, one per POI, not on weak legs or while the leg's
  sweep check waits; leg 5m / 15m only (runtime.error otherwise). H needs 1m candles: 15m chart ~70 days, 1m chart + leg 15m = all.
  Code: type Of / OF, f_ofStep, f_prof, f_tap, f_tapQ, f_ordT, f_dst, Od kind 3 (ty 9 / 10) + vb, Zn sF / sO / tU, volume in both
  request.security_lower_tf, table row 'Order flow'.
  Checks (scratchpad v24/: build.py, ind24.py = rules written again on the study's own feats.py, suite24, flow.py, off.py, plant.py): OFF = v2.3 84
  of 84 runs (calls, trades, drawings, table); 30 setting runs vs the separate rules 0 diff; every order flow value + tap of 20,668 leg candles 0 diff;
  30 planted bugs: 23 caught, dayhr / week / poc6h / obfirst cannot matter in gold data, once / rcend / minst never came up (by reading only); live max 211 labels / 128 boxes, 0 auto-deleted; parser PARSED
  OK; declared before use; inline 0; ASCII; no shadowing; token worst ~96,230 (limit 100,256). NOT compiled by TradingView here.
  Real strategy on 15m, FxPro Jan 2021 - Sep 2026, full 1m data, TP1-4 before the stop, R after costs at 2R: H 90 trades 62 / 44 / 38 / 31 +0.26R (2024 -0.38, 2026
  -0.11); I 30 trades 63 / 47 / 43 / 30 +0.37R (too few); default trades 681 52 / 34 / 24 / 20 -0.05R (own target -0.01R); with the VWAP
  filter 201 54 / 37 / 30 / 25 +0.04R (own target +0.12R; 2025 -0.26). Same data the ideas were found on = leads, not proof.
- **NEWEST - DELIVERED (24 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v2.5.txt` + EAs `SMC_Fractal_EA_by_EnthraX_v2.5.mq5`, `SMC_OB_FVG_EA_v1.0.mq5`** (user's written OK
  'Yes, you have my permission ... give me the latest version of those EA'; 3rd EA = SMC OrderFlow, see the next entry). v2.4 kept.
  v2.5 = v2.4 fix 3 + (1) iEnd 'A setup ends at the next BOS of its CHOCH timeframe' (ON, end of section 4; 110 inputs), (2) the 2nd CHOCH's swing candle must open after the
  1st CHOCH, (3) signal date + time (IST) on the trade label. Checks: iEnd OFF + old 2nd CHOCH = v2.4 108 of 108 runs; separate rules 108 of 108 0 diff (a first
  test script had a wrong context for 31 runs - repaired, all repeated); the user's 22 Dec sell at 3611.21 (4h leg, 15m chart, OANDA csv) gone; parser OK, order OK, inline 0,
  shadowing = v2.4, ASCII, token worst 99,364 (limit 100,256). Defaults 2021 - Oct 2026 v2.4 -> v2.5: 15m 691 trades -0.031R -> 439 -0.057R; 5m 574 -0.033 -> 368 -0.087;
  1m leg 15m 697 -0.034 -> 447 -0.042; 1h 135 -0.039 -> 85 +0.033 = a third fewer trades, not better.
  EAs = made by a program from the Pine files (`tools/ea_gen/README.md`): same rules + settings, no drawings except entry / SL / TP lines + a small table; orders directly in
  MT5 (limit orders waiting at the broker), own magic number (2512xxx), hedging account needed, no late trades after a sleep / restart, broker clock inputs UTC+2 EU DST.
  Checks: converted core = the strategy's own Pine run (Fractal 108 of 108, OB + FVG 35 of 35); whole EA in a fake MT5 vs the strategy: Fractal 105 of 108 settings identical
  (11,238 of 11,240 trades), OB + FVG 31 of 35 (20,524 of 20,530; the rest = gaps over entry AND stop, zero-move trades the EA mostly does not open); restarts = same trades (OBs older than
  'History candles to read' 20,000 are forgotten); sleeps: only missed trades; memory checker clean. NOT compiled by MetaEditor.
  OB + FVG defaults 2021 - Oct 2026 (cost 0.13/oz only): 1m 27,629 trades 30% -0.74R, 5m 4,929 32% -0.28R, 15m 1,441 33% -0.16R, 1h 339 37% +0.05R = loses; told the user: demo only.
- **DELIVERED (24 Dec 2026): `SMC_OrderFlow_EA_by_EnthraX_v1.0.mq5`** from SMC_OrderFlow_Strategy_by_EnthraX_v1.0.txt (magic 2512201; no v2.5 fix needed: it has no reaction / 2nd
  CHOCH). Left out: footprint (F33), drawings, alerts, TheConnector, seconds timeframes; 'Other symbol' = the broker's own name, manual news times as text (UTC). FxPro tick volume, so
  its trades differ from TradingView's OANDA volume. Checks: converted core = the strategy's own Pine run 66 of 66 settings (26 by hand + 40 random, 1m .. 1D); whole EA in the fake MT5
  50,299 trades: identical on all 66 when the trades that open at / beyond their own stop (zero-move, the EA does not send them) are left out on both sides; with them 31 of 66
  (later sizes / pauses shift). Restarts = no restarts (one setting: 2 trades 1 oz different); sleeps: only missed trades, never two at once; memory checker + warnings clean.
  BUG found by the restart test + fixed: rebuilt zero-result trades reset the losing streak of the pause (Fractal EA not affected: 0 changes nothing there; OB + FVG has no pause).
  Defaults 2021 - Oct 2026, $50 risk, cost 0.13/oz only, no swap: 1m from Jun 2024: 10,000 gone by Dec 2024 (1,169 trades 20% -0.17R), 5m gone by Dec 2025 (1,958, 21%, -0.10R), 15m 583
  trades 20% -0.11R, 1h 165 24% +0.11R (few) = loses; demo only. NOT compiled by MetaEditor.
- **DELIVERED (24 Dec 2026): FRACTAL STRATEGY v2.4 FIX 3 = SPEED, the calculation rebuilt (same file `SMC_Fractal_Strategy_by_EnthraX_v2.4.txt`, short
  title 'SMC FS2.4c' so a screenshot shows the version)**. The user's plan = TradingView BASIC: 20 seconds, ~5,000 chart candles, 100K smaller candles. v2.4,
  fix 1 (23 Dec) and fix 2 (24 Dec) all said 'Script takes too long to calculate' on EVERY timeframe: too much work; the requests inside `if` of fix 1 / 2 (=
  dynamic mode) were our own mistake. Same trading rules, trades and drawings as v2.4. 109 inputs; end of section 1: iLtN 25000 'smaller candles to read' (0 =
  all; trades only in the newest 5,000 candles on 5m, 1,660 on 15m, 2,080 on 1h, 1,560 on 4h; structure + POIs of the chart timeframe and higher = whole chart),
  iCbN 0 'chart candles to calculate', iSec 12 'time limit in seconds' (the script reads timenow, which moves about once a second in the history run; when the
  whole chart would need > 1.4 x iSec it skips old candles; the last table row shows the seconds + candles worked out; 0 for Deep Backtesting).
  How (details `tools/sfs_fix3/README.md`): ONE static request + dynamic_requests = false; swing trackers only when a level is missing (sync / setSw); smaller candles
  in groups, in a function instead of the main block (f_low); zones below the leg from the candles only when a 2nd CHOCH asks (f_zHit; lists only for entries C /
  F); f_obT on demand; higher candles folded from finished lower ones (f_fold / f_agEnd); legs / reactions / orders start at the first candle with smaller ones.
  Pine lines per chart candle v2.4 -> fix 2 -> fix 3: 1m 890 / 481 / 206, 5m 2,282 / 1,209 / 319, 15m 6,099 / 2,857 / 810, 1h 5,421 / 2,574 / 710, 4h 6,248 / 2,910 /
  678. Checks on the final file: 108 suite runs, 5 small-memory, 8 live, 24 runs with 21% of the minutes missing = 0 diff; f_zHit vs the lists ~62,000 questions
  0 wrong; late start 8 runs same trades (except trades open / POIs used before the start); pretend slow computer 8 runs: trades after a skip = a run started
  there (a chart needing 320 s still took 36 s); 34 planted bugs 29 caught, 5 cannot change a result (by reading); parser PARSED OK, order OK, inline 0, no new
  shadowing, ASCII; token worst ~98,980. Found + fixed on the way: a 1D chart with the smaller-candle limit never traded (pS1).
  NOT compiled / timed by TradingView here (its sites are blocked). LESSONS: my line counts are not TradingView's time; requests stay static at global scope and
  csec / kC / kG / kB / nL / tfL / nReq simple (never var); comparisons with older results need iLtN = iCbN = iSec = 0. Pine docs copy (outside the project):
  /home/user/traderspost/pinescript-agents/docs/docs/.
- **POI TAP + ORDER FLOW TEST - DELIVERED (22 Dec 2026): 9 new red sheets 'POI tap - ...' in `SMC_Order_Flow_Study.xlsx`** (28 sheets; analysis
  only, no strategy / indicator changed). User's rule: SMC structure file leg (main, no sweep check), price at 50% or beyond, a Fractal FVG / OB
  there is tapped, ONLY that tap candle (same tf) decides: closes with the trend + an order flow signal on it; entry next open, one trade per POI.
  Every tap = random (15m 3,415: 51 / 33 / 25 / 20%, -0.10R at TP2). BEST: 15m chart + 15m POI, stop beyond the POI: 'thin prints at the extreme'
  (< 10% of the candle's volume at its low for a buy, close in the upper half, candle > 0.8 ATR) + 'day POC moving with the trade' (developing NY day
  POC above yesterday's, close above it): 117 trades (about 20 a year, mostly 18-21 IST) 66 / 50 / 42 / 33%, +0.45R at TP2 (95% +0.15..+0.73),
  2021-23 +0.64, 2024-26 +0.27, 2024 -0.04; big candle NOT thin -0.10R; stable for thin limit 5-15%; luck chance ~0-2% in its own version, 12% over
  all 9 versions of the 15m test = LEAD, not proof. 5m: no (282 trades, 33%, -0.16R), 1h only 14 trades; no Oct-Dec 2026 check possible (5m
  detail only). Second: opening range break (08:00-08:30 NY range, broken by the tap candle 08:30-12:00) + day POC moving: 15m 44 trades 66 / 52
  / 41 / 32 +0.54R, 5m 81 trades 57 / 42 / 36 / 31 +0.21R. Absorption 70 trades 57 / 37 / 30 / 27 +0.02R, exhaustion 47 trades -0.26R, strong delta /
  CVD ~0, divergence 19 trades: no help. 'VWAP band return' looked good on 3 charts = clock effect (first 2 h after the reopen). Checks: tap finder
  written again: 15m 10,218 + 5m 31,664 tap candles 0 different; 180 workbook rows recounted 0 wrong. Building it needs WRITTEN permission.
- **The 3 order flow ideas WITHOUT structure (22 Dec 2026, chat answer only)**: on every candle, no leg / POI, stop beyond the signal candle, 2021 -
  Oct 2026: 15m thin prints + day POC 4,100 trades 49 / 32 / 24 / 20% -0.15R at TP2; opening range + day POC 1,240 51 / 36 / 27 / 21% +0.01R (95%
  -0.06..+0.10); VWAP bounce + weekly side 5,124 50 / 34 / 26 / 21% -0.16R; every candle -0.17R; 5m -0.20 / -0.01 / -0.31R; two other stops, first
  signal of the day: the same picture = no edge alone. Offered: v2.4 of the Fractal strategy with 3 checkboxes (OFF) - WRITTEN OK not given yet.
- **ORDER FLOW STUDY - DELIVERED (22 Dec 2026): `SMC_Order_Flow_Study.xlsx`** (19 sheets; analysis only, no strategy file changed).
  47 order flow features, all singles / pairs / triples / quads (195,708), FxPro 2021 - Oct 2026 + the user's OANDA / GC1! CSVs (Feb - 22 Dec
  2026), TP1-4 = 1-4R, costs in, no swap. RESULT: order flow alone = a random entry (15m TP1-4 50 / 34 / 26 / 21%); luck test at TP2: 9 of 180
  searches beat luck (= chance); only the v2.3 15m trades at TP3 did better (5 of 8 searches). LEAD (not proof): daily VWAP bounce + right
  side of the weekly VWAP within 6 candles before the signal: 15m trades 131 of 690, 59 / 44 / 38 / 31% vs 52 / 34 / 24 / 20%, +0.24R at TP2 (95%
  -0.02..+0.48), 2024 -0.16R and 2025 -0.19R; other setups not used to find it +0.01..+0.26R at TP2 (5 samples), 5m default trades no help
  (33 vs 35%). SMC 50% pullback + order flow = luck. Not testable: order book, true bid / ask footprint, OI, COT. Scripts were in the
  scratchpad ofs/ (gone in a new session). Offered: an optional filter (OFF) in the Fractal strategy - needs WRITTEN permission.
- **NEWEST - DELIVERED (22 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v2.3.txt`** (v2.2 kept; user's written OK 'then let's build this
  strategy'; the user confirmed v2.2 and the indicator v2.0 work on TradingView). 86 -> 101 inputs, all new ones OFF = v2.2.
  (1) iWeak (end of section 1) 'Weak leg': a G break that fails the sweep check still makes the leg (e.wkN / e.wk, LG.wk): no A / G0, only
  CHOCH entries, CHOCH tf = ALN(kG) or higher for any POI, one trade per weak leg (LG.wU), one order at a time. (2) end of section 3:
  iBig 'biggest POI decides' (f_top / f_ovl >= 50% of the smaller; one trade per group Rc.gz), iStk 'hierarchy' (correct stack = the level
  reached decides, else the biggest), f_pick / f_need (min(ALN, kG)); iLnF 'the 50% line still trades on its own after a POI was
  reached' (OFF; MY addition, told the user: OFF = the line trades only when no POI was reached). (3) internal + inner structure = the
  indicator v2.0's rules (TLvl / Tier / f_tier / f_alt per engine k >= kG); with iBig / iStk internal CHOCHs of G and higher give
  reactions (event kinds 3 iBOS, 4 iCHOCH, Rc.i1), held by the sweep check (f_iChk) and dropped when the next tf closes back; dInt /
  dInn / dInK display (end of section 12), inner = display only. (4) kill zones (end of section 8, no boxes): kzOn + 4 ticks, kzNy,
  kzShift, kzEnd; a limit waits only when the next candle touches a ticked zone (kzL), entry D needs the next open inside (kzM); outside
  the order is kept (WK) and sent again in the next zone; every chart.
  Checks (scratchpad v23/: build.py, ind23.py = the rules written again on top of indep2 / ref2, suite23.py, plant.py, off.py, da / db.py):
  OFF = v2.2 54 runs (calls, fills, trades, drawings, table) 0 diff; 36 runs 1m .. 1D new rules vs separate 0 diff (incl. the tiers of
  every tf >= G); tiers vs the indicator v2.0 5 charts 0 diff, its 162 drawn lines = the strategy's; planted 21 of 22 caught (missed: the
  internal trend turning while its sweep check waits - never happened in the data, by reading only); live max 52 lines / 179 labels /
  104 boxes, 0 auto-deleted; parser PARSED OK; declared before use; inline 0; ASCII; no new shadowing; largest function 76 ext.
  elements; token worst ~91,330. Trades on 15m defaults, 5,000 candles from 6 Mar 2023 / 6 Jan 2025: OFF 17 / 36, weak 13 / 37, biggest
  2 / 4 (iLnF ON 14 / 21), hierarchy 2 / 22 (15 / 30), kill zones 14 / 30. NOT compiled by TradingView here, not a profit test.
- **INDICATOR v2.0 FIX 2 = SPEED (23 Dec 2026, same file; user's 1m chart: TradingView 'Script takes too long to calculate')**: same 106 inputs,
  same signals / drawings / alerts. (a) FVG / OB zones = numbers (type Zb), boxes made on the last candle only (f_zDraw); zones / volumetric OBs are
  searched only when price reaches the nearest edge (ZSet.g / ObCore.g); VOB buy / sell split from the block's age. (b) candles of the FVG
  timeframes built from the chart's candles in fxTF (first full candle on, so no zone from a timeframe's first ~3 candles of chart history);
  only timeframes below the chart / not a multiple are requested (FX_RQ). (c) table + PD / PW / PM requested on the last 100 candles only (RECENT),
  PD / PW / PM only when shown; table engine calc_bars_count = 5000 (table = same trends as full history at 176 of 176 end points 1m .. 4h; 1000
  differs). (d) timeframe lists once, killzone clock only when ON, alert texts only live, binary search in f_lastMinor / f_tSeed.
  Work on 20,000 candles: loop turns 195 -> 11 per candle, boxes made 10,716 -> 38, array calls 529 -> 99. Checks (scratchpad opt2/: build.py,
  cmp.py, sets.py, agg.py, conv.py, plant.py): 27 setting sets x 9 runs + 14 mode runs old = new (only values of hidden levels differ); built
  candles = requested 6 charts 0 diff; 7 of 8 planted bugs caught (trimming the touched zones shorter never shows in the data); parser PARSED OK, order OK, inline 0,
  token worst ~90,190. Real TradingView time NOT measured here (site blocked). If still too slow: ask for the Pine Profiler / raise nothing else blindly.
- **INDICATOR v2.0 FIX 1 (22 Dec 2026, same file; user's 15m screenshot + OK)**: Dynamic mode: an OB released by its FVG's tap is now
  tested on the SAME candle (was: from the next one), so it shows (M) at once and goes when that candle closes in the reaction
  direction. zoneEngine lost its testNew parameter; nothing else changed. Zone rule: near edge touched (wick) = (M); then a candle of
  the zone's OWN tf closing in the reaction direction, or beyond the far edge, removes it. Checks (scratchpad v20f/life.py = rule from the
  candles only): 6 runs 1m / 5m / 15m x 2,000 bars, every box every bar 0 wrong, the old file caught; old vs new: FVG + OB / FVG only /
  OB only 20 runs 0 diff, Dynamic 10 runs only boxes differ; parser PARSED OK, order OK, inline 0. ~51% of OBs are touched by the tap
  candle, ~15% go at the first close. The SMC OrderFlow indicator / strategy keep the old rule (not asked).
- **DELIVERED (22 Dec 2026): `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v2.0.txt`** (v1.4 fix 1 kept; user's written OK 'you have
  my permission to build the new version. Name this version 2.0'). 212 -> 106 inputs. (A) SETTINGS CLEAN-UP (user's list): one Dark mode
  (ON; replaces White lines + the two colour presets); one killzone switch mstB + kzNy 'Follow New York summer / winter time' (ON: NY
  clock 20-24 / 2-5 / 7-10 / 10-12; OFF: fixed UTC 0-4 / 6-9 / 11-14 / 14-16) + kzShift +/-1 h, all timezone / session texts gone;
  alerts = 3 tier ticks (main ON, internal / inner OFF) x 4 events (ON) + main sweep (OFF) + ONE retracement % (0 = off; also feeds
  the arm trigger 'Price at N%'); one arm slot; internal / inner = one Show box each; table / arm panel / marks / live lines / PD-PW-PM
  lines / FVG alerts (5, always ON) fixed; eqCut, tbFull, tbCls fixed ON; ob_num 3, mid-line OFF; ALL 35 alertcondition entries
  removed (only 'Any alert() function call'). Kept: chart + next 3 switch AND the 17 ticks, ALTERNATE rule, arm slot 1, almMax, i_font.
  (B) MODES: mdSel 'Normal' / 'Study mode' / 'One timeframe only' + mdTf (5m..1M, 4h). hTf = Study pair 1m-15m, 5m-1h, 15m-4h, 1h-1D,
  else mdTf; hOn = hTf above the chart. f_hs() = a SEPARATE pure engine (types HE / HLv, no drawings) inside request.security(lookahead_on),
  returns [its candle time, last closed candle's event / level / swing time / strong time, trend, live levels, leg hi / lo]; the chart
  engine is not touched. Lines (hLn / hLab, newest 100): orange, from the chart candle that made the swing (hK / hHt / hLt lookup) to the last
  chart candle of the breaking candle, '4h BOS' / '4h CHOCH', live '4h BOS*' / 'CHOCH*', '4h EQ 50%'. Study: the chart's own main lines blue
  with '15m '; internal / inner lines hidden in both modes; mdO hides the chart's own main lines + EQ. Alerts / table / tint / FVG = unchanged.
  Checks (scratchpad v20/: build.py, off20.py, mode20b.py, strong.py, plant.py): Normal mode = v1.4 with the fixed values typed in, 20
  setting sets x 5 runs (alertconditions ignored) 100 of 100 runs 0 diff; modes: f_hs vs v1.4 run ON that timeframe 15 runs (1m .. 4h charts, 15m .. 1W)
  0 wrong, every line / label / live level vs a separate calculation 0 wrong, alerts = Normal; strong marks 5 runs = v1.4; 8 of 8 planted
  bugs caught; everything ON max 73 lines / 176 labels / 180 boxes, 0 auto-deleted; parser PARSED OK 232 s; declared before use; inline 0;
  no new shadowing; token estimate median ~88,640, worst ~90,690 (v1.4 ~98,970; limit 100,256). NOT compiled by TradingView here.
  RULE: test 4h charts with candles from 17:00 New York (bench20b.py), not 00:00 UTC.
- **DELIVERED (22 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v2.2.txt`** (v2.1 kept; user's written OK 'Yes, create this, and all
  lines have their own markings ... go ahead and build this'). (1) dStudy 'Study mode' (end of section 1, OFF): the leg from the chart
  (1m -> 15m, 5m -> 1h, 15m -> 4h, 1h -> 1D; 4h / 1D / 1W own; iLegTf ignored) = no intrabar data needed. Two colours: leg tf dStB
  (orange) / chart tf dStS (blue), dStN 90 lines per tf (end of section 12; 86 inputs). Every CONFIRMED (sweep check) CHOCH / BOS of
  both = a line from the broken swing to the break + text '4h BOS' / '15m CHOCH (strong)' (f_mark / f_mkLine, x = chart candles via
  cbT / cbH / cbL, f_ix / f_xi); a tf between (1h) only when it gave a reaction; the reaction's CHOCH width 2, the trade's width 4
  (Rc.m1 / m2); the leg's 50% line kept at each reaction (30); live CHOCH* / BOS* of both tfs. (2) one-candle CHOCH* fix = f_srcB of
  the indicator v1.4 fix 1 (user did not answer that question separately; told at delivery).
  Checks (scratchpad v22/): without the fix, Study OFF = v2.1 48 suite2 runs (calls, fills, trades, every drawing, table) 0 diff; Study
  ON = the leg by hand 5 charts 0 diff; suite2 vs indep2 with the fix written separately in the reference: 48 of 48 runs 0 diff; every level / event
  vs the reference (cmp_eng2) 5 runs 0 diff, the old rule and the reversed colour caught; every drawn line vs the reference 7 runs (1m ..
  1D) 0 diff, 4 of 4 planted drawing bugs caught; live max 167 lines / 273 labels / 118 boxes, 0 auto-deleted; parser PARSED OK 168 s;
  declared before use; inline 0; no new shadowing; ASCII; token worst ~83,965. Fix effect on trades: 15m 2021 - Sep 2026 681 trades,
  4h 44, 15m leg 4h 42: all identical (the case is rare WITH the sweep check). 4h chart (44 trades, 11 wins) vs 15m chart leg 4h (42, 10 wins):
  38 the same, all 38 with the same result; the rest differ because orders are placed at chart candle closes.
  NOT compiled by TradingView here.
- **DELIVERED (21 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v2.1.txt`** = v2.0 + DRAWINGS ONLY (trades identical;
  user agreed to all suggestions): 8 inputs at the END of 'STRATEGY 12. Display' (82 in all; the last 3 = dDark 'Dark mode' ON / dFont / dThF FVG colour preset: POI boxes styled like f_zSty / f_zTx of the SMC Structure + Fractal FVG + OB file - #089981 / #f23645 fill 90%, chart-tf POI border 50% w1 text small right, higher-tf POI no border text normal centre, used = dotted border + grey text; f_zLook; dLsz = labels only): dSig 'Show the POI of every
  reaction' (ON) = a box over the reacting PART (FVG / order block split at z.mid; the 50% line = a flat box) from the POI candle
  to the reaction, text 'POI 1h FVG a - b (higher TF) | leg 15m down | reaction 1m CHOCH', darker + '| B filled' when a trade
  of it fills (Rc.bx / Rc.bt, ring SPR); dSigN 0 = all (newest kept, cap 410 - dRemN); dRemN 30 remaining POIs = in the 50% zone
  with a part not traded yet; dStr leg-tf CHOCH* / BOS* dotted lines + labels like the market structure file (EN[kG].cl / .fl,
  BOS* = with the trend, blue; CHOCH* = fuchsia); dLsz chart text size (Normal; user: labels too small) for every label / box
  text (table keeps its own); target label; f_px moved up. Checks: parser PARSED OK (176 s), declared before use, ASCII, inline 0,
  CE10235 none, largest function 60 ext. elements, token models at most ~80,200; suite2 '15m dflt A / B' 0 diff (39 / 21 trades
  = v2.0); live 15m 2021-26 all entries 1,853 trades (= v2.0) max 484 boxes / 329 labels, 0 auto-deleted; dRemN 100 max 413
  boxes; 1m leg 15m dSigN 5 OK. Build script scratchpad v21/build.py (gone in a new session).
- **v1.4 FIX 1 (21 Dec 2026, same file name; user's 1m screenshot: CHOCH* at a single candle's low, not the swing low)**: my v1.1
  'fix 4' (f_retExt(src - 1) / (l.b - 1) = ALWAYS include the broken swing's own candle) was too broad: a GREEN swing-high candle
  (low before high) put the new floor at its own low (below the real pullback low). Rule now (f_srcB(b, d), bufDir): include
  that candle only when its other wick came AFTER the swing point = swing low candle green (search high, d -1) / swing high
  candle red (search low, d 1); doji never (= v1.0). Main + internal + inner. Checks (scratchpad v14f/chk.py: instrumented copy
  logs every call, the level recomputed from the candles): 14 runs 1m / 5m / 15m / 1h, default + alt, ~5,000 calls 0 wrong;
  planted (colour flipped) caught; v1.4 was wrong in ~30 of them (now fixed), the v1.1 4h pattern itself fired 2 times (kept);
  bench vs the delivered v1.4 5m: first difference = the exact bar of such a case (green swing high, low = open). Parser PARSED
  OK 167 s; declared before use; inline 0; leaves / shadowing / ASCII = v1.4; token worst ~98,970.
  RULE: do not change engine behaviour in more cases than the user's example - check the candle ORDER (colour) for one-candle cases.
- **NEWEST - DELIVERED (21 Dec 2026): `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.4.txt`** (v1.3 fix 1 kept; user's 4h screenshot:
  a 4H OD-FVG with no visible swing - cause = 4h swing lows of Sep 2025 (3,580-3,634, ~1,600+ candles back, never closed
  below) inside the gap; the v1.2 rule had no age limit, code = rule. User's written OK: 'build v1.4 ... only the first
  setting ... default 110'). ONE input after i_fstr in gTog: i_odN (110, minval 0) '> OD-FVG: swing at most N candles before
  the gap' (212 inputs); per fxTF call fn = the tf's candle number, parallel index arrays shUi / shNi / shOi / slUi / slNi /
  slOi, swing counts when index >= fn - 2 - N (= at most N tf candles before the gap's candle 1); 0 = v1.3. Stats (age.py,
  2021-26): OD = ~31-34% of FVGs (1m..1h), median swing age 3, >30 candles 12-13%, >100 6%; a swing-size option was offered
  (cuts much more) - user declined. Checks: separate rule (v12/chk14.py ODN env) 5m+15m+1H 3,000 bars N 5 / 20 / 110 0 bad;
  1m+5m+15m 20,000 bars N 110 1,789 OD vs N 0 1,894, 0 bad; planted off-by-one caught (17 bad); i_odN 0 = v1.3 fix 1 (3
  runs i_fstr ON incl. live) and defaults (streak OFF) = v1.3 (2 runs) 0 diff; parser PARSED OK 186 s; declared before use;
  inline 0; leaves / shadowing / ASCII = v1.3; token worst ~98,655.
- **v1.3 FIX 1 (21 Dec 2026, same file name; user: v1.3 works, one TradingView warning 'f_tfPack should be called on each
  calculation' at 1152:84 + 'put the FVG streak setting on the top')**: the warning came from the new history reference
  _a[1] inside f_tfPack (called inside if / for) -> closed-candle values kept in var _pa / _pc / _pd (read, then saved =
  _a[1]); i_fstr moved to gTog after tbCls, title '> FVG streak: ...' (211 inputs). RULE: no [] history reference / ta.*
  inside a function called in a local scope (use var). Checks: real f_tfPack(True)[i] = f_tfPack(False)[i-1] 12 runs 0 bad;
  bench vs the delivered v1.3 5 runs (defaults, i_fstr ON, tbCls ON, live) 0 diff; parser PARSED OK 208 s; declared before
  use; inline 0; leaves / shadowing / ASCII = v1.3; token worst ~98,572 (= v1.3).
  USER CONFIRMED (21 Dec 2026): compiles with 0 warnings, the indicator works fine.
- **NEWEST - DELIVERED (21 Dec 2026): `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.3.txt`** (v1.2 kept; user's written OK 'you have
  my permission ... put the settings on the top'). 2 inputs in '0. Master Visibility Toggles' after eqCut (211 inputs): tbFull
  (ON) '> Table - every row from the full-history hidden chart' = the chart-tf row also from f_tfPack (bool ch = ... and not
  tbFull); tbCls (OFF) '> Table - closed candles only' = f_tfPack(cls) returns _a[1] / _c[1] / _d[1] + request lookahead_on
  (else lookahead_off as before). Table only. Checks: both OFF = v1.2 36 sets x 2 runs 0 diff (sf11/off13.log); tbFull ON vs
  OFF: only the chart row's TREND / INTERNAL cells differ (m3/bench13.py CELLS=1: 15m end, 1m live 1,200 bars; 5m tbl2 0);
  real f_tfPack(True)[i] = f_tfPack(False)[i-1] on 15m / 1h / 4h / 1D x 3 settings 0 wrong (m3/cls13.py); parser PARSED OK
  184 s; declared before use; inline 0; leaves = v1.2; no new shadowing; ASCII = v1.2 (3 emoji lines); token worst ~98,570.
  NOT known: whether a request of the SAME tf as the chart gets more history than the chart (likely not); the history start
  matters little for 4h (test: converges), so the rows should still agree.
- **FACT (21 Dec 2026, user's test script on OANDA XAUUSD)**: request.security of a HIGHER tf gets the symbol's FULL history
  (15m chart 21,048 bars from Feb 2026, 4h chart 20,038 from 2014 - BOTH saw 1D 14,919 candles / 1W 3,598 from 1833). My first
  answer ('the hidden Daily starts at the chart's first bar') was WRONG - corrected to the user. Table (SMC Structure + Fractal
  file): the chart-tf row uses the CHART engine (trendDir / tI.tr / tN.tr, history = chart bars), the other rows the hidden
  f_tfPack (full history, no lookahead = forming candle live, last closed after a reload). Offered (waiting for OK): chart row
  from the hidden engine too, and a 'closed candles only' table switch.
- **NEWEST - DELIVERED (21 Dec 2026): `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.2.txt`** (v1.1 kept; user: 'option A ... go ahead
  and build'). ONE new input at the END of '4. FVG - BEHAVIOUR': i_fstr 'FVG streak: keep only the first, the last and OD-FVGs'
  (OFF; 209 inputs). Streak = FVGs in a row (each one tf candle after the previous: prevBull / prevBear of the previous newBar).
  When a new gap forms right after the previous one, the previous one is dropped (f_zDrop: its FVG box from uB / mB + its OB box
  + Dynamic map entry, repaint) unless it was the FIRST of the streak or an OD-FVG; the last one stays because nothing follows.
  OD-FVG = a swing of the gap's own tf (1 candle each side, strict > / <) STRICTLY inside the gap (both edges excluded - the user:
  candle 1 high = the OB, candle 3 low = not overlapping) that the gap's middle or last candle broke by a CLOSE (= unbroken before
  the gap). Code: per fxTF call sorted unbroken lists shU / slU (<= 1000 each, farthest from price dropped), shN / shO = broken by
  this / the previous candle. Label text f_odTx: '1H OD-FVG', touched '1H OD-FVG (M)', removed '(X)' (ZSet.od = left times, <= 60);
  OD label on any OD gap while ON. Visible Zones as before (newest kept shows, next older kept after a touch).
  Checks (scratchpad v12/: build.py, chk.py = the rule written again on the bench's tf candles, brute force, no cap): 5 runs
  (5m + 15m + 1H FVG+OB; 1m + 5m + 15m FVG+OB and Dynamic; 15m + 1H + 4H FVG only; 1m 20,000 bars) ~10,300 FVGs, ~3,150 OD, 512
  drops, 0 wrong (the first build with a 100-swing cap missed 2 OD in 20k 1m bars -> sorted lists, 1,000); planted 3 / 3 caught;
  OFF = v1.1 36 sets x 2 runs 0 diff; live 1m + 5m every bar max 85 boxes 0 auto-deleted; parser PARSED OK 167 s, declared before
  use, inline 0, no new shadowing, leaves = v1.1, ASCII = v1.1; token worst ~98,460 (v1.1 ~97,750; helper functions made it
  worse ~99,060 - kept inline). OB drop path not hit in the test data (continuation OBs rare) - by reading only.
- **UPDATED (21 Dec 2026, same file `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.1.txt`, user: warning + 2 wishes)**: (a) TradingView
  warning 'ta.change should be called on each calculation' (fxTF, since v1.1 reads FX_EN inside the if) -> newBar computed
  before the if (36 sets x 2 runs vs the delivered v1.1 = 0 diff). (b) i_tf_n3 moved to '0. Master Visibility Toggles', default
  ON. (c) NEW eqCut (gTog, ON) '> 50% lines (main / internal / inner) - end at the first candle that touches them': on the last
  bar f_eqDraw scans back (<= 1500 bars) for the earliest candle with high >= p >= low AFTER the level was set (Range: after
  max(cb, fb); Live leg: after the newest bar at / beyond the running extreme); found -> f_hLine(..., e) ends the line there
  (extend none); none -> extend right as before; 'Current bar' anchor + touched -> the line starts at s0. 208 inputs.
  Checks: both OFF = the delivered v1.1 (36 sets x 2 runs 0 diff), n3 ON from the top = before (36 sets); separate check
  (sf11/eqchk.py) every bar live, 7 runs (Range / Live leg / close mode / Newer / Current bar, 1m + 5m + 15m) ~21,500 lines 0 wrong;
  parser PARSED OK, declared before use, inline 0, ASCII = before, token worst ~97,750.
- **DELIVERED (21 Dec 2026): `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.1.txt`** (v1.0 fix 4 kept; user's written OK 'you have my
  permission to build the version 1.1'; 'it only changes this part'). 207 inputs. (1) group 3 TOP: i_tf_n3 'Show only the chart
  timeframe + the next 3 above it' OFF = chart tf + the first 3 steps of 1m 5m 15m 1h 4h 1D 1W 1M above it (30m chart: 30m 1h 4h
  1D), the 17 ticks ignored (f_n3 rewrites FX_EN; fxTF reads FX_EN.get(k)). (2) moved: i_th_fvg / i_th_vob -> 'Structure colour'
  (gStr, 1st group); i_m_fvg / i_m_vob / i_m_htf -> '0. Master Visibility Toggles' (gTog) with '> ' titles; G_MST gone.
  (3) i_cu_max / i_hu_max default 3 -> 1 (all four Visible Zones 1). (4) BUG (user's 4h screenshot): after a single candle swept
  the bottom and broke (BOS), the CHOCH* went to the NEXT candle's high: f_retExt(fromBar) starts AFTER fromBar, and the leg
  start candle was also the top -> main break f_retExt(src - 1, ...) and internal / inner f_retExt(l.b - 1, ...); changes a
  result only when that candle is strictly the extreme (ties keep the later candle). The HTF table engine (STier rHi / rLo
  start at the break candle) already included it - unchanged. Strategies (SMC Fractal v2.1, SMC OrderFlow) have the same bug -
  fix later after the user checks the chart. Checks (scratchpad m3/bench11.py BOTHNEW=1, sf11/): settings-only file = v1.0 on
  36 sets x 2 runs (0 diff); switch ON = the same ticks by hand 1m / 5m / 15m / 1h, end + live (0 diff; ticked 2h ignored =
  caught); fix: 108 runs (36 sets x 1m 20k / 5m 8k / 15m 5k bars) first change bar = first bar the fix fired, 104 had one;
  parser PARSED OK 162 s; declared before use; inline 0; leaves = v1.0; ASCII = v1.0 (3 emoji lines); tokens +~320 (worst
  ~97,700).
- **DELIVERED (20 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v2.0.txt`** (title 'SMC Fractal Strategy by EnthraX v2.0',
  short 'SMC FS2'; the v1.0 file NOT changed) = the v2 redesign agreed step by step (open item 0000000000 = every rule Q1-Q62;
  user: 'Now go ahead and build ... it should show TP, stop loss and target on the chart'). Everything relative to the LEG
  timeframe G = setting 'Leg timeframe (G)' (Chart default; 5m / 15m / 1h / 4h / 1D / 1W); charts 1m 5m 15m 1h 4h 1D 1W
  (runtime.error otherwise, leg below the chart, or FVG + OB both off). Timeframes at / above the chart from the chart's
  candles (v1.0 aggregator), the 1-2 below the chart (down to kB = G-2, 1m for G <= 15m) from request.security_lower_tf
  (TradingView ~100k intrabars: 15m chart -> about 70 days of 1m; table row 'Data' shows from when). Engines = v1.0
  (identical functions + swing / break logging): valid BOS / CHOCH = sweep check one tf above. Moments: the candles of all
  timeframes ending in a chart bar, sorted by close time, then per moment the leg, events (same time: higher tf first) and
  reaction checks. Retracement = a (strong, ON) CHOCH against the leg one tf below G (1m leg: the 3-candle pullback confirming
  the swing); a CHOCH back before the line / a POI ends it; shown only ('Trades need the retracement CHOCH first' OFF).
  POIs = FVG + its OB (candle 1) = ONE zone, G and higher, overlapping the 50% zone (line..start); dies on a close of its
  own tf beyond the OB's far edge; 10 per tf and side. Reaction = a CHOCH with the leg whose swing (made after the leg's newest
  extreme and after the zone) reached the POI, on tf >= the POI's aligned tf (1m,1m,1m,5m,15m,1h,4h,1D for POI 1m..1M); the
  smallest POI tf wins, then the newest; FVG part then OB part (touching the OB ends the FVG part), one trade each. 50% line =
  a POI of G: needs liquidity taken first (IDM minor swing or trapped candle of the left leg, G candles; the lowest high for
  sells / highest low for buys = the first one taken), price at the line or within 'just before' 10% of the leg, one trade
  per leg, stop beyond the retracement extreme. Options OFF: 'POI needs liquidity in front', 'POI must be swept'. Reaction
  + 2nd CHOCH strong ON. Entries A-G as v1.0 (B + D ON); A's stop = a minor swing of G beyond the POI within 10% of the leg,
  else the far edge (+ buffer). Target Higher leg, 'Whichever comes first', 3R, min R 0. My defaults (the user never answered
  Q63-65): break-even OFF (1R), partial close OFF (50% at 1R = a separate 'p' entry with its own TP1), trailing OFF (swings of
  the trade's CHOCH tf). Spent: a close beyond the stop / the fixed target reached first (checked at candle closes). Money /
  TheConnector / time exits = v1.0 without loss recovery (tag smcfs2, never closeall). Display: trade boxes (red entry ->
  stop, green entry -> target) + labels 'entry', 'SL', 'TP x (nR)' ('SL hit' / 'TP hit' / 'closed'), waiting orders = dashed
  entry / SL / TP lines + a label, leg start / 50% line / target / liquidity lines, POI boxes (<= 30), BUY: / SELL: /
  Retracement: / 2nd: labels (<= 200), table (timeframes, leg, retracement, liquidity, reactions, orders, data). 74 inputs
  (12 groups 'STRATEGY 1..12').
  Checks: parser PARSED OK (107 s; not the TradingView compiler), declared before use, 0 inline warnings, ASCII, no function
  ends in if / switch (CE10235), no shadowing / duplicates, largest function 51 external elements, main body 8,328, token
  models (37) at most ~79,200. Bench tools/sfs_test/sfs2 (README): engines vs ref2 13 runs 0 diff; strategy vs indep2.py 48
  runs 0 differences (2,428 trades identical); planted 67 planted: 58 caught, 4 cannot change anything (by reading), 5 not caught (4 exactly-equal prices / times only, 1 needs
  a holiday early close the data does not have); live 8 runs drawing every bar: max 53 lines / 326 labels / 106 boxes, 0 auto-deleted, 0 errors; force close 2 runs, 2,248 force moments, 0 missed.
  Design notes told the user: 1m chart + leg Chart = almost no trades (a reaction needs a CHOCH below the leg) -> 1m chart
  with leg 5m / 15m; D fills at the next open; a gap through the stop / a target touched inside the fill candle cannot be
  stopped (checks run at candle closes); not a profit test. Trade counts (defaults): 15m 10.0 a month (2021-26), 5m 8.7, 1h 2.0, 4h 0.6, 1D 0.1,
  1m leg 15m 9.6, 1m leg 5m 9.0, 5m leg 15m 10.7, 15m leg 1h 2.0, 1m leg Chart 0 (rates2.py, full intrabars).
  KEY FINDING: WITHOUT lower-tf candles the 15m / 5m charts (leg Chart) make 0 trades (reactions need CHOCHs below the leg);
  TradingView gives request.security_lower_tf only for about the last 100,000 intrabars (15m chart: 1m for ~70 trading
  days) -> told the user: long backtests on a chart 2 steps below the leg (1m + leg 15m, 5m + 1h, 15m + 4h, 1h + 1D: no
  intrabars needed; the chart's own history / Deep Backtesting decides); table row 'Data' shows from when
  RULE (Pine v6): `a != b` with na is FALSE in TradingView (Python: true) -> always guard with na() (found in f_lgUpd).
- **DELIVERED (20 Dec 2026): `SMC_Fractal_Strategy_by_EnthraX_v1.0.txt`** (title 'SMC Fractal Strategy by EnthraX v1.0', short 'SMC FS') = NEW strategy on the SMC Structure + Fractal FVG
  + OB indicator (fix 4), MAIN structure only (internal / inner later 'in chunks'); user gave written permission ('agree with
  all of your suggestions ... remove the loss recovery settings ... build the strategy'). Rules: every timeframe 1m..1M built
  from the chart's own candles; HTF sweep check (CHOCH / BOS boxes ON: a break counts only if the next timeframe's candle
  holding it also closes beyond X; pairs 1m-5m-15m-1h-4h-1D-1W-1M); retracement setup R (M CHOCH against H) + with-trend W
  (H event, needs the retracement CHOCH first); live leg 50% POIs (OB / FVG / IFVG / MB with FVG) arm the aligned CHOCH
  (1M-1D, 1W-4h, 1D-1h, 4h-15m, 1h-5m, 15m-1m, 5m-1m), strong boxes; entries A-G (B + D ON), stop = leg swing + buffer,
  target leg Higher / R / whichever, one trade per setup, nearest order only, close and reverse; money of the OrderFlow
  strategy WITHOUT loss recovery; TheConnector JSON tag smcfs, never closeall; defaults H 1D / M 4h. 66 inputs (9 groups 'STRATEGY 1..9'); charts 1m / 5m /
  15m / 1h / 4h / 1D only (runtime.error otherwise; M below H, M not below the chart).
  Test bench saved in `tools/sfs_test/` (README). Results: engines = SMC file 0 diff (1m..1D); sweep check = separate model
  0 diff; strategy = separate rules (indep.py) 0 diff on 15 settings (before the tick rounding); fixes found by testing:
  close_entries_rule ANY, force close robust to a missing candle, exact sweep wait (f_probe), prices rounded to the tick,
  pause off-by-one. After the fixes: parser PARSED OK, declared before use, 0 inline warnings, 0 shadowing, ASCII, no CE10235,
  token models <= ~75,300, main body 5,259; reverse run 0 diff; force close 0 missed (1m gap minute, 15m 02:10).
  AFTER THE ROUNDING (final file): suite_ind2 18/18 settings 0 diff (incl. 3 force-close runs), suite_swp2 12/12 0 diff,
  planted 19/24 caught (misses = equality-only: tap and CHOCH on the same candle close, close exactly at the stop, a trade
  at exactly 0, late T+1 resolve (needs a missing candle while a check waits), probe_both (needs inverted levels);
  planted2.py re-tries 4 of them on longer windows - read tools/sfs_test/sfs/planted2.log / live2.log).
  planted2: the 4 re-tried on 1m 360k / 15m / 1h / 4h windows still 0 effect (those cases never occur in the data -
  checked by reading only); live2: 15m + 5m drawing every bar, max 9 lines / 293 labels / 3 boxes, 0 auto-deleted.
  DELIVERED 20 Dec 2026 with the explanation: defaults very selective (15m 2021-26: 5 trades, none after May 2023; 1h 2;
  H 4h / M 1h strong OFF 15m: 37; H 1h / M 15m all entries 1m 5 months: 25) - suggested H 4h / M 1h or H 1h / M 15m;
  history depth (H 1D on a 1m chart needs Deep Backtesting); NOT a profit test; not compiled by TradingView here.
  The OrderFlow strategy has the same 2 weak points (pause one day short: day-start decrement before the check; force
  close skipped when the 02:00 candle is missing) - offered to fix, waiting for the user.
- **NEWEST (19 Dec 2026): `SMC_OrderFlow_Strategy_by_EnthraX_v1.0.txt`** = the indicator below as a STRATEGY (user: 'fast, don't
  check too much'): same signals; market entry at the next open, stop / TP from the box (TP choice), risk fixed / % + lot step + max
  leverage, loss recovery Rule C (base + carried / split, carried = closed-equity high - now) + hard cap (clamp / start again),
  account floor 'only cap the risk' (most 3,000 / lock 50 / 10%), pause N losses / D days (Mon-Fri IST), daily loss limit, force
  close IST + Friday NY close, close and reverse, TheConnector JSON (tag smcof-xxx, never closeall); all OFF by default; 30 new inputs
  (STRATEGY 1-5 first, 216 in all); alertconditions removed. Checks ONLY: parser PARSED OK, declared before use, inline 0. Built by
  scratchpad sofs/build.py (inputs.pine + orders.pine) - gone in a new session. Not run on data, not compiled by TradingView.
- **NEW (19 Dec 2026): `SMC_OrderFlow_by_EnthraX_v1.0.txt`** = 'SMC OrderFlow by EnthraX v1.0' indicator: the SMC file's
  structure engine + Fractal FVG / OB points + order flow signals (CONT / PB / HTF PB). See Versions.
- **NEW SEPARATE STRATEGY (Dec 2026): `SMC_OB_FVG_Strategy_v1.0.txt`** = 'SMC Order Block + FVG Strategy' (TradingView only, no EA,
  no notes) built on the indicator `SMC_Market_Structure_EMA_v3.3.txt` - the user said 'forget the previous one' (v15.2 not used).
  See Versions 'OB + FVG Strategy v1.0'.
- **Latest version: v15.2** = `SMC_Structure_Strategy_v15.2.txt` (the complete TradingView file only - the user asked for "the
  strategy and the EA"; no noRSI_EMA copy, the C6 set needs the RSI) + `SMC_Structure_EA_v15.2.mq5`; NO notes. v15.2 = v15.1 + kill zones
  (section 9) + the C5 / C6 + RSI sets (section 4) - see Versions.
  Before it: **v15.1 for BOTH** = `SMC_Structure_Strategy_v15.1.txt` (complete) + `SMC_Structure_Strategy_v15.1_noRSI_EMA.txt`
  + `SMC_Structure_EA_v15.1.mq5`; NO notes (user). v15.1 = v15.0 + one box per zone / show all zones, zones of an old HTF leg
  go, a setup goes only when ALL its zones are gone, last zone only, order block type 2 / to the swing, MSS + its
  confirmation, every-other-day mode after a pause, force close on 1m only, every price distance off - see Versions.
  Before it: **v15.0 for BOTH** = `SMC_Structure_Strategy_v15.0.txt` (complete) + `SMC_Structure_Strategy_v15.0_noRSI_EMA.txt`
  (the same without the 4 RSI / EMA filters - the user asked for two TradingView files) + `SMC_Structure_EA_v15.0.mq5`; NO notes
  (user). v15.0 = v14.0 + HTF order block zone modes + 1-minute-only section 4 rules + news on 1m only, loss mark and
  favourable / against / auto modes removed, TradingView code made smaller (v14.0 failed the token limit) - see Versions.
  Before it: **v14.0 for BOTH** = `SMC_Structure_Strategy_v14.0.txt` + `SMC_Structure_EA_v14.0.mq5` (NO notes file -
  the user said it is not needed; the v13.1 notes still describe everything else). v14.0 = v13.1 + section 1 'Separate unit
  for each setting' + section 4 leg size and big signal candle filters, all OFF (see Versions). Before it: **v13.1** =
  `SMC_Structure_Strategy_v13.1.txt` + `SMC_Structure_EA_v13.1.mq5` +
  `SMC_Structure_v13.1_NOTES.txt` (new part + the two recipes + how to use + the v13.0 notes). v13.1 = v13.0 + new setup
  filters at the END of section 4, all OFF (see Versions). Before it: **v13.0** = `SMC_Structure_Strategy_v13.0.txt` +
  `SMC_Structure_EA_v13.0.mq5` + `SMC_Structure_v13.0_NOTES.txt` (one notes file: what is new + the old -> new settings map +
  the v12.0 notes). v13.0 = the v12.2 / v12.3 rules with the settings in 13 SECTIONS, the same order in both files (see
  Versions). From v13.0 the TradingView and EA version numbers are the same. Before it:
  TradingView v12.2 + MT5 EA v12.3 = `SMC_Structure_Strategy_v12.2.txt` + `SMC_Structure_EA_v12.3.mq5`
  (EA v12.3 = the v12.2 rules + a safe catch-up after sleep / no connection / restart + the signal audit LABELS on the chart;
  the user asked for the EA file ONLY).
  No notes / handbook for v12.1 / v12.2 / v12.3, as the user asked - the v12.0 notes + handbook still describe everything
  else; see Versions. EA v12.2 kept; v12.1 files kept (they hold the profit mark that v12.2 removed). Before them:
  **v12.0** = `SMC_Structure_Strategy_v12.0.txt` + `_NOTES.txt` + `_HANDBOOK.pdf` (v11.2 + group 39
  "RULE 3 - enter at the close of the signal candle", all OFF; option "only if the close is near the broken level",
  default 3; option "if the close is too far: fall back to RULE 1 / 2"; see Versions). v11.2 files kept.
- **MT5 EA: `SMC_Structure_EA_v12.3.mq5`** (v12.2 + safe catch-up after a gap, always on, no setting; MT5 part only, core
  unchanged: CatchUp / DropReached / FilledReal; RestoreSides now restores the setup number; audit labels on the chart, group
  44 InAudSz / InAudMax at the very END, 155 inputs) / `SMC_Structure_EA_v12.2.mq5` (v12.1 without the profit mark + ESeq SEQ_AS / SEQ_BS / SEQ_CS = 7 / 8 / 9 + group
  43 InSp1..InSpAdd at the very END; core StepBase(flPnl), money basNow) / `SMC_Structure_EA_v12.1.mq5` (v12.0 + ECap CAP_BASE
  = 3 + group 42 InLmOn / InLmAmt / InPmOn / InPmAmt at the very END; notes = the v12.0 EA notes) / `SMC_Structure_EA_v12.0.mq5` + `_NOTES.txt` (v11.1 / v11.2 files kept) = v12.0 rules in MQL5 (group 39 at the
  very END, after group 38; core r3Far / r3Fb / r3Use + side mktBar / cntR3 / cntR3Far / cntR3Fb; BkPlace(..., mkt): a rule 3 entry is a MARKET
  order at the next candle's first tick in touch AND pending mode, dropped if not filled on that candle; group 38 after
  group 41; core BufAt / LimAt / RoundTick; adapter PipAuto from symbol name, base / profit
  currency, SYMBOL_TRADE_CALC_MODE forex) + HEDGE mode (group 33 4th
  choice; money per side or shared) + group 40 (magic, touch / pending entries, broker clock FxPro UTC+2 EU
  DST, 20,000 warm-up bars, restart resume <= 5 bars via MT5 global variables, drawing). Same inputs /
  defaults as TradingView (groups 22 / 30 dropped). Core between `//==CORE-BEGIN==` / `//==CORE-END==` is
  plain code; checked in `tools/ea` (see its README): core vs simulator 105 runs identical (1 float tie),
  whole EA in a fake MT5 (tick per 0.01) = core to the cent over 5.75 years, 484 restarts identical. NOT
  compiled by MetaEditor yet (Windows only) - the user compiles (F7) and reports errors.
  Display (only draws, never changes a trade - checked on vs off + restarts): TradingView-style counter table
  (group 20: on/off, 8 positions, Small/Normal/Large, Full ~50 rows / Short ~15; MT5 rows on top: structure,
  HTF now, waiting setup, last signal, open P&L) and the higher timeframe drawn in purple (group 40: HTF
  BOS* / CHOCH* levels, EQ line, last 50 HTF CHOCH / BOS marks; 0 = none). Table counts start at EA start.
  **Group 41 (EA only, both OFF by default)**: news windows from MT5's built-in economic calendar (currencies
  "USD", High / High+Medium, 10 min before / 20 after, closes per group 25 "When a window starts", calendar
  holidays added when group 29 "Trade on US holidays" is OFF; master group 25 ON; intraday only) and
  "No NEW trades N hours before news" (default 1 h; calendar + group 29 releases; cancels the waiting order,
  skips signals, open trades run on). Live: reads now-3d..+35d every hour; calendar times -> UTC by the clock
  rule or today's offset, picked by US 08:30 NY releases. Tester has no calendar: user saves
  Common\Files\SMC_calendar.csv once live ("save the calendar to a file" ON; 2020-01-01 .. +60 days, UTC;
  columns utc,text,cur,imp,type,name); without the file a tester run with the calendar ON fails at init.
  Checked (tools/ea: calgen.py, calflags.py, calexport.py, caltests.py): OFF = byte-identical outputs; export
  exact; whole EA (file / live both clocks / hedge / restarts / EUR / calendar not answering) = core; Python
  separate calc (calflags.py + porthp.py `pre` flags) = core, 1m and 15m.
  Table "TODAY'S NEWS" rows (input "Show today's news in the table", default High+Medium, display only, works
  with the windows OFF): IST time, HIGH/MEDIUM, name, countdown, F forecast, after release A actual + MT5's
  "good / bad for USD" (impact_type); live re-read every 10 min (1 min after a release until the actual is in);
  the file has 3 more columns (result, forecast, actual).
  Forex Factory not used (WebRequest + this week only). Real MT5 calendar NOT tested yet.
- Work branch: `claude/tradingview-alerts-market-structure-53wugf` (push there; no PRs unless asked).
- Build / test tools: `tools/` (see `tools/README.md`).

## The user's working rules - always follow
1. **Before creating any new file, confirm with the user first** - say what the problem is and how you
   will solve it.
2. **New versions:** the user describes features one by one. For each: restate it in simple English,
   give a numeric example, ask the open questions (with your suggestion). At the end list every
   confirmed feature and **ask for WRITTEN permission** before building.
3. Every version:
   - ASCII only; the version comment on **line 2**;
   - new settings go at the **END OF THEIR SECTION** (user's choice after v13.0 - keeps the 13 sections together;
     TradingView users add each version as a NEW script or reset the settings, the EA keeps names so .set files
     load); new features **OFF by default** so the old behaviour is unchanged; extra dropdown choices go at the
     end of the list;
   - a **notes file** (plain English, one heading per feature, new part first with lines <= 78
     chars, then "EVERYTHING BELOW IS FROM THE vX NOTES" + the previous notes);
   - a **handbook PDF** (part 1 = what is new, part 2 = the v8.3 handbook pages 2..end);
   - **live must match the backtest** (higher timeframe from the last CLOSED candle, counts by entry
     time, etc.).
4. Checks before delivering: parser (`tools/parsechk.py`), settings count / order, declared-before-use,
   no name clashes, simulator "feature OFF = identical to the previous version", and each feature's
   rule checked against a SEPARATE calculation. Say clearly that the parser is not the TradingView
   compiler.
5. Git: `git -c user.email=punit7870@gmail.com -c user.name=Punit commit ...`; end commit messages with
   the Co-Authored-By / Claude-Session lines from the system prompt; no model names in commits.
   **Keep `main` updated with every new version** (the user's wish): after pushing the work branch,
   also run `git push origin HEAD:main` (a fast-forward of the same commit). `main` is meant to be the
   repository's default branch - the user switches it in GitHub Settings (this session's proxy cannot
   change repository settings). The other branch `claude/pine-script-smc-review-tdosam` is a
   different project (Market Structure indicator v15.x) - never merge it into `main`.
6. Be honest: correct earlier mistakes openly; 3 months of data is not enough - say so; never promise
   profit.

## Security rules - keep them exactly
- The **TheConnector access key** stays private: never ask for it or post it; it goes only into
  TradingView's webhook URL `https://webhook.theconnector.fr/YOUR_ACCESS_KEY`.
- Never paste TheConnector dashboard's static sample message.
- Alert message is ONLY `{{strategy.order.alert_message}}`, condition **"Order fills only"**.
- The strategy **never sends closeall**.
- Never put the MetaApi token, SECRET, MT5 password or a Telegram bot token into files, chat or
  screenshots.

## The user's current settings (as told in chat)
CHOCH only, RULE 1 + RULE 2, pullback 25%, target 3R, close and reverse OFF, entries 06:00-23:00 IST,
force close 02:00, weekend flat, account 10,000, base risk 50, Max leverage 100, Properties
leverage 300x. Loss recovery: used Rule C+ with cap 100,000 (emptied a 2023 backtest) - advised **Off**.
Recommended floor: "On - only cap the risk", 2,000 / 50% / 2.5%.

## Versions (short)
- v8.3 base; v8.4 trade direction (LONG / SHORT copies); v9.0 ideas a-g (group 34); v9.1 cancel a waiting
  order on a new same-side BOS, new Rule A, "Stop permanently" default.
- v10.0 Rule A / B / C never below base; v10.1 A+ / B+ / C+ (total below 0); v10.2 "loss recovery counts
  from" (whole history / when live / a date); v10.3 split the loss over N trades; v10.4 account floor +
  profit lock (group 35).
- v11.0: group 36 pause D days after N losses in a row (Mon-Fri, every day for crypto / 24-7); "higher
  timeframe favourable" choices; group 37 higher-timeframe equilibrium first (each HTF CHOCH / BOS closes
  the gate, a touch of the % opens it).
- v11.1: "against the higher timeframe" choices (rule 1 only); "auto" choices (against the HTF until the
  equilibrium touch, then with it).
- v11.2: group 38 "Stop buffer unit" (4 inputs at the end, 122 total): Price (as now) / Pips / % of price; pips 10, %
  0.02, pip size 0 = auto (gold 0.10, silver 0.01, BTC 1, ETH 0.10, forex 0.0001, JPY 0.01, else 10 x mintick); %
  = of the CHOCH* level; rounded to mintick; group 24 min / max stop read in the same unit (pips, or % of entry);
  trailing stop uses it; table row 47. Pine f_stBuf / stPipSz; sim port112 buf_at / lim_at (tools/patches/sim112.py).
- v12.0 (user asked, permission "just build it", NO profit test - user declined to spend tokens). REDONE once: the first
  build (4 inputs: RULE 3 / RULE 4 = entry-to-stop limits 3 - 30, skip / fall back) misread the user. What they meant:
  group 39 (4 inputs at the end, 126 total, all OFF): stR3On "RULE 3 - enter at the close of the signal candle"
  (market at the signal close = fills next open, wherever it closes; rules 1 / 2 unused; HTF filters apply, no
  agreement needed); stR3BrkOn "only if the close is near the broken level" + stR3Brk 3.0 = the most the close may be
  beyond the pivot the candle broke (_piv: stCeilPrev long / stFlorPrev short; unit of group 38 like group 24,
  f_stR3Lim); too far = skip, or with stR3Fb "if the close is too far: fall back to RULE 1 / 2" (asked after the
  redo) the normal rule 1 / 2 setup (_r3Fb = _r3Far and stR3Fb and (stR1On or stR2On); _r3Use = stR3On and not _r3Fb
  -> keeps the v11.2 _use / stRule). R1+R2+R3 = rule 3 then 1 / 2; only R3 = rule 3 or skip.
  "Skip if the stop is CLOSER / FURTHER than" = the EXISTING group 24
  inputs (0 = off), already for rules 1 / 2 / 3 - nothing new. stRule 3 = market; one chance (stMktBar; cancelled if
  not filled the next bar, or 2 bars when reverse closes an opposite trade first); stEnt = close; strategy.entry
  limit = na; table row 48; audit "R3 ARMED" / "SKIP - RULE 3: close X beyond the broken level".
  Sim: port120.py / porthp.py r3On / r3BrkOn / r3Brk / r3Fb + pbSwp2 (tools/patches/sim120.py). Checks (cctests.py): OFF
  byte-identical (sim 4, core 5 x 5.75 y, whole EA 2 x 1 y); Python = core 26/26 settings 2021-26 (12 with the fall
  back); 54,348 market entries + 762 fall-back trades (rule 2 pivot / rule 1 pullback level from the engine) checked
  separately; fall back with R1 = R2 = off = no fall back, identical; whole EA = core 8/8; 484 restarts identical (3).
  Parser PARSED OK. Side numbers (recovery off, user settings, 2021-26, NOT a profit study): r3 -11,312 (1,943 tr),
  r3 + near 3 -11,572 (1,857), + fall back -11,693 (1,909; 74 fell back); v11.2 -11,253 (1,844).
- v12.1 (user asked; ONLY the two strategy files, no notes / handbook; NO profit test). First built "without the profit rule"
  (I misheard: the user had said WITH it) - the profit mark (4.) was then added to the same v12.1 files:
  1. HARD CAP 4th choice (end of the list) "Start again from the base risk (forget the losses)" (EA CAP_BASE = 3): next risk >
  cap (the old test, after split) -> if carried > 0.005: seqLoss = seqTot = 0, capOn false; risk = min(base, cap); never halts.
  2. group 42 (Pine + EA, end): stLmOn "Start again from the base risk when the losses carried reach" + stLmAmt 300: after the
  closes are counted, carried >= amt - 0.005 -> seqLoss = seqTot = 0 (stCntLm); all six rules; recovery Off = nothing.
  3. Pine only, group 41 (before 42): stPreOn "No NEW trades in the hours before news (group 29 US releases)" + stPreHrs 1.0
  (0.1-24) = the EA's PreHit: today + tomorrow f_auDay (stAuN1..4), time_close < T and time_close + bar > T - hours; needs
  news master + group 29 ON + intraday; in stGo (cancels waiting orders, skips signals, open trades run on); audit / BLOCKED
  NOW "news soon - no new trades". Table rows 49 / 50 (51 rows). Pine 130 inputs, EA 145.
  4. group 42 (after the loss mark): stPmOn "Start again from the base risk once this much is won back" + stPmAmt 200 (EA
  InPmOn / InPmAmt): stCarPk = the most carried in the current losing run (0 when nothing carried; cleared by every reset:
  cap Base, Day reset, loss mark); after the closes (after the loss mark): carried > 0.005 and stCarPk - carried >= amt -
  0.005 -> seqLoss = seqTot = 0 (stCntPm); then stCarPk = carried <= 0.005 ? 0 : max(stCarPk, carried). Pine 132 inputs,
  EA 147; table row 50 = "BACK TO THE BASE - loss / profit mark (group 42)".
  (Why "won back": Rule C is already at base at a new high, so "the account made $200" would change nothing.)
  Tools: patches/patch121.py, ea121.py, sim121.py (port121.py; porthp capAct "Base", lmOn / lmAmt); ea/rbtests.py. Checks:
  OFF byte-identical to v12.0 (core 5 x 5.75 y, whole EA 2 x 1 y; porthp 2 + port121 3 months); Python = core 28/28;
  separate risk replay from the closed trades 20/20 (every order's risk; 18-1,216 cap resets, 16-250 loss-mark resets,
  23-91 profit-mark resets);
  Pine pre-news written out from the Pine = calflags.py 6/6 (1m 0.5 / 1 / 2 / 24 h, 15m 1 / 2 h); whole EA = core 8/8
  (shared hedge WITHOUT the loss pause - with it, same-candle closes of the two sides are ordered by tick in the EA and
  by candle in the core -> pause can differ; pre-existing, also v12.0; big Rule C sizes in shared hedge also differ via the
  leverage cap on live equity); restarts 484 identical (3). Parser PARSED OK. Side numbers (one 10k account from Jan 2021,
  user settings, Rule C split 3, lev 100): cap 200 'start again' emptied 19 Aug 2022 (482 trades); loss mark 300 emptied
  13 Apr 2023; profit mark 200 alone emptied 10 May 2022 (440 trades, risk up to 1,356 - it does not limit the risk).
- v12.2 (user asked + answered 7 questions; ONLY the two strategy files; NO profit test): built from v12.1 as it was BEFORE
  the profit mark (git ec60510 files, so the profit mark is gone: Pine 132 -> 130 + 8 = 138 inputs, EA 147 -> 145 + 8 = 153).
  'Loss-recovery sizing' + 3 choices at the end: "Rule A split / Rule B split / Rule C split (X, the base grows with the profit
  - group 43)" = Rule A / B / C (loss since the high, split, cap, loss mark all as before) but the BASE = max(base risk,
  min(step base, hard cap)); step base = OPTION 2 (the user's choice): the step AMOUNT / its parts, not the actual profit, so
  a loss never makes the next base bigger; profit = stFlPnl (counted closed trades, never reset). Group 43 (8 inputs, user
  left the steps after 1,000 to me): step 1 200 / 3, step 2 500 / 5, step 3 1,000 / 8, then every 500 more (stSpInc) one more
  part (stSpAdd 1): 66.67, 100, 125, 166.67 (1,500 / 9), 200 (2,000 / 10), 227.27, 250, 269.23, 285.71, ... 312.50 (5,000 / 16),
  384.62 (10,000 / 26); always rising, never reaches 500 (500 / 1). Next risk = max(step base, Rule A / B / C ask). The step
  base is clamped to the cap so it never triggers the cap action itself; the cap's 'start again' gives min(step base, cap).
  Pine f_stStep / stSplitM / stBaseNow, table row 51 "PROFIT STEPS"; EA StepBase / basNow / SpTxt; seqPlus = 4..6 only.
  Tools: patches/patch122.py, ea122.py, sim122.py (port122.py; porthp seqMode As / Bs / Cs, sp1..spAdd, step_base);
  ea/sptests.py (rbtests.py lost its profit-mark settings). Checks: OFF byte-identical to v12.1 (core 7 incl. cap reset +
  loss mark, whole EA 2; porthp 2 + port122 3 months); Python = core 18/18; every order's risk replayed separately 12/12 (121-611
  orders on profit steps each); steps with Rule C = C, C split with no steps = C; whole EA = core 5/5; restarts identical (2).
  Parser PARSED OK. Side number: user 1m settings, Rule C split, one 10k account from Jan 2021 = empty 3 Mar 2021 (profit
  never reached 200 - the steps never started).
- v12.3 (MT5 EA ONLY, user asked after a real case: the laptop slept; at the wake-up MT5 opened a buy AND a sell at once, and a
  CHOCH right after was not traded). Cause: up to v12.2 every missed candle was handled as live (ProcessBar + ExecuteAll each):
  entries of old candles went out at today's price, and a trade opened during the catch-up was invisible to the next missed
  candles (GatherIO(tEnd) ignores positions opened after tEnd) -> buy + sell; those open trades then blocked the new CHOCH.
  v12.3 (always on, no setting, core unchanged = same harness binary): OnTick with 2+ missed candles -> CatchUp: the missed
  candles are processed WITHOUT trading; before each, DropReached drops a side whose waiting entry was reached in that candle
  (a rule 3 market entry always) unless the broker filled it (FilledReal: open position, or an IN deal with that comment in
  the last 10 days); then the forming candle so far (iHigh / iLow(0); only when TimeCurrent() > t0 or high > low, so a wake at
  a candle's first price fills like TradingView's open); then ONE ExecuteAll (exits, stop moves, setups still waiting) +
  SaveState. One missed candle (the normal new bar) = the old path, unchanged. The TryInit restart tail uses the same CatchUp.
  Live only: waits up to 60 s for SERIES_SYNCHRONIZED after a gap (missed candles still downloading). Old slip found and fixed:
  RestoreSides did not restore g_side.seq when a restart kept a waiting setup (seq back to 0 -> comments reused; FilledReal
  could match an old deal). Log lines: "SMC EA: setup L12 dropped - its entry 4105.00 was reached while the EA was offline
  (candle ...)", "N candle(s) missed ... - read without opening trades". Entries reached while asleep are LOST (no late entry):
  the EA cannot copy TradingView's fill then - so the EA and TradingView differ after every sleep; sleep Never / a VPS.
  Tools: patches/ea123.py; mt5sim.h iHigh / iLow (forming candle so far), sim::onDrop hook, sim::printTo; mql2cpp.py array
  parameters + the hook; simmain sleepEvery / sleepMin / sleepMax / sleepSeed / sleepRestart / wakeLog / dealsOut / dropLog /
  verbose; ea/sleeptests.py. Checks: no sleep = v12.2 byte-identical (19 settings + 8 earlier; 484 restarts, 8 settings);
  sleeps 1-600 candles in 19 settings (touch, pending, reverse, rule 3, fall back, hedge, shared Rule C split, 15m, restart at
  the wake-up): v12.2 2-140 entries at the wake tick and buy + sell together up to 54 times; v12.3 0 / 0; every catch-up worked
  out separately (candles, high / low, drops) - 0 differences; the 02:00 force close never skipped. Restarts (238, 3
  settings): every deal incl. the setup number = no restarts (v12.2 only 227 of 453 numbers right). NOT compiled in MetaEditor.
  v12.3 also (user: "audit label ON in MT5 shows no labels"): up to v12.2 'Signal audit' (InAudit, group 20) only wrote the
  Experts journal - by design then, never drawn. Now (MT5 part, display only): BkNote -> AudNew (a CHOCH / BOS note "sg: ...")
  = an OBJ_TEXT at the signal candle (buy: its low, ANCHOR_LEFT_UPPER; sell: its high, ANCHOR_LEFT_LOWER), named g_AP + side
  + "_" + candle time (g_AP = "SMCA" + magic + "_" + symbol + "_", NOT deleted by a restart / parameter change, deleted on
  remove / account / chart change or when the audit is off); AudEnd adds FILLED / CANCELLED ... to the side's last ARMED label
  (g_audCur / g_audSeq; RestoreSides gives a kept setup its label back); AudRef = the broker side (SKIPPED - price past the
  stop or target, REFUSED BY THE BROKER). Tooltip = "sg  HTF up/dn/-/off" + one line per step (time, 2 spaces, text); chart
  text <= 63 characters (the MT5 limit): sg HTF | step > step, else sg | steps, else sg | last, else cut "...". Colours by the
  last step, dark / light chart (CHART_COLOR_BACKGROUND): armed DodgerBlue / MediumBlue, filled Lime / Green, cancelled or
  skipped Orange / DarkOrange, SKIP Silver / DimGray, refused Tomato / Red. Hedge: the long side labels buy signals, the short
  side sell signals. Group 44: InAudSz (Small 7 / Normal 9 / Large 11 default / Huge 14 pt), InAudMax 200 (newest kept, 0 = none).
  Live (and visual tester) only; history before the EA start has no labels (it is read dry). The journal line time is now the
  candle's (g_audT); a drop after a sleep says "CANCELLED - entry reached while the EA was offline" at the reached candle.
  Tools: mt5sim.h object store (ObjectGetString / ObjectsTotal / ObjectName, chartBg), simmain audit / audSz / audMax /
  chartBg / printLog / objDump / objPrefix (HAS_AUDLB from mql2cpp), ea/audtests.py. Checks: trades labels on = off (touch,
  pending, hedge); labels after 238 restarts = none; every label rebuilt separately from the journal + bars in 8 settings
  (dark / light, Small 50 kept, Huge rule 3, longs only, hedge, sleeps) - 0 differences.

- v13.0 (user asked: "reorganize both files, settings of a section together, better section names, % settings for every
  market, optimize, fix bugs"; answers: yes to all my suggestions = one box per distance, today's defaults + a settings
  map, the hedge option OFF, EA + TV + one notes file, no handbook). Rules that trade did NOT change.
  13 sections, same order in both files: 1 MARKET & UNITS (unit + pip size), 2 SIGNALS (take trades on, HTF, engine rules),
  3 ENTRIES (rules 1 / 2 / 3, entry handling, direction + hedge, reverse, max open, cancels), 4 SETUP FILTERS (closer /
  further, HTF filter, premium / discount, equilibrium), 5 STOP & TARGET (buffer, R, liquidity, partial, step / BE, trail),
  6 POSITION SIZE (+ stacked BOS risk), 7 LOSS RECOVERY (+ loss mark, profit steps), 8 ACCOUNT PROTECTION (daily loss,
  trades / day, drawdown, floor, profit target, day pause, days pause), 9 TRADING HOURS & WEEKEND, 10 NEWS (all of it; EA
  calendar), 11 COSTS (commission, spread), 12 BROKER (TV webhook + TheConnector / EA magic, exec, slippage, clock, history),
  13 DISPLAY. Pine group names gx01..gx13; inputs moved to the TOP of the script (after strategy()), nothing else moved.
  ONE stop buffer box (stSlBuf / InSlBuf) read in the section 1 unit (stBuPips / stBuPct, InBuPips / InBuPct gone): pips =
  RoundTick(slBuf x pip), % = RoundTick(level x slBuf / 100); the spread for sizing also in the unit (f_stSprd / SprdAt).
  TV 136 inputs, EA 154 (EA names unchanged -> .set files load; TradingView keys saved settings by POSITION -> add v13.0 as a
  NEW script or Defaults -> Reset settings). Pine runtime.error if unit % and buffer or spread > 10. Ideas a-g lost letters.
  EA only: InHgBase (section 3, OFF) "hedge + shared: a trade opened while the other side chases the loss risks only the base"
  (CSide chaseOrd / chasePos / hbSeen / cntHgB; SideChasing(); chaseOrd = !hb && riskNow > basNow; a fill makes chasePos;
  cleared when the side has no open trade; same candle: long side first; saved in GVs co / cp / hs). EA faster drawing: table
  cells cache (TblMem g_tm, slots) + lines / texts set style / width / ray / size / anchor once (display ON 32.9 -> 22.0 s CPU
  per year in the fake MT5; trades identical). Bugs fixed (EA CheckInputs): unreadable window time was ignored silently
  (WinOk), negative slippage = unlimited, negative magic, negative resume / marks. All 'group N' texts -> 'section N'.
  Tools: patches/pine130.py, ea130.py + ea130_inputs.txt; ea/v13tests.py (same <v12.3 folder> = every saved tools/ea setting
  v12.3 vs v13.0 byte-identical; hgb = OFF identical + separate replay of the order log, harness option ordLog; rs = restarts);
  extract.py / mql2cpp.py define CORE_V13 / EA_V13 (harness / simmain map old buPips / buPct keys into the one box);
  notes/build_notes130.py (+ v130_head / tail / checks). Checks: parser PARSED OK; TV structure + body diff = only intended;
  hgb 9 settings OFF = v12.3, replay 39,417 orders / 3,590 at base 0 wrong (2 half-lot ties), EA = core 4/4, 484 restarts =
  none; effect (1M test account, 1 y): deepest drop smaller in 5 of 7 (C 1:1 21,946 -> 12,218), bigger in 2 (rule 3, C+),
  profit a bit lower in 6 of 7. Same test: 222 of 222 saved tools/ea settings byte-identical v12.3 vs v13.0.
  Next versions: the user chose 'new settings at the END OF THEIR SECTION' (rule 3 updated).
- v13.1 (user: "build v13.1 with the C5 filters and RSI filter and all other suggestions that can be implemented"; then RSI /
  EMA filters for a lower AND a higher timeframe, all OFF; then "ONLY 1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M timeframes"). No preset
  dropdown (recipes in the notes instead); dip-buyers NOT built (separate files, a later step if the user asks).
  26 new settings at the END of section 4 (TV 136 -> 162, EA 154 -> 180): stMnPct / InMnPct min stop % of the ENTRY (any unit,
  checked at placement with dOk -> cntSkip + cntX[8]); stFstOn / InFstOn skip the first setup of the day (session-tz day of the
  bar CLOSE; checked LAST in XSkip so a setup another filter skips is never 'first'; per side; EA keeps fstDay in GV 'fd' over
  restarts; the EA's start day does not know earlier setups); stYdOn / InYdOn (signal close below yesterday's low = no buy, above
  its high = no sell; day = New York trading day of the bar OPEN, new day 17:00 NY: DayNy = floor((NyLoc(t) - 61200) / 86400));
  stLegMin / InLegMin (bars from the CHOCH* pivot EN.flr.x1 / cel.x1 = Pine florS.x1 to the signal bar < N = skip); stTdOn +
  stTdAtr 0.15 (d * (close - today's open) < X * mean(H - L of the last 14 complete NY days) = skip; not ready = pass; EA
  WarmBars() = max(InWarm, 17 x 1440 min of bars) when ON); RSI L / H (tf, len 14 / 2, rule Pullback / Momentum, level 50) and
  EMA L / H (tf, rule price vs EMA / fast vs slow, len 200, fast 50): tf list ETfF = 1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M (defaults L
  1m, H 1h); a tf not above the chart = the chart's own candles incl. the signal bar; above = the last CLOSED candle before the
  bar's own (Pine request.security(expr[1], lookahead_on); EA CInd fed by FeedInd from CopyRates like FeedHtf, 3,000 candles
  seeded at TryInit; harness IndKeyH on the broker clock: weeks from Sunday 00:00, months from the 1st). RSI = ta.rsi (Wilder,
  SMA seed); EMA starts at the first close. Not ready = pass. Order in XSkip: today, yday, leg, RSI L, RSI H, EMA L, EMA H, first.
  Audit 'SKIP - ...' texts; table rows 52 / 53 (TV, table 54 rows) / 2 EA rows (XTxt / XNowTxt). Tools: patches/pine131.py,
  ea131.py; ea/v131tests.py (sep / ea / rs), v131sep.py (separate copy of the v13.0 core + Python RSI / EMA flags); mt5sim.h
  PERIOD_M3 / M30 / H2 + W1 Sunday-aligned + MN1 calendar months (fix); extract.py CORE_V131 / mql2cpp.py EA_V131; m5.bin / h1.bin.
  Checks: parser PARSED OK; OFF = v13.0 (v13tests same: 222/222 byte-identical); separate 24/24 identical (1m / 5m / 15m / 1h charts, all tfs);
  whole EA = core 10/10; restarts 484 x 4 identical. Effect (real costs, 2021 - Oct 2026, 50 risk): C5 1R +933 (360 tr; 40/40
  noisy feeds, median +953); C6 1R +1,061; C6 + RSI H 1h(2) pullback 50 +2,006 (406 tr; 40/40 feeds, median +1,629, worst
  +1,147). No other RSI / EMA (1m .. 1M) beat these; EMA filters cut the plain-settings loss (15m EMA 50 -1,606, 1D 20/50 -2,109)
  but all still lost. Notes: tools/notes/build_notes131.py (+ v131_head / results / rsires / emares / checks).
  **v13.1 FIX (15 Oct 2026, same file names, 2 user reports)**: TradingView refused the first v13.1 with CE10295 "The main body
  of the script is too long. Try wrapping code in functions" (main body grew 22,085 -> 24,429 tokens; scratchpad ce/outline.py
  counts top-level statements incl. their blocks, functions excluded). Fix 1 (pine131.py step at the end): 3 display-only blocks
  into functions - the stats table, the last-candle structure / equilibrium lines (f_lastDraw() returns 14 lines / labels as a
  tuple, assigned to the globals in the old last-bar if), the structure alert queue (f_almQueue(), both 'if almOk' blocks,
  array.push to almQC / almQB, called every bar). Then TradingView: "The f_stTable function uses 357 external elements. The
  limit is 254. External elements are values returned by request.*() calls, inputs and parameters (int, float, bool count 2)"
  = TradingView compiles to the JVM (255 parameter slots per method; main body = one method, 64 KB). IN PRACTICE EVERY GLOBAL
  VARIABLE a function reads counts (directly + through the functions it calls), int / float / bool / untyped numeric 2, string /
  color / line / label / table / array 1, + its parameters: scratchpad ce/ext3.py gives exactly 357 for that f_stTable. Fix 2:
  the table is created in the old block and its rows are written by f_stTab1..4(table _t) (split before row 18, 'int ny0', the
  v10.4 floor comment): 65 / 100 / 74 / 164; f_lastDraw 180, f_almQueue 86, all old functions <= 76. Main body 19,909 tokens
  (v13.0 22,085). Script check: no global assigned inside the new functions; no ta. / request. / history inside; the table text
  is the old text (stTbl -> _t). Parser PARSED OK; 162 inputs same order; 7 request.security calls.
  Fix 3 (TradingView then: CE10117 "Compiled code contains too many tokens: 104405. The limit is 100256"): pine131.py final
  step = manual() + slim() + inline_consts() + slim() (code inside pine131.py, prototypes in scratchpad ce/: slim.py, manual.py,
  dangling.py): removes the old Market Structure indicator parts switched OFF by fixed values (structure alerts: queue, slots,
  sender, retracement-alert trackers mLvl / iLvl / nLvl + *RetFired; pivot / sweep / IDM marks; bgcolor; internal / inner
  equilibrium lines; f_innStrong; the HTF function's inner tier + evOut / inOut / nnOut - f_tfTrC reads 4 values), every 'if'
  false from constants alone, unread values / functions; then writes each fixed global value where it is used (137). Kept:
  mAnch / mOrig (rule 1), the internal tier of f_tfPack (iCe / iFl feed tkAH / tkAL when pbSwp2 is ON). Checks: no new
  dangling names (used-but-undeclared set unchanged); f_tfTrC to the end (1,576 lines: all trading code) identical except the
  4-value tuple; 162 inputs same order; parser PARSED OK. Estimated compiled tokens = 104,405 x source tokens / 34,058 (fix2):
  final 29,795 -> ~91,300 (v13.0 ~96,400, v12.2 ~96,400); main body 17,574; largest function 164 external elements.
  RULE FOR FUTURE VERSIONS: before delivering any Pine file check ALL THREE TradingView limits with these scripts (main body
  < ~20k tokens, every function < ~200 external elements, compiled tokens estimate < ~95k) - the parser cannot see them.
  (v15.0: + `python3 tools/ea/pineorder.py file` = every function / type / global declared before its first use.)
  EA: MetaEditor 0 errors / 2 warnings "declaration of 'k' hides member" (XSkip RSI / EMA loops vs CSide member k) -> loop index
  j (ea131.py); harness + simmain byte-identical. EA compiled by the user.
- v14.0 (user asked, answered every question, "give the version number 14.0 to both", "just give me the files", NO notes; NO
  profit test). Both files, 14 new settings each (TV 162 -> 176, EA 180 -> 194), all at the END of their section, OFF / 0:
  1. Section 1 unit: 4th choice "Separate unit for each setting" (EA BU_SEP = 3). Then the stop buffer, skip closer / further,
  rule 3 distance and spread each use their OWN unit dropdown (Price / Pips (auto per market) / % of price; EA enum EUnit) + ONE
  box, at the end of their section; skip closer / further share ONE dropdown with 2 boxes (the user's wish). The old 5 boxes are
  ignored in that mode. Inputs: section 3 stR3U / stR3V (InR3U / InR3V, % of the close, default 3.0); section 4 stSkU / stSkMin /
  stSkMax (InSkU / InSkMin / InSkMax, % of the entry); section 5 stBfU / stBfV (InBfU / InBfV, % of the CHOCH* level, rounded to
  the tick like before); section 11 stSpdU / stSpdV (InSpdU / InSpdV, % of the price). % buffer / spread > 10 = error.
  Core: CSet uBf / uSk / uR3 / uSp (Derive(): = buMode unless buMode 3; the adapter sets them + the values in mode 3);
  LimAt(int u, double v, double ref); BufAt / SprdAt read uBf / uSp. Pine: stBuSepM, f_unN, stUBf / stUSk / stUR3 / stUSp,
  stBfX / stMnX / stMxX / stR3X / stSpX (the box in use), f_unPx, f_unTxt.
  2. Section 4 LEG SIZE (always its own unit, any section 1 unit): leg = d x (broken level - CHOCH* level) = the pivot the signal
  candle closed beyond (EA piv = g_ceilPrev / g_florPrev, Pine _piv = stCeilPrev / stFlorPrev - the same level rule 2 / 3 use)
  to opl (flr / cel price = the stop level), NOT the candle's close (the user's definition). stLzU / stLzMin / stLzMax (InLzU /
  InLzMin / InLzMax; % = of the CHOCH* level); skip if leg < min - tick / 2 or > max + tick / 2; no broken level = pass; min >
  max = error. Checked separately from skip closer / further (both must pass - the user's example: leg 10, pullback 50%, stop
  under 8 -> skipped by 'closer').
  3. Section 4 BIG SIGNAL CANDLE: stBcU / stBcMax (InBcU / InBcMax; % = of its close): signal candle high - low > max + tick / 2 ->
  skip that setup (no trade on that leg); only the signal candle; the next CHOCH / BOS is judged again.
  Order in XSkip (EA) / the Pine chain: v13.1 filters, then leg, then candle, then 'first of the day' (still last). Counters
  cntX[9] leg short, [10] leg long, [11] candle (Pine stCntX9..11); table row 52 / EA row "(v13.1 / v14.0)"; audit "SKIP - leg
  6.00 (broken level 4006.00 to the CHOCH* level 4000.00) shorter than 8.00" / "SKIP - big signal candle 14.00 (most 10.00)".
  EA XSkip(d, piv, opl); TkS() = price text with the tick's decimals.
  Tools: patches/pine140.py (patched on the FINAL v13.1 file), ea140.py; harness / simmain keys buMode 3, bfU / bfV, skU / skMin /
  skMax, r3U / r3V, spdU / spdV, sprd (harness spread for sizing, 0 = before), lzU / lzMin / lzMax, bcU / bcMax (CORE_V14 /
  EA_V14); extract.py adds a test hook to the harness copy (xsLog: every XSkip call with bar, side, d, piv, opl); ea/v14tests.py.
  Checks: TV parser PARSED OK; TV limits main body 18,190 tokens, largest function f_stTab4 187 external elements, compiled
  tokens estimate ~94,200 (v13.1 ~91,300 compiled fine; limit 100,256); inputs old order kept, new ones at the end of their
  sections (both files); OFF = v13.1 byte-identical (222 saved settings, v13tests same); equiv 5/5 byte-identical (separate
  units in price / pips / % = the old unit; mixed = old way; old boxes set wrong to prove them unused); separate Python
  recalculation of every leg / candle / first-of-day decision from the logged levels + bars: 10 settings, ~65,600 decisions,
  all agree; whole EA = core 4/4 to the cent + 15m pending / touch same trades with one entry 0.31 better in the EA (1-minute
  jump over the limit inside a 15m candle - v13.1 identical, pre-existing); restarts 484 x 2 identical.
  OLD BUG FOUND + FIXED in v14.0 (MT5 part only, core unchanged): a restart or a settings change (both reload the EA) inside a
  candle right after a TOUCH fill sent the same entry again (duplicate trade) - the waiting order came back from the state saved
  at the last close; 1 case in the first v14.0 restart test (1m), 3 of 81 setups on 15m touch with ~2,450 restarts a year in
  v13.1 (since v11.1; earlier restart tests missed it by luck). SendMarket now sends only while the core still has that setup
  waiting (g_side dir != 0, same seq - else the book entry goes off) and not when FilledSince(comment, g_curOpen) finds an open
  position / IN deal of it in this candle. v14tests dup: v14.0 0 duplicates; 15m touch 2,453 restarts = no restarts. Also the
  journal line "SMC EA v12.3 ready" -> "v14.0 ready". NOT compiled by TradingView / MetaEditor yet (the user does).
  **v14.0 TradingView then FAILED CE10117 (100,771 tokens > 100,256) -> fixed in v15.0 (smaller code).**
- v15.0 (user: "build v15.0 with your suggestions ... both the meta ea and the tradingview file ... two tradingview files, one
  complete and one without the rsi and ema feature"; no notes; NO profit test). 3 files: SMC_Structure_EA_v15.0.mq5 (194 -> 202
  inputs), SMC_Structure_Strategy_v15.0.txt (176 -> 184), SMC_Structure_Strategy_v15.0_noRSI_EMA.txt (164 = minus the 20 RSI / EMA).
  ZONE BOX (user's last request, added before delivery; display only): the zone a with-HTF chart signal came from (the
  ZnAllow pick at the freeze point, BEFORE the visit is closed; any with-HTF signal, traded or not) is drawn as a box from the
  zone's candle (OB candle / first of the 3 FVG candles; the CHOCH* line: its first touch) to the signal candle, green = buy
  zone, red = sell zone, text '1h order block' / 'M15 FVG' / 'HTF CHOCH* line'; setting stZnBox / InZnBox (ON) at the END of
  section 13; TradingView keeps 50 (max_boxes_count default), the EA 50 (g_P + "Z" + n, + text n"t"; redrawn by the warm-up).
  Core: ZRec t0 / tt, ZnCandle(j, t, ...) with the candle open time (UTC; adapter SrvToUtc), g_znCt ring, ZnBox(d) -> g_zbOn /
  g_zbD / g_zbTf / g_zbK / g_zbTop / g_zbBot / g_zbT0 / g_zbT1; adapter DrawZnBox (OBJ_RECTANGLE, fill, back, tooltip + text).
  Pine: f_znReq + time[3], time[ku], time[kd] (13 values), Zn.t0, zL[3] = line first touch, f_znAllow 5 values (line: top =
  bottom = stHtO), box.new(xloc.bar_time) at the freeze block. Inputs: TV 185 (no RSI / EMA 165), EA 203.
  BUG CAUGHT before delivery: the box text used f_tfName above its declaration (TradingView would refuse it; the parser did not
  see it) -> f_tfName moved above f_znUp; NEW CHECK tools/ea/pineorder.py (declared-before-use; v13.1 / v14.0 clean).
  F1 section 4 end: stM1On / InM1On (ON) 'skip closer / further (old + separate boxes), min stop %, rule 3 distance, leg size on
  the 1-minute chart only' (chart > 60 s -> those 0 / off; rule 3 itself works, no fall back; seconds = 1m) + stBcMax2 / InBcMax2
  (0) big candle box for charts > 1m (old box = 1m) - EA Derive x1m / bcE, Pine stX1m, stMnX / stMxX / stMnP / stLzN / stLzX /
  stR3B / stBcE. F2 loss mark REMOVED (stLmOn / stLmAmt, InLmOn / InLmAmt, cntLm, row 50); CAP_BASE kept. F4 section 10 end:
  stNw1m / InNw1m (ON): chart > 1m -> windows 1-3, auto US news, EA calendar news, pre-news block off; US holidays (incl. EA
  calendar holidays) still work (Pine stNwX; EA NewsFlags). F5 'Take trades on' = 6 choices (CHOCH / BOS / both + the 3 zone
  modes); EA ESig SIG_CHOCH_OB / BOS_OB / BOTH_OB = 12 / 13 / 14; old .set 3-5 (favourable) -> hfOn + plain, 6-11 -> plain.
  F3 HTF ORDER BLOCK ZONE modes (section 2 end: stZnPct 50 / InZnPct, znBig, znOb, znFvg, znHalf, znTwo, znLine all ON): zone
  timeframes = HTF + 2 above (ladder 15m, 1h, 4h, 1D, 1W, 1M); zones from CLOSED candles: FVG = candle 1 / 3 gap, its OB = the
  last opposite candle among the 3 before the move (dedupe = same as the last OB of that tf / side); 10 per tf / side, 60 max;
  a zone dies on a close of ITS OWN tf beyond its far side (then a waiting order of it is cancelled); qualify per bar in the
  HTF leg's zone (OB touching / beyond the line, FVG touch line beyond it, both up to the leg start); touch = the bar's low
  (buy) reaches the touch line (OB near edge, FVG 50% or near edge); state 0 fresh / 1 visit open / 2 a with-HTF chart signal
  closed the visit / 3 stopped; beyond the visit's low (buy) after state 2 = liquidity taken: znTwo ON -> 1 again, OFF -> 3;
  new HTF leg (event count) = all states 0; biggest tf = max tf among qualified non-stopped zones; pick = first zone with
  the max tf among touched ones; else the CHOCH* line (leg start) if touched. Signal must be WITH the HTF; skipped = 'SKIP -
  zone mode: ...', cntOb / stCntOb, table row 'ORDER BLOCK ZONES (section 2)'; armed text gets '(HTF+1 order block)'.
  EA core: ZRec g_zn[60], ZnCandle / ZnBar / ZnAllow / ZnFreeze / ZnDead; adapter ZnSetup / FeedZn / ZnUp, GVs zf / zt / zb.
  Pine: type Zn + array zA, zL (line state), zO (last OBs), f_znReq / f_znGet (3 request.security, lookahead_on + [1] = last
  CLOSED candle; feed when its time changes, nz() for the first one), f_znCandle / f_znBar / f_znAllow / f_znFrz.
  EA fix found while checking the Pine: ZnDead looked at the last 32 broken zones (an old zone at the same prices could cancel
  a new setup); now only THIS bar's (ring cleared at the end of CoreBar) = TradingView.
  TV SIZE (no feature removed): pine150c.py = (1) values nobody reads (mnHiP / mnLoP, evSwp, iRun / nRun, evN, rqStr, stCapFlag,
  _eId / _eDir, f_tfPack iTr / iEvt), (2) fixed display choices written as values (styleOf, hAlignOf, lstyle / tsize /
  lblStyle, 12 black colour vars, eqLive / eqClose, caps 10), (3) internal (blue iBOS) + inner (yellow nBOS) tiers = ONE routine
  (type TLvl / Tier, f_tier / f_tSeed / f_tAdopt / f_tIdm / f_tBrk / f_tMark / f_tDraw; display only), (4) f_retExt(from, high,
  inc) = old f_retExtreme / f_retExtInc, (5) one global table stTbl (f_stCell(r, ...)), f_mt / f_r2 text helpers, f_hLine
  without setters that never change. Also table title 'STRATEGY v13.1' -> 'v15.0'. Tokens (ce/outline.py): v14.0 30,725 (=
  100,771 compiled), v15.0 complete 28,388, no RSI / EMA 26,748 -> estimate ~98,200 / ~96,400 (worst case ~99,000; the limit
  100,256). Main body 15,372; largest function f_stTab4 184 external elements.
  Checks: EA OFF = v14.0 (v13tests same old140): 184 of 222 byte-identical, the 38 others ALL use removed features (loss mark /
  against / auto; 4 loss-mark files identical - mark never fired) = 0 unexpected; equiv 6/6 byte-identical (switches = by hand; 1m unchanged); v15sep.py
  separate Python zone engine 10/10 settings ~32,000 decisions agree; whole EA = core 5/5 to the cent; restarts 484 x 2 identical.
  TradingView: tools/ea/pine2py.py (small Pine -> Python translator) + pinerun.py (OLD = NOCOMPACT=1 pine150.py output vs NEW
  compacted, the whole chart engine incl. every line / label, per bar): 5 x 60,000 bars (altMode, pbSwp2, pbBody, last-500 /
  every bar drawing) IDENTICAL; planted bugs caught (3 tried, 3 caught over 50k bars). pinezone.py: the Pine zone code run on
  the core's logged inputs = core 10/10 settings, 32,223 decisions (planted bugs caught). Parser PARSED OK (both files).

- v15.1 (user agreed to all my suggestions + added order block type 2, MSS, MSS confirmation, force close on 1m only, 'every price
  distance off'; then "build v15.1 ... perfect working file without any bugs ... check everything"; no notes; NO profit test).
  3 files: SMC_Structure_EA_v15.1.mq5 (203 -> 223 settings), SMC_Structure_Strategy_v15.1.txt (185 -> 205),
  SMC_Structure_Strategy_v15.1_noRSI_EMA.txt (165 -> 185). All new settings OFF (force close on 1m only ON, its old behaviour on
  1m), at the END of their section, the same order in both.
  1. BOXES (display): ONE box per zone (named by the zone; a later signal stretches it, text '1h OB x3'), every zone that
  counted for a with-HTF signal (OB + FVG, every tf), kept after the zone dies; green / red, darker when it was the last zone
  (EA SeaGreen / IndianRed, DarkGreen / Maroon; TV green / red, #006400 / #800000, 85 transparent); FVG with 'far half' drawn
  as its far half; newest 440 kept (TV max_boxes_count 500). Section 13 end: 'Show all zones' (InZnAll / stZnAll, OFF): every
  live zone in the leg's zone with no signal yet, to the last candle; visible % 50 / 30 / 15 (HTF / +1 / +2), border on HTF
  zones, labels of HTF+1 / +2 in the label colour (white), OB buy green / sell red, FVG teal / orange, last zone +25% (max 90),
  border 2, '(last)'. EA: colours mixed with the chart background (MT5 boxes cannot be see-through), redrawn every bar.
  2. A new HTF leg (CHOCH or BOS) kills zones MADE before the leg started (made = close of the 3rd FVG candle; te <= the open
  of the leg-start HTF candle -> dies) + the old leg's CHOCH* line; always on. Core: CHtf tRunLoT / tRunHiT / legT (strict
  < / >, = Pine tRLoT / tRHiT / tLegT in f_tfPack, 5th security value stHtS).
  3. A waiting order goes only when ALL its zones are gone (own-tf close beyond / killed); capacity drops are not deaths.
  EA: support tuples (supTf / supK / supD / supT / supB / supT0, up to 12 in GVs) checked against THIS bar's deaths (g_zd*);
  Pine: stSup = the array f_znCount returned, Zn.dead flags.
  4. Section 2 end: 'Only trade from the last zone' (znLast): last zone = among OBs in the leg's zone, not spent, HTF
  direction: highest tf, then the deepest (buy: lowest bottom); FVGs / the line never last; the line still counts alone when
  no zone counted; overrides 'biggest'; error if ON with OB OFF. 'OB box reaches the swing' (znSw): box to the min low / max
  high from the OB candle to candle 3. 'Order block type 2' (znOb2): OB = candle 1 of the FVG, any colour, one per burst (an
  FVG whose candle 1 is one of the last FVG's 3 candles = same burst). OB dedupe now by candle time.
  5. MSS (mssOn, mssN 2 = candles each side, 1-10): MSS up = first close above the newest strict swing high, WITH the HTF,
  not on a candle with a used chart CHOCH / BOS; MSS low = lowest low from the swing candle INCLUSIVE to this candle; needs a
  chart FVG with its OB (type 1: an opposite candle among candle 1 and the 2 before; type 2: always) with candle 1 >= the MSS
  low bar, and ZnCount(d, 2) > 0. One trade per visit: a visit that gave an MSS does not count for CHOCH / BOS, any signal
  blocks MSS. Entry rules 1 / 2 / 3 (rule 1 = pullback of the MSS move msAnch / msLow, rule 2 = the broken swing, rule 3 =
  close); stop = MSS low -/+ buffer; section 4 filters with the MSS low as the CHOCH* level, candles from the MSS low bar;
  premium / discount on the MSS move; exempt from trend-flip cancel, bosCnl and the rule-1 live stop; cancelled by an opposite
  chart CHOCH / BOS; a same-way chart signal no zone allows leaves it (keepMs). Confirmation (mssCf) + stop choice (mssSt:
  First MSS low / Newest swing low = the pullback extreme): wait for a touch of the first FVG's near edge (bar > MSS bar),
  then a NEW FVG with OB completing with candle 1 >= the touch bar -> enter at its close (market, rule 3, one chance); a
  wick beyond the MSS low = failed; rules 1 / 2 / 3 not used then (EA rule 4). Table / audit: 'MSS', counts.
  6. Section 8 end: ldN2 (0 = off) losses in a row AFTER a pause -> every-other-day mode: the rest of that day blocked, then
  only every (ldSkip + 1)-th trading day (Mon-Fri; every day with 24/7 / crypto in Pine) until ONE winning trade; no new
  pause in that mode. Blocked text 'loss pause (every other day)'.
  7. Section 9 end: 'Force close at 02:00 on the 1-minute chart only' (fl1m, ON): charts above 1m have no daily force close
  (entry hours / weekend unchanged; seconds = 1m). 8. Section 1 end: 'Switch OFF every price-distance setting' (pxOff, OFF):
  stop buffer, closer / further (old + separate boxes), min stop %, rule 3 distance (rule 3 still enters), leg size, big
  candle (both boxes), spread for sizing, 'push target out to cover commission'; the commission itself stays.
  Tools: patches/ea151.py, pine151.py (+ the pine150lite.py cut for the 3rd file); extract.py hooks B / A / Z / L / M / W / K /
  F / X / R / E (key znLog); harness / simmain keys pxOff, fl1m, znLast, znSw, znOb2, mssOn, mssN, mssCf, mssSt, ldN2, ldSkip,
  wk247, znAll (EA_V151 / CORE_V151); v151sep.py (separate zone + MSS + confirmation engine), v151tests.py (sep / equiv / fl1m /
  pause / ea / rs / box), pinezone151.py (the Pine zone + MSS code translated, fed the core's inputs), pinehtf151.py (the Pine
  f_tfPack translated: trend / leg / count / leg start time = core), pinedead.py; scratchpad
  b151/engrun.py (pinerun on the file before / after the engine merge).
  TV SIZE (no feature removed): f_tfPack's dead internal tracker (141 lines; pinedead.py), long / short orders in one call,
  the chart engine's ceiling / floor written once (for _k = 0 to 1), f_blk, f_xRsT / f_xEmT, f_stCancel(), seq-mode names by
  str.startswith / contains, SwingTracker defaults, the two order parts in one loop. Outline tokens: complete 29,514 (v15.0
  28,648 passed), no RSI / EMA 27,896; estimate ~99,450 / ~97,690 (limit 100,256 - the complete file is CLOSE: if CE10117,
  next room = the table texts f_stTab1..4 ~3,300 tokens). Main body 16,223; largest function f_stTab4 207 external elements.
  CHECKS: OFF = v15.0: 222 of 222 saved settings byte-identical (v13tests same old150; with the close-order fix below 221 + the
  1 explained); separate Python (v151sep) = core 12/12 settings (MSS 1m / confirmation first + newest / OB2 + last + both / hedge /
  rule 3 + whole FVG / BOS + no 2nd visit / 15m; up to 63,000 zone counts, 17,000 boxes, 3,214 MSS, 940 confirmations, 965
  failures per setting, zones-gone cancels); Pine zone + MSS code = core (pinezone151) on the same settings; chart engine
  merge = old bar by bar (5 x 60,000 bars, 3 planted bugs caught); equiv 5/5 byte-identical (pxOff = by hand 1m / zones+MSS /
  15m separate units; fl1m on 1m); fl1m 15m: 0 'Time flat' with ON (275 OFF), weekend close kept; pause replay 4/4 agree
  with every core note (65 / 58 / 38 / 76 every-other-day starts).
  EA vs TV differences known: a zone box deleted by the 440 ring and stretched again: EA recreates it, TV keeps it deleted.
  OLD BUG FOUND + FIXED (MT5 part only, core unchanged; there since v11.0): two trades of ONE side closing in the same second
  (stacked trades closed together) were counted for the loss pause / losses in a row in the broker's close order live, but in
  entry order after a restart (and in the core / TradingView) -> after a restart a pause could start that live did not (v15.1
  restart check: 244 vs 242 trades). Now GatherIO (ClsAfter) and ReplayMoney sort same-second closes by entry time, then
  main part before the early-profit part: live = restart = core (short range 11 = 11 = 11 trades).
  Effect on the saved settings: only the loss pause / day pause read that order -> the 50 saved whole-EA settings with ldOn /
  lsOn (restart twins = plain) re-run with the fix: 46 byte-identical, 3 lev1000 'OnInit failed' in every version, 1 changed
  (ocfg_off_bos_partial: a win + a loss closed in the same second; now counted win-then-loss like the core / TradingView ->
  a pause starts earlier; 6,392 -> 6,257 trades over 5.75 y). Whole EA = core 6/6 incl. the case that showed it (242 = 242).
  More checks: whole EA = core 5/5 to the cent; boxes: the 440 boxes the EA keeps over 3 years = the core's (place, prices,
  colour incl. darker last zone, 'x N'), 3 settings; Pine f_tfPack = core on 2,037,534 1m bars + 2 x 135,898 15m bars; the
  Pine MSS confirmation block = core on 6,370 setups (2,542 confirmed + stop, 2,427 failed; CF=1 pinezone151.py).
  Pine f_ldAlt = the EA's AltHalt on 96,000 cases (pinepause151.py, IST + New York). Parser PARSED OK (both files).
  AFTER DELIVERY (user screenshots, both TV files): CE10235 in f_znKill (if branch ended with array.remove = a Zn, else with
  an int; Pine needs one type when an if / else is a function's last statement) -> f_znKill and f_znStep end with an explicit
  'true' (z.vs := 0 in both branches); warning 'barstate.islast' -> show-all zones drawn on bar_index == last_bar_index (do not
  turn on calc_on_every_tick). pine151.py has both steps; commits 9b325c9 / b9f68d4 / b4f5a8d. The parser cannot see CE10235.
  EA unchanged.
- v15.2 (user: kill zone setting "go with your suggestion but add IST in brackets"; at the end of a kill zone NOT cancelled by default
  + "a checkbox to end the trade also"; "you don't need to test it"; + two checkboxes C5 / C6, OFF, ON = all their settings on, OFF =
  set them by hand; "give me both files" = the strategy + the EA). 2 files: SMC_Structure_EA_v15.2.mq5 (223 -> 231 settings),
  SMC_Structure_Strategy_v15.2.txt (205 -> 213). All new settings OFF (the London / New York boxes ON, used only with the master ON).
  1. Section 9 end: stKzOn / InKzOn 'Only take entries in kill zones' + Asian 20-24 / London 2-5 / New York 7-10 / London close 10-12
  (New York times, so they follow US summer / winter time; IST in the names: 05:30-09:30 / 11:30-14:30 / 16:30-19:30 / 19:30-21:30
  summer, +1 h winter) + stKzEnd / InKzEnd 'when a kill zone ends: cancel the waiting order and close the open trade'. Flag = the
  next bar [close, close + bar) touches a chosen zone on the New York clock (Ovl / f_ovl like the entry hours; usClk honoured; a bar
  of 1 day+ always touches); ONLY arming needs it (take = g_win && g_kzIn; skip note 'outside the kill zones'); a waiting order
  armed inside keeps waiting / open trades run on; the end switch = the force-close block (g_flatNow || (kzEnd && !g_kzIn): close
  'Kill zone end', cancel 'CANCELLED - kill zone ended', every bar outside); table exit row '... / kill zone end'. Entry hours
  (section 9) still apply. Error if ON with no zone ticked.
  2. Section 4 end: stC5 / InC5, stC6 / InC6 (C6 = C6 + RSI): ON = their settings as if typed in (C5: min stop 0.5%, first setup
  of the day, yesterday's high / low, move >= 12 candles; C6: entries 13-21, min stop 0.35%, yesterday, move 12, RSI HIGHER 1 hour
  / 2 / Pullback / 50); the boxes keep the user's values; both ON = error. Core: CSet c5 / c6, applied in Derive() BEFORE pxOff /
  x1m (so the 1-minute-only switch still drops the min stop % above 1m - told in the tooltip); EA IndSetup tf[1] = H1 with C6.
  Pine: the raw inputs renamed st...I, the values in use (stFstOn .. stHrOff) declared after the last input; stMnP takes the sets.
  TV SIZE: outline tokens 29,521 -> 29,817 (estimate ~99,781 of 100,256; v15.1 ~99,459 compiled fine) - saved ~70 by sharing the
  force-close block and the table helper f_xc (the same text); main body 16,557; largest function f_stTab4 207 external elements.
  Tools: patches/ea152.py, pine152.py; extract.py CORE_V152 + hook key kzLog; mql2cpp EA_V152; harness / simmain keys c5, c6, kzOn,
  kzAs, kzLo, kzNy, kzLc, kzEnd; ea/v152tests.py (equiv / eqea / kz / ea / rs), pinekz152.py; old151/ = the v15.1 binaries.
  CHECKS: OFF = v15.1 222 of 222 saved settings byte-identical; sets = typed by hand (boxes set to other values) core 7/7 + whole EA 2/2 byte-identical; kill
  zone flag worked out again in Python (zoneinfo, minute by minute) = core on 2,037,534 1m bars x 6 settings + 15m + 1h, every arm
  inside / skip outside, end ON: every cancel + close on the first bar outside, no trade open across a bar outside; whole EA = core
  6/6 to the cent; restarts 484 = none 2/2; Pine (pine2py) kill zone flag = core 1.9 M bars, C5 / C6 values = Derive 3,000 cases,
  f_xc text = v15.1 text 5,000 states, 2 planted bugs caught; declared-before-use OK; no name clashes; parser PARSED OK.

- **OB + FVG Strategy v1.0** (Dec 2026; user: 'create a strategy on the indicator v3.3 ... order block strategy', answered every
  question, 'go ahead and create', 'no errors / bugs / warnings', + mid-build: a TP accuracy table, the text file, the HTF sweep rule
  'optional', the strong BOS / CHOCH rule 'optional'). File = the v3.3 indicator turned into a strategy by a build script (scratchpad
  ob/build.py + p_inputs.pine / p_pre.pine / p_tail.pine - gone in a new session): its alert system REMOVED (alertcondition not
  usable in strategies; inputs gA / gArm / almGate / slots / inner alerts / emaXOn, the retracement trackers, queues, sender),
  barstate.islast -> bar_index == last_bar_index, killzone defaults moved to the NEW YORK clock (vpTz 'America/New_York', Asia
  2000-0000, London 0200-0500, New York 0700-1000, London Close 1000-1200; kzShift = the user's +/-1 h), strategy settings FIRST
  (7 groups 'STRATEGY 1..7', 44 inputs; 382 in all). strategy(): 10,000, cash_per_contract 0.13 (= 13 per lot per side), margin 0,
  pyramiding 100, close_entries_rule ANY, max_boxes 500.
  RULES: OB = candle 1 of a 3-candle FVG (bull: candle 1 RED, low[0] > high[2]; bear: GREEN, high[0] < low[2]); candle 3 not inside
  candle 2; candle 2 not beyond candle 1's low (high) always; swing (default ON) = the candle before too; 'equal lows / highs still
  count' (ON); min FVG size (0); expiry N candles (0). Entry limit: OB near edge (default) / FVG near edge / FVG 50%; stop: OB far
  edge (default) / FVG far edge (= OB near edge, needs FVG entry or a buffer) + buffer in Price / Pips / % (pip auto gold 0.1).
  TP1..TP4 = 0.5 / 1 / 1.5 / 2R (boxes), final TP dropdown (TP4), close % at TP1 / TP2 / TP3 (0) = SEPARATE entries per part (ids
  L12a / b / c / f, each its own exit and TheConnector tag tag-<3 base36 of uid><part>), break-even after TP1 / 2 / 3 (Off; stop of the
  open parts -> planned entry once vMax reached that TP). An OB is USED the first time price touches its entry (an order there =
  the fill), also with no order there (outside a kill zone, slot full); dies past expiry; 150 kept. Structure (main ON, internal /
  inner OFF, 'every OB without structure' OFF): per tier a leg = engine break (hooks f_lgSet after f_retExtInc in the 6 break spots:
  start bar / price, break candle, broken level, strong = that level's idmHit), OB counts when same direction, b1 >= leg start and
  (b1 <= break candle or 'also after the break' ON = until that tier's next counted break); legs are NOT reset by parent events;
  retracement filter (OFF, 50%): entry at or beyond X% measured back from the leg's extreme (moves with new highs; extreme = max
  high from the leg's first candle, f_retExtInc(sb - 1)); oldest OB only (OFF) = the oldest still-waiting OB of the leg, picked once;
  strong only (OFF) = a break counts only if its IDM was swept first (BOS and CHOCH, all tiers); HTF sweep check (ON, Auto 1m->5m,
  5m->15m, 15m->1h, 1h->4h, 4h->1D) = a break waits for its HTF candle (time_close(tf)): HTF close beyond the level = real, back
  inside = ignored (old leg stays); while waiting that tier places no orders; decided with this candle's close when time_close >=
  end, with the previous close when time >= end (missing candles). Orders: slots = max open (1) - open OB trades; with a position
  only its direction; flat = the direction of the candidate nearest to close; the nearest candidates up to the slots; others
  cancelled; kill zones (all OFF) = an order waits only while the NEXT candle overlaps a ticked zone (indicator session strings +
  shift, New York clock), so a zone's end cancels waiting orders, open trades run on. Risk fixed 50 / % of equity, lots = floor to
  the lot step (0.01 x contract 100). TheConnector JSON on every order (default ON, tag obfvg). TP ACCURACY table (bottom right):
  per filled trade the best price before the ORIGINAL stop along TradingView's candle path (open, nearer of high / low, other,
  close) -> TP1..4 reached / stopped first, accuracy vs break-even 1 / (1 + R), running trades counted when already reached.
  CHECKS: parser PARSED OK (not the TradingView compiler); tokens 27,784 (est. compiled ~97,600 of 100,256; v15.2 29,805 compiled),
  main body 18,159, largest function 82 external elements (estimator = 207 for v15.2 f_stTab4 as measured before); declared before
  use; no duplicate names; ASCII. TEST BENCH (scratchpad ob/: prun.py runs the file's OWN Pine translated by p2p.py (pine2py +
  single quotes, '==' fix) with a TradingView broker emulator; indep.py = the rules written again; compare.py / suite.py): 25 setting
  combinations x 20,000 candles (2021) and x 40,000 (2024-25) on 1m / 5m / 15m all IDENTICAL every candle (OBs, orders, fills,
  exits, legs, waiting breaks, TP counters); 8 / 8 planted bugs caught. Two slips FOUND AND FIXED by it: the leg extreme skipped the
  leg's first candle; the HTF decision used the next candle's close when candles were missing. Test numbers (not a profit test, no
  costs): 5m default 2024-25 TP1 58%, TP2 45%, TP3 37%, TP4 30% (break-even 67 / 50 / 40 / 33%).
  AFTER DELIVERY (user, 11 Dec 2026): TradingView compiled it - 0 errors, 128 warnings 'The inputs with the `inline` argument X
  might not align correctly ... specify a title for only the first input on each line'. TradingView's rule = per inline id over
  the WHOLE script (the same id in two groups counts as one row: every killzone 'ka' after the first was flagged), every input
  after the first with a non-empty title = 1 warning. Fixed (same file name): value rows -> one joined label on the first input
  ('TP1 / TP2  (in R)', 'Line / text colour', 'Line style / width', ...), the others ""; rows with checkboxes SPLIT (kill zone
  ticks, 1m..1M table rows 'Show the 1m row', 'Text size' + 'Show text', EVENT / INTERNAL columns); killzone box groups own ids
  kaA..kdC; one v3.3 tooltip fixed ('Bullish cell' -> 'TREND bullish' rows). Build step 7 (scratchpad ob/fixinl.py: apply(),
  check() = TradingView's rule - reproduced the user's 128 warnings exactly (line, column, order) -> 0; same_inputs() = only
  title / inline / that tooltip changed: 220 input lines, 382 inputs same order / defaults / options / limits / groups).
  Tokens 27,784 -> 27,608. The v3.3 / v17.3 indicators have the same warnings (127 / 161; v15.2 0) - offered to fix them.
  RULE FOR FUTURE PINE FILES: only the first input of each inline id has a title (check with fixinl.check before delivering).

- **Fractal FVG + OB by EnthraX V3.1** (Dec 2026; the user's own indicator, was "EnthraX SMC V3.0"; file
  `Fractal_FVG_OB_by_EnthraX_V3.1.txt`, indicator title = the file name 'Fractal FVG + OB by EnthraX'; emoji group names kept
  on the user's OK). Fixed: the user's 38 TradingView inline warnings (scratchpad ob/fixinl.check reproduced all 38 exactly ->
  0), VOB 'Precise' bearish used the wrong candle (iU -> iD), level-touch alerts now only for lines switched on AND shown on the
  chart tf, barstate.islast -> LIVE (bar_index >= last_bar_index). Speed: box right edges, mitigated-set edges, VOB panels and
  liquidity lines are moved only on LIVE; VOB memory capped at the newest 100. New: 'Display Mode' Dynamic (default) / FVG + OB
  / FVG only / OB only (Dynamic = FVGs; a tapped FVG releases ITS OB (map by the FVG's left time, <= 60 kept) as unmitigated
  '1H OB', first tested on the next candle; OB label now 'lbl OB' in every mode); Dark mode (top, ON) picks the 'dark chart'
  colour of each label / liquidity line pair, OFF the 'white chart' one; Font Default / Monospace; liquidity lines = last N
  candles (5) + M into the future (5), redrawn on every new candle, label at the right end in the line colour; daily on charts
  <= 1D, weekly 1H..1W, monthly 4H..1M. Checks: parser OK, declared before use, 10,832 tokens, largest function 95 external
  elements; Python model of the old vs new engine 180/180 identical (3 periods x chart / 15m / 1h sources x 4 settings x 3
  modes, planted bug caught); Dynamic: FVGs = FVG only, every OB made on its own FVG's tap candle, never tested that candle.

- **SMC Structure + Fractal FVG + OB by EnthraX v1.0** (Dec 2026; user: combine `SMC_Market_Structure_EMA_v3.3.txt` + the
  Fractal V3.1 into ONE indicator, nothing lost, faster, no errors / warnings; then 'remove the EMA'). File
  `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.0.txt` (title 'SMC Structure + Fractal FVG + OB by EnthraX'). Part 1 = v3.3 minus
  the EMA section (inputs, cross alerts, 3 alertconditions), every inline warning fixed (126 + 38 -> 0), the 8 MTF requests
  through one f_tfReq call site; part 2 = V3.1 (cnt -> fxCnt, the 17 tf blocks -> fxTF(), VOB mid-lines + liquidity lines
  re-made on LIVE so the shared 500-object limit cannot delete them; boxes: 70 kept for killzones, fractal BOX_FREE 400).
  Main-body blocks moved into functions (f_almQ1..3, f_smcTbl, f_lastDraw tuple, f_kzLive, f_kzLines, f_armPanel, fxLqDraw,
  fxLvlAlerts, fxStratAlerts; tables still created in the main body). Checks: parser PARSED OK, declared before use, 0 inline
  warnings, main body 20,383, largest function 180 ext. elements. RISK: 35,303 outline tokens (files ~30k compiled) -> CE10117
  possible; if so the user sends the number and chooses what to trim. Scripts: scratchpad merge/build.py (gone in a new session).
  AFTER DELIVERY 1: TradingView CE10117 124,410 tokens. Fix 1 (same file name): ONE request.security inside a for loop
  (dynamic requests) for the 8 table rows (f_mtFetch; rows switched off are not requested - their values were never shown) and
  ONE for the 17 fractal timeframes (fxFetch -> arrays fxO1..fxC3; fxTF(k, ...) runs processFVGs as before).
  AFTER DELIVERY 2: CE10117 124,891 (UP by 481; user angry). My idea 'f_tfPack is copied once per call' was WRONG: functions
  are NOT inlined per call; the loops kept (harmless). Fix 2 (same file name, 16 Dec 2026; user: 'hide the settings that are
  never changed as constants, lose no function'): 312 look-only inputs -> typed fixed values at their exact old defaults (128
  colours; style / width / text / size / position of the 13 line groups b1..eqN and of the internal / inner / IDM / strong marks;
  killzone box + line looks; table colours / texts / column titles; ARM panel texts / colours; FVG box colours / borders / label
  size + position; removed-zone border style; PD/PW/PM colour / style / width / label size; VOB colours, text size,
  transparency), the retired tblEvOn removed, 29 visible inputs re-titled / lone inline dropped, 6 tooltips no longer name the
  hidden pickers. 206 inputs left (every switch, mode, number, timeframe, session, alert, table / panel position + text size;
  'Show text' toggles kept). Checks: parser PARSED OK, declared before use, 0 inline warnings, main body 15,608, largest function
  180 ext. elements, structural check (only input lines changed; every fixed value = the old default text).
  AFTER DELIVERY 3 (fix 2): CE10117 108,489 (my 70-90k estimate was WRONG) + warning SHORT_TITLE_TOO_LONG (short title
  'SMC + FVG OB' = 12 characters; TradingView allows 10). Fix 3 (same file name, 18 Dec 2026; user: 'the perfect file, no
  error, no warning'): short title 'SMC+FVG OB'; the SAME rules in shorter code, no input touched (206 inputs, same order /
  defaults / options). Steps (scratchpad m3/build3.py + consts.py, m4/build4.py, m5/build5.py = parts A-G; gone in a new
  session): internal + inner tiers = ONE routine (type TLvl / Tier, f_tAdopt / f_tSeed / f_tBrk / f_tier / f_tDraw); one
  f_retExt; the 3 retracement trackers = f_ret; values nobody reads gone; fixed looks written once; table rows in one loop;
  literal constants folded; mirrored ceiling / floor code written once (chart engine + f_tfPack pivot queues); f_tfPack's
  main / internal / inner sub-tiers = one STier method set; killzones = a list of 4 (type KZ) + loops; FVG / OB zone engine
  (ZStyle / ZSet / ZCtx + helpers); VOB block candle by one index + direct scan; swing tracker one reset (tReset); the 17
  fetched timeframes in ONE array fxV (8 values each); structure alert texts in one list (ALM_TX) + loop; G = 6 unused
  functions deleted and 30 once-called helpers folded into their only caller (processFVGs into fxTF - its var state stays one
  per fxTF call site; zscore / chartMinutes / structure() / f_almQ1..3 / f_smcTbl / f_armPanel / f_kzLines / f_lastDraw /
  f_kzLive / fxLqDraw / fxLvlAlerts / fxStratAlerts back into the main body); eqUpd's if-branch reordered so both branches
  end with a float. Kept as functions: f_tfPack (inside request.security), fetchTF / fxFetch / f_mtFetch (as in fix 2).
  Numbers fix 2 -> fix 3: csplit 33,679 -> 23,779; functions 96 -> 76; call sites 416 -> 260; external elements (sum) 972 ->
  215; main body (my measure) 16,336 -> 10,356; largest function 180 -> 60 ext. elements (fxTF); string bytes 49,253 -> 48,119.
  CHECKS: scratchpad m3/bench.py (OLD fix 2 vs NEW, both run as Python bar by bar on the real gold candles; after EVERY bar:
  every line / label / box / table cell, alert() calls, alertconditions, plots, globals) via m3/suite.py = 36 setting sets x 6
  runs (1m / 5m / 15m, history end + every bar live) = 216 / 216 identical; extra 'Newer level' 50% line 3 / 3 and touch-only alarm
  slots 12 / 12 identical (levels inside each window's prices, live bars); m3/tfpack.py (f_tfPack on the HTF bars) 25 / 25 identical; 12 planted bugs all caught (scratchpad m7/planted.py + m7/touch.py; the touch one only on live bars with touch-only slots - history bars never arm the gate); parser PARSED OK (not the
  TradingView compiler); declared before use; 0 inline warnings; no new shadowing / same-scope duplicates; every function that
  ends in if / else / switch gives one type (m7/leaves.py; CE10235); ASCII: only the old emoji / dot texts (94 lines).
  TOKEN ESTIMATE: scratchpad m6/lp7.py = 37 linear models fitted to the 5 exact counts (+-0.3%) with the 7 compiled files
  below the limit: fix 3 at most 97,400 (median of the maxima 91,476); before the folding (G) 7 of the 37 allowed more than
  100,256 (a fixed cost per function of ~300-450 fits the data; folding lowers every feature). Marginal costs seen: m1 -> m2
  +803 csplit = +481 compiled; average ~3.2 compiled per csplit. tradingview.com is blocked from this sandbox (DNS); the docs
  (search snippets) say the limit is on the compiled code AFTER optimisation, unused code is not counted, names are replaced
  by short ids (long names cost nothing).
  TOKEN MODEL (scratchpad cal2/: feat3.py, lp.py, robust.py, robust2.py - gone in a new session): linear programme on the 4
  exact counts (v13.1 fix2 104,405, v14.0 100,771, merged 124,410 / 124,891) + 7 files that compiled (v3.3, Fractal V3.1,
  OB strategy, v15.0 / 15.1 / 15.2, v13.1 fix3): one INPUT costs ~60-160 compiled tokens (its title / tooltip / options text
  ~0 per byte); a string in code ~1.5-3.8 per byte; code ~0.4-0.8 per token (dotted names split); 'inputs are free' fits only
  if an alertcondition costs > 300. Fix 2 estimate ~70-90k (exact-fit models), adversarial worst ~97-99k. RULE: before
  delivering a Pine file, count its inputs (~100 tokens each) and run this model (pinetools' per-byte model ignores inputs).
  FIX 4 (18 Dec 2026, user: fix 3 compiled and works): higher-timeframe UNMITIGATED FVG / OB boxes have no border (f_zSty uBdr na,
  width 0; chart tf unchanged); strong marks main / internal / inner = U+1F4AA / U+1F48E / U+1F9E8 emojis (were # / + / .); every
  other non-ASCII character -> plain ASCII (group names '0. DARK MODE - THEME', alert texts UP / DOWN, comments). Parser OK, order OK;
  no bench run (the user said no test needed).
  RULES from fix 3: the short title has at most 10 characters (TradingView warning SHORT_TITLE_TOO_LONG); fold a helper
  function that is called once into its caller (a cost per function is possible); run the OLD vs NEW bench before delivering.

- **OrderFlow Signals by EnthraX v1.0** (18 Dec 2026; plan agreed in a side chat, pasted here; user: 'go with your suggestions
  for all three, build it'). File `OrderFlow_Signals_by_EnthraX_v1.0.txt`, indicator in its OWN PANE (delta bars / CVD line), labels,
  entry / stop / R lines, kill-zone shading and the footprint POC on the price chart (force_overlay); table in the pane (table.new
  has no force_overlay). Parts built: A data engine (Auto / Futures / Estimated / Off from syminfo.type + syminfo.volumetype, other
  symbol e.g. COMEX:GC1!, delta from request.security_lower_tf candles split by close position in range or close vs open; Auto LTF:
  1m chart = the candle itself, <=30m 1m, <=2h 5m, <=4h 15m, else 1h), E22-27, F28-33 (F33 request.footprint OFF, ticks 0 when OFF,
  only when data = REAL), G34-36 divergences on shared price pivots (5 / 2, 60 apart; CVD only within one CVD period), H37-40 (kill
  zones NY clock, news auto NFP / claims / ISM M + S + 3 manual windows, ATR, IST hours + days), I41-45 (score, Must have per
  condition, Score / All must agree, BUY 6/14, wait 10 candles, opposite ends the wait; a condition counts for 3 candles), J46-47
  (entry = close, stop beyond the signal candle + buffer Price / Pips / %, 1-3R lines), K48-50 (table, labels with tooltip, alert()
  boxes per condition + alertcondition OF Buy / OF Sell). Signals only on CONFIRMED candles. 149 inputs, every feature its own box.
  LATER: B structure (BOS / CHOCH, strong marks), C zones, D liquidity - the user will say which features / settings to keep first.
  Checks: parser PARSED OK (not the compiler), declared before use, 0 inline warnings, no shadowing / duplicates, main body 7,104,
  largest function 11 ext. elements, token models at most ~65,000 (limit 100,256). NOT checked: the footprint API names (from the
  PineTS PR #303 list: footprint.poc / rows, volume_row.up_price / down_price / has_buy_imbalance / has_sell_imbalance) and
  syminfo.volumetype on TradingView itself. Sanity run (scratchpad of/model.py, Python copy of E22-25 / F28-32 + score, FxPro tick
  volume): 5m 2025-26 0.1 signals a day without G / HTF; 1m Jul-Oct 2026 3 a day; strong delta 30% fires on ~38% of 1m candles
  (single-candle estimate) - a calibration point for the user.
  BOX UPDATE (18 Dec 2026, same file; user: 'show the signal as a box with TP1-4, cut at the stop / final TP candle'): J =
  red box entry -> stop + green box entry -> final TP, dotted TP lines, 'SL / TPn price' labels at the right edge ('hit' added);
  checked at each candle CLOSE, stop first in a tie; cut at the stop / final TP candle, or the next signal (tlNew, OFF), or tlLen
  300 candles; tpN 1-4 + TP1..4 R 1 / 2 / 3 / 4; keep 20 boxes (type OS). Parser OK, order OK, inline 0, main body 7,736.
  AUTO DATA FIX (same day): Auto read the chart symbol's syminfo through request.security and GC1! came out ESTIMATED / OFF;
  now the chart symbol is read directly, REAL = '!' in the ticker or CME / COMEX / NYMEX / CBOT / ICE / EUREX prefix or type
  futures (stock / fund / dr / crypto with base / quote volume), OFF only until the first volume is seen (vSeen).
  v1.1 BUILT (18 Dec 2026; user: 'go with your suggestions for all four, build v1.1'): NEW file
  `OrderFlow_Signals_by_EnthraX_v1.1.txt` (v1.0 kept). B: 3 structure tiers (type ST, f_stp; swing 10 / 5 / 2, close breaks,
  BOS / CHOCH lines + tiny labels via f_mk ring mkKeep 120), IDM = first idLen-pivot after the swing, strong = IDM taken before
  the break (emojis main / internal / inner); scT tier for B1 / B2 / D1 / D4 (Internal); B3 HTF bias Structure / EMA / Both
  (f_tr in request.security, last CLOSED candle); B4 3 timeframes 15 / 60 / 240 at least 2; B5 premium / discount on the main
  range (state). C: zones type Z (OB = most extreme opposite candle since the swing at a break of ozT tier, text volume + buy %;
  FVG; overlap flag; breaker flip; zKeep 5 per type / side; box ring 150); C5 previous NY day POC / VA (50 rows, 70%); C6 daily
  VWAP band; C7 anchored VWAP at the swing of the last main break. D: swing sweeps, PDH / PDL / PWH / PWL sweeps (once per
  level), EQH / EQL from internal pivots within 0.1 ATR, IDM taken with the trend. 30 conditions (codes CD), state ones 14 / 17 /
  18; per-condition alert boxes replaced by ONE codes text box (alList); min score 10 (max 28 with defaults). 217 inputs.
  Checks: parser PARSED OK, declared before use, inline 0, no shadowing, main body 12,861, largest function ~1,326 tokens; token
  models (m6/lp7) at most ~71,700. NOT simulated in Python (no separate check of B / C / D, no signal-rate check).
  v1.1 FIX 1 (18 Dec 2026, same file name; user: 'I don't see the B, C, D settings ... make sure this works as an indicator
  (not volume under the chart) ... check every feature ... perfect indicator ... under the token limit'). The B / C / D settings
  WERE in v1.1 - the user was most likely still on the v1.0 script (TradingView keeps the old script; add v1.1 as a NEW indicator
  and remove the old one). Changes: title 'OrderFlow Signals by EnthraX v1.1' / short 'OF v1.1', overlay = true (NO lower pane:
  delta / CVD bars + line + hline removed, numbers in the table, every force_overlay removed; the 14 price plots end with display
  = display.all - display.status_line; optional bcOn candle colours stay); per-condition alert boxes back (30 boxes al22 .. alD4,
  K50 wish; the codes text box alList removed); SMC IDM rule (IDM = the last idLen-pivot BEFORE the swing (mnLP / mnHP rings,
  f_mnr), taken in the confirmation window or later; strong = BOS only, emojis main / internal / inner); D1 window swWin 5; D2 on
  the NEW YORK day (17:00; was TradingView D / W candles and fired once per history) with dCnt / wCnt / plF; EQH / EQL only when
  no higher high / lower low lies between the two pivots; per-level mark rings (mkKeep 50) + liquidity ring; a candle sweeping
  both sides counts both (swB / swS); zone box ring fixed (could delete live zones' boxes), breakers capped (f_cap(2)), ended
  zones deleted unless zEnd (keeps the last 100); TP values sorted; bDay on bar 0; risk >= 1 tick; VWAP band needs std > 0; stale
  50% line deleted; every ring deletes before it pushes (labels at defaults = exactly 500).
  CHECKS (scratchpad of12/ - gone in a new session: ofrun.py = the file's OWN Pine run by the m3 bench + ob/p2p.py with test
  rewrites; of_indep.py = the rules written again in plain Python; of_compare.py / suite.py / marks.py / planted*.py / rates.py):
  every bar, every condition b0..b29 / s0..s29, scores, must-haves, signals, 3 structure tiers (all fields), zones, PDH / PDL /
  PWH / PWL, EQH / EQL lists, value area, VWAP, anchored VWAP, filters H, HTF values, signal boxes (TP hits / stop / right edge),
  delta / CVD / ATR / MFI / OBV / RSI: 1m 17 setting sets x 6,000 bars (2021 / 2023 / 2025 / 2026) + 20,000 bars, 5m 7 sets,
  15m 5 sets = 0 differences (varied test volume: the npz tick volume is capped 94..597, spikes almost never happen); every drawn
  BOS / CHOCH / SWEEP / IDM / EQH / EQL label = the separate list (756-1,672 per run), strong only on BOS, rings 3 x mkKeep +
  liquidity; live mode (every bar last) no error, never over 500 objects; 14 of 16 planted bugs caught (the 2 others only change
  results on exact-equal prices, absent in the data). Parser PARSED OK (not the compiler), declared before use, 0 inline warnings,
  no new shadowing, largest function 15 external elements, token models (37) at most ~73,800 (limit 100,256). Signals a day on
  this data (min score 10 / 12 / 14): 1m 27 / 10 / 2.2, 5m 3.6 / 1.1 / 0.2, 15m 0.9 / 0.2 / 0.1 - told the user.

- **SMC OrderFlow by EnthraX v1.0** (19 Dec 2026; user: v1.1's structure is NOT their SMC structure - leave v1.1 as it is; new
  indicator = the structure engine of `SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.0.txt` (fix 4) + its Fractal FVG / OB rules
  as supply / demand points + the order flow of OrderFlow Signals v1.0 (A, E-K, v1.1's small fixes); 'Yes, go ahead and build
  it'). File `SMC_OrderFlow_by_EnthraX_v1.0.txt` (title 'SMC OrderFlow by EnthraX v1.0', short 'SMC OF', overlay, 187 inputs).
  Draws ONLY the BUY / SELL labels, the entry / stop / TP1-TP4 boxes and the table (no structure lines, no 50% line, no zone
  boxes). SMC engine settings FIXED (hidden) at the SMC file's defaults, pullback rule 3 always ON. Sections: S1 structure
  (Main / Internal / Inner ticks, default Main; alternate rule; strong-leg points 1 / CONT only on strong legs; pullback line
  50%), S2 signal types (CONT 2 / HTF PB 3 / PB 0 points, HTF PB early, PB final TP = the line, point window 10 candles, grades
  'A and B' / 'A only', order flow trigger 4), S3 SMC points (deep 2, HTF agrees 2, chart OB 2, chart FVG 1, HTF zone 3, swing
  sweep 2, day / week / month sweep 3, equal highs / lows sweep 2), then OrderFlow v1.0 A, E22-G36, H37 kill zones on the New
  York clock with both IST times in the names (OFF; London + New York ticked), H38-40, I (min points 15), I42 (Auto = the pair's
  HTF), J, K. HTF pairs 1m->15m, 5m->1h, 15m->4h, 1h->1D, 4h->1W, above->1M: trend / CHOCH* level / leg high-low of the MAIN
  structure from the last CLOSED HTF candle (f_htf: a var engine inside request.security lookahead_on, returns the values
  BEFORE the forming candle is added) + HTF FVG / OB from HTF candles 1 / 3 back.
  RULES: per ticked tier a leg = CHOCH* level S (fallback the tier's low / high) to X = its high / low since its last event;
  line L = X - (X - S) x pct; pbB = the candle of the leg's newest extreme. CONT = after pbB, a point of the leg's side within
  poiWin candles, or the line reached ('deep'); grade A = HTF agrees + a point. PB = close still before the line + a point
  AGAINST the leg since the leg's event (incl.); grade A = HTF the PB way. HTF PB = tier against the HTF, a chart candle beyond
  the HTF line touches an HTF zone of the HTF's side (arm; dropped when the HTF trend changes) -> the tier's CHOCH back opens
  a window of poiWin candles (early option: from the arm, no CHOCH needed); always A. Points: chart / HTF Fractal FVG + OB first
  touches (Dynamic mode: newest 8 per set, an OB waits for its FVG's touch, live from the next candle, 60 wait), swing sweeps
  (newest 8 main + internal pivots + the 3 tiers' levels BEFORE the candle; wick beyond, close back; a level goes once passed),
  previous New York day / week / month high / low (once per level, only on charts below that timeframe), equal highs / lows
  (internal pivots within 0.1 x ATR, <= 300 candles, nothing beyond between; newest 5). Score = order flow points (each counts
  scWin 3 candles; HTF bias I42 counts for the score, not for the trigger) + the best candidate's points (ties keep the first:
  M, I, N); signal on the bar CLOSE when filters OK, must-haves, a candidate, trigger >= ofMin, total >= scMin; both sides =
  the bigger total, equal = none; no repeat 10 candles (an opposite signal ends the wait). Label 'CONT BUY A (M) 15/38'
  (A = small solid, B = tiny lighter) with the SMC context + order flow in the tooltip. Box: stop beyond the signal candle +
  buffer, TPs sorted, checked at each close, stop first in a tie; cut at the stop / final TP / tlLen 300 / a new signal
  (tlNew); keep 20; signal labels keep <= 200 (maxval 200: 200 + 50 boxes x 6 labels = 500).
  CHECKS (scratchpad sof/ - gone in a new session: build.py + p_set / p_engine / p_sig / p_tail.pine; sofrun.py = the file's
  own Pine on the m3 bench + of12 OEnv; cmp_struct.py = the SMC file vs the new engine after every bar (trend, every level
  field, events, leg high / low, internal / inner tiers, strong marks; strict): 16 runs 1m / 5m / 15m, alternate off / on = 0
  differences (+ 4 again on the final file); cmp_htf.py = the HTF values vs the SMC file run on the 15m / 1h candles as its
  chart: 5 runs (1m, 5m; alt on / off) = 0; indep.py = every other rule written again (own zones, sweeps, D/W/M calendar by
  zoneinfo, EQ, points, leg states, candidates with text, score, signals, label text, every box every bar incl. TP / SL 'hit',
  time filters H37-40): suite_indep.py 24 setting sets x 8 periods = 192 runs, 3.12 M candles = 0 differences (twice: before
  and after the default change); planted bugs: rules 23 of 27 caught (2 misses = guards that are always true, 2 = the EQ gap
  shortened by a few candles, never mattered; removing the gap check = caught), engine 4 of 6 (2 = no-effect changes), HTF 3 of
  3; live mode (every bar last) no error, max 498 labels / 298 lines / 100 boxes, nothing auto-deleted). Parser PARSED OK (not
  the compiler), declared before use, 0 inline warnings, ASCII only, largest function 20 external elements, main body 11,041,
  token models at most ~78,400 (limit 100,256). Signals a day (gold, all hours, rates.py: 1m 90 days, 5m 330, 15m 438) at the
  defaults min 15 / trigger 4: 1m ~14, 5m ~1.8, 15m ~0.4 (min 16 / 18 on 1m -> 10 / 4; 5m min 13 -> 3; 15m min 12 -> 1); ~75%
  grade A, ~89% CONT, ~10% PB, ~1% HTF PB. The old defaults (12 / 2) gave 61 / 8 / 1.9 a day. NO profit test (not asked).

## How the v11.1 code works (key points)
- 118 inputs (v11.2: 122, + group 38 stop buffer unit). Groups: 20 strategy, 21 risk / loss recovery, 24 safety, 25 daily blocking windows,
  33 direction, 34 v9 ideas, 35 floor, 36 loss pause, 37 equilibrium.
- One higher-timeframe request: `f_tfTrC` returns `[trend, leg start, leg extreme, CHOCH/BOS count]`
  of the last CLOSED HTF candle. Auto HTF: 1m->15m, 5m->1h, 15m->4h, 1h->1D, 4h->1W, 1D->1M.
- RULE 1 = limit at the pullback % of the leg (follows new extremes); RULE 2 = limit at the broken pivot,
  only when the HTF agrees; both ON: agree -> rule 2, otherwise rule 1. Same stop (CHOCH level +
  buffer) and target (R) for both.
- `stGo` = every block (news, weekend, daily limit, cap, profit target, floor, loss pause, equilibrium
  gate); when it is false a waiting order is cancelled ("CANCELLED - blocked"), open trades run on.

## What the data showed so far
- Edge per trade: old one-year files (reverse ON): 2021-22 -0.12R, 2023-24 -0.13R, 2025-26 -0.04R.
  Current settings (reverse OFF, 156 trades in 2026): +0.14R but NOT proven (95% range -0.10..+0.38R;
  about 480 trades needed).
- One trade does not predict the next (no streaks) -> no recovery / martingale rule can help.
- Floor with real 1-oz steps: 2,000 / 2.5% = good insurance (profitable years 91% vs 99%, worst year
  -1,929 vs -10,049); 500 / 10% is too tight (skips trades).
- 3 months (Feb 25 - May 26 2026, simulator, user settings): everything off +793; equilibrium 50%
  +1,410; pause 3 losses / 2 days +1,244; favourable -82; against +767; against + equilibrium +941;
  auto 50% -511. Trades against the 15m won more than trades with it (same entry too) in that period.
- Hours (old files): 09:00-12:59 IST worse in all 3 years, 17:00-20:59 better - NOT seen with the current
  settings (09-13 was profitable in 2026). Day of month: no consistent pattern.
- Stop size: the tightest 20% of stops were worse in all 4 data sets (-0.14..-0.17R vs average), the
  widest 20% better.
- Targets (3 months): 3R best profit, 2R smaller drops; break-even / partial / step / trailing all
  reduced profit. Kelly ~7.7% full - stay at 0.5% risk until the edge is proven.
- **5.75 YEARS (FxPro M1 2021-01-04 .. 2026-10-02, simulator port111, user settings, account 100,000 x
  leverage 10 = the 10,000 x 100 size cap): v11.1 LOSES.** 2,839 trades, 31% wins, -0.13R/trade (95%
  -0.18..-0.08), -18,514 at 50 risk. Per year R: 2021 -0.19, 2022 -0.24, 2023 -0.16, 2024 -0.17,
  2025 -0.04, 2026 +0.04. Costs (cmU 0.6/oz) = 0.09R/trade; before costs still -0.04R (2021-24 negative).
  Same 3 months OANDA vs FxPro: 85 of ~114 trades identical, +0.14R vs +0.20R -> the feed is fine.
- All 13 v11.1 choices lose over 2021-26 (against, favourable, equilibrium, against+eq, auto, pause,
  2R, reverse ON, pullback 50, rule 1 only, rule 2 only, CHOCH+BOS); none positive in 2021-23.
- ATR minimum stop (skip if stop < X x ATR14 of 1m, X 4..12): no X positive in 2021-23 (-0.17..-0.23R)
  -> NOT worth a version. The existing fixed "skip if stop closer than" $5 was better (-0.07R 2021-23,
  -0.015R 2024-26) but still not positive. Stops are 1.5..30x ATR14(1m); median stop 5 USD (2021) ->
  19 USD (2026).
- Scripts: scratchpad only (fx.pkl / atr14.pkl / port112x.py with atrX / modes.py) - rebuild from
  tools/data/gold_m1_utc.npz if needed.
- **Six recovery rules, 2021-26** (user settings + split 3 + pause 4 losses / 3 days + cap 100,000 'Day',
  account 10,000, lev 100). One account from Jan 2021: ALL empty - Off 27 Feb 2024, A / C / A+ / C+
  Mar-Apr 2022, B / B+ 19 Feb 2021. Fresh 10,000 each year (net): Off -3,283 / -3,569 / -2,530 / -1,583
  / -422 / +1,097 (sum -10,290, never empty); A sum -7,301 (2 empty); B +9,159 (4 empty, 2023 +35,991
  luck); C -10,717 (2); A+ -17,834 (1); B+ -15,888 (2); C+ -17,948 (1). Page with every month:
  https://claude.ai/artifact/9SNr14gQjCUEWiWBuTt9Cq (scripts: scratchpad rec6/).
- **15-minute chart** (same six-rule test): no account emptied; Off +665 (fresh yearly) / +568 one
  account; Rule C +926 / +1,238. Only 24-80 trades a year ($50 risk + 1-oz steps skip stops > ~$62);
  83% of trades closed by the 02:00 force close / weekend; 6 of 359 reached 3R.
- **Rule C search (~1,300 runs, pick on 2021-23, check on 2024-26)**: 1m 0/126 and 5m 0/126 entry
  settings profitable on 2021-23; 15m 20/120. Auto 50% mode = the one option that helped every entry
  setting in BOTH halves (hours 17-23 = in-sample only). BEST: 15m, CHOCH only - auto (eq 50), rule 1+2,
  pullback 50, target 2R, reverse off, stop buffer 1, cancel-on-new-BOS OFF, Rule C split 1, cap 300
  "Clamp to the cap and carry on", pause 4 losses / 3 days, hours / force close / weekend as now.
  One 10,000 account: +629 / +532 / +358 / +514 / +164 / +550 = +2,747, never below 10,000, worst drop
  765, biggest risk 321, 22 of 62 months losing (worst -413 Sep 2025), 197 trades. Recovery off same
  entries +1,232 (+0.13R/trade, 95% +0.01..+0.24, t 2.15) -> promising, NOT proven (search bias).
  Neighbours stable (23 of 28 one-value changes profitable all 6 years). Same setting on 1m: empty 2021;
  5m: -7,398. Next: user checks it in TradingView 15m OANDA, then demo 2-3 months. Page:
  https://claude.ai/artifact/Dr2foQNDBHDN2w552fswBc (scripts: scratchpad c15/, portx.py = port111 + barSec).
  **CORRECTION (found while checking the EA):** that search used 4h candles from 00:00 UTC. TradingView
  OANDA and FxPro MT5 4h candles start at 17:00 New York. With the real candles: 186 trades +1,069
  (2021 +420, 2022 -546, 2023 -472, 2024 -101, 2025 +1,217, 2026 +550); recovery off +61. NOT an
  every-year winner; told the user (EA notes section 12). 1m results unaffected (15m HTF aligned).
- **1-minute Rule C search (~1,240 runs + ~50,000 shuffled replays)**: NO 1m entry edge. Stop buffer:
  negative worst (-1 -> -0.28R), wider better (5 -> -0.03..-0.10R; 7-20 about 0). Hours 13-21 / 12-23
  help. Best 6-year entry: yours + buffer 20 + hours 13-21, recovery off = -116 (-0.007R, break-even).
  The 12 best on 2021-23 ALL lost on 2024-26. Rule C on these: past +9,513 (pick, all 6 years +) up to
  +95,137 (hindsight), and 20/20 start dates positive for some - BUT same trades shuffled by day: account
  emptied 44-93% on 10k; on 100k cap 1,000 average -1,703 (median +5,307, worst 5% -31,880), cap 10,000
  average -1,043 (worst 5% = whole 100k). Classic martingale illusion. 15m setting: 0% emptied, 1.9%
  loss when shuffled. Advice: no Rule C on 1m; negative buffer not worth building. Page:
  https://claude.ai/artifact/UPFGWtDYhMAsuHxD1g98Rv (scripts: scratchpad m1c/, replay = shuffle2.py).
- **1 Jan 2024 - 2 Oct 2026, 1m, user entries, Rule C / C+ split 3, pause 4/3, cap 100k Day**: one 10k
  account from Jan 2024 - ALL six (buffer 1.0 / 0.25 / 0) emptied (C: 30 Aug / 12 Jul / 26 Jul 2024;
  C+: 22 Jan 2025 / 5 Sep 2024 / 4 Apr 2025); buffer 2.5 also emptied (Aug 2024); Off -1,153. Fresh 10k
  each year: C buf 1.0 = empty 2024, +3,325 2025, +2,978 2026; buf 0.25 / 0 empty every year with C.
  Page (months + Jul-Sep 2026 weeks): https://claude.ai/artifact/SoKqievj1Aep7Fn2dGug8h (scratchpad p24/).
- **News windows**: v11.1 defaults block NOTHING (master ON, windows 1-3 OFF, automatic US news OFF). With
  "Automatic US news windows" ON (NFP, jobless claims, ISM M/S; -10/+20 min; close open trades) added to
  the simulator (scratchpad p24/portn.py + usnews.py, identical when off; 0.74% of minutes blocked):
  2024-26, 1m, user entries, split 3: pause 4/3 -> C every buffer EMPTY, C+ 0.25 / 0 EMPTY, C+ 1.0 +1,361,
  Off -720. Pause grid (N 2-8 x D 1-10, 37 settings): best C 1.0 = 4/2 (+8,996 one account), C 0 / 0.25
  = no pause (+13,200 / +12,206), C+ 1.0 = 4/2, C+ 0.25 = 4/2, C+ 0 = 4/1, Off = 2/5 (+1,010). BUT the
  shuffle test: Rule C 68-82% emptied, C+ 32-42%, average a loss for all -> luck, not an edge. Page:
  https://claude.ai/artifact/5TZMG1P6MunBcx9swjDyGy
- **1h and 4h charts** (scratchpad h14/: porth.py = portn + sessOff ('Time-of-day filters: Never apply' =
  no session, no force close, no weekend cutoff); 1h bars on the hour, 4h from 17:00 NY; HTF auto 1h->1D,
  4h->1W). Too few trades to prove anything: 1h ~11/yr, 4h ~21/yr. 1h your entries (time AUTO): +0.09R
  (95% -0.04..+0.22, 64 trades), 62 of 64 closed by the 02:00 force close / weekend; $50 = +148 in 6 yrs.
  4h time AUTO: almost no trades. 4h best (CHOCH+BOS, R1, 25%, 2R, reverse ON, time NEVER): +0.14R
  (95% -0.08..+0.37, 120 trades), +BE 1R +0.18R; mostly 2023; with $50 + 1-oz steps 38% of stops
  unsizable and NO trades 2025-26; $200 risk +2,172 (BE +2,955) with a -1,267 year. 4h against / auto =
  fit on 2021-23, failed 2024-26 (-0.6R); 4h longs only = gold's bull market, not an edge.
  Verdict: 15m still the best-supported; no new version for 1h / 4h.
- **15m best setting, close & reverse / hedge**: reverse ON +2,533 (Rule C) / +1,089 (off) vs OFF +2,747 /
  +1,232 -> keep OFF. Hedge (two copies Longs only + Shorts only, v8.4 method) +2,773 / +1,230 = no
  change: long and short trades never overlapped (0 of 92; auto mode allows one side at a time). Plain
  CHOCH 15m (no auto): hedge +825 vs one copy +1,037 (8 of 154 overlapped) -> no benefit.
- **1m hedge (two files Longs only + Shorts only, reverse OFF, $50, recovery off, 2021-Oct 2026)**: your
  hours -30,771 (vs one file -18,514; 4,762 trades, -0.13R; 1,801 of 2,264 buys overlapped a sell; 10k
  empty 28 Sep 2022). Stop/target only (Time-of-day filters Never apply): hedge -9,825; ONE file -1,554
  (-0.02R, about break-even - the time rules hurt the 1m); longs file +3,630 = gold's rise. Page:
  https://claude.ai/artifact/GtJJSsyexuxQt44RiPsi5F (scratchpad hg1/).
- **1m hedge with Rule C split 3, 3R** (each file its own Rule C memory, then both merged BY CLOSE TIME into
  one shared 10,000 account, stop when empty): ALL versions empty - two files: your hours no pause 5 Nov
  2021, pause 4/3 30 Dec 2021; no time rules no pause 15 Nov 2022, pause 4/3 1 Mar 2024. One file empty
  2022 in every version. A combined Rule C across two files is impossible in TradingView (a strategy cannot
  see another's trades). Page: https://claude.ai/artifact/1y7MdMJPDGu8D2UmTiDviQ (hg1/runC.py, repC.py).
- **1m SHARED Rule C (buys + sells at once on one account, one Rule C split 3 from the shared loss - what an
  MT5 EA could do; replay hg1/shared.py, checked vs simulator 24/24 empty-or-not)**: one account from Jan 2021
  empty in every version (your hours 14 Jul 2021; no time rules 5 Dec 2022). Fresh yearly best (no time
  rules, no pause): +4,732 / -1,834 / +3,668 / EMPTY Feb 2024 / +4,533 / +1,265. Flat $50 both sides lost
  every year. Not worth an MT5 EA. Page: https://claude.ai/artifact/6CZ9PWMAfb516YtBKwAcfs

- **Stop buffer size, 1m, user settings, 2021 - Oct 2026 (v11.2 rules, rounded)**: 1.0 = 10 pips -18,514 (-0.13R, 5 of 6
  years lose); 0.02% -22,350; 0.05% -19,840; 0.1% -17,216; 0.2% -12,519 (-0.12R); 0.5% -6,768 (-0.08R); 50 pips -10,583
  (-0.10R); all but 1.0 / 0.02% lose every year. Wider loses less per trade, none profitable. 3 months (OANDA, port112):
  1.0 +793, 0.02% +794, 0.05% +284, 0.1% -277, 0.2% -698, 50 pips -592 (opposite order). tools/ea/bueffect.py.
- **User's 10 TradingView screenshots (Oct 2026), 1m FxPro, 1 Jan 2023 - 2 Oct 2026**: CHOCH only, R1+R2, pb 25, 3R,
  buffer 1.0, reverse OFF, PULLBACK RULE 3 (pbSwp2) ON, hours 06-23 / 02:00 / weekend, 50 risk, lev 100, Rule C split 3
  cap 100,000 Day, pause 4/3, auto US news ON, commission 30/lot/side. Python (porthp + pbSwp2, scratchpad u23/portu.py)
  = core harness to the cent: 564 trades, -9,974.93 (one 10k account empty: <500 on 30 Sep 2024, last trade 5 Nov 2024;
  Aug 2024 -8,800, risk up to 4,082). Fresh 10k yearly: 2023 +37, 2024 empty, 2025 +4,203, 2026 +1,608. Recovery off:
  1,266 trades -3,843 (2023 -0.21R, 2024 -0.12R, 2025 +0.08R, 2026 -0.02R). User's TV screen showed PF 1.15 - asked for
  the TV Performance Summary + List of Trades. Page: https://claude.ai/artifact/FDhyjgQDQ4kCyWSZmwauDE
  **TV screen for these settings (Deep, OANDA): +10,408, 1,253 trades, 35.83% win, PF 1.15, largest win 4,812 / loss
  -1,180, top 5 +15,712, other 1,248 -5,304, max DD 29.81%.** Entries match ours (recovery off 1,266 trades, 35.78%).
  52 "noisy feeds" (every bar moved by N(0, 2-10 cents), 75-80% same trades like OANDA vs FxPro; scratchpad
  u23/feeds.py): Rule C 47 empty / 5 profit (best +9,579; set 42 = +9,510, PF 1.16, -1,277, top5 +15,269 = TV's
  shape) -> TV = a lucky path. Recovery off 0/52 profitable (-5,472..-1,345). Cap 10,000 = identical (max risk 4,082;
  4,474 in any set); caps 2,000 / 1,000 / 500 Day: 38 / 32 / 23 of 53 empty. The 30 Sep TV Rule C+ export (248f2)
  emptied by 27 Mar 2023 while FxPro same settings survived to Oct 2024 (75% same entries; one extra TV loss 5 Jan).
- **Win/loss pattern study (Oct 2026, PDF sent: scratchpad pat/SMC_win_loss_patterns_2021-2026.pdf, 12 pages)**: user's
  TV settings, recovery off, 2021-01 .. 2026-10: 1,844 trades, -0.12R, -11,253 (Python = core). Exits: SL 53%, TP 8%,
  02:00 close 23% / news 11% / weekend 6% (those +0.37R, 64% win = most winners). Before entry winners ~= losers (rule,
  wait, 1h trend); tight stops (<0.165% of price) -0.31R both halves; wide stops look better only because 42% end at
  02:00 (TP vs SL stops $6.02 vs $5.72). 10-14 IST worse, 18-20 better both halves; 1st trade of day worst. Losers median
  2h15, TP 6h. 23% of SL trades were +1R first but BE/step/partial/trail/smaller targets all worse (BE -15,222).
  One change alone (grid1): none positive 2021-23; lose less: no time rules -524 (but 39/40 noisy sets lose, swap not
  modelled ~2,100), 13-21 -5,679, buffer 10 -5,270, min stop $8 -1,295, rule 2 only -5,901. 720 combos (grid2): 32 +
  on 2021-23, 3 + in both; #1 on 2021-23 +0.14R -> 2024-26 -0.05R; rank corr A vs B -0.07. "Lucky island" = no time
  rules + buffer 3 + min stop $8 + 5R + eq 50: +2,141 (+0.07R, 40/40 noisy sets + recovery off) but 0 of 13 one-value
  neighbours + in both halves; Rule C empties it 9 Jun 2026. Rule C 40 sets emptied: yours 35, 13-21 15 (real +9,020),
  buffer 5 40, rule 2 only 40, min $8 21. Streaks 9-17 losses every year; split 3: 18 losses = 11,225 carried.
  Scripts: scratchpad pat/ (portf.py ARM signal log, features.py, explore.py, grid.py, grid2.py, rc.py, report.py).

- **Rule C Ultra study (Oct 2026; user: "survive 5 more losses, small profit is enough")**, user 1m TV settings (u23 v_A
  from 2021), 10k, lev 100; exact EA core copies with experiments (scratchpad ultra/: hu = + 'slow split' ukS, hu2 = + 'edge
  gate' ugN / ugW, hu3 = + 'write off when the brake binds' ubReset; ulib.py, exp1-5). Entries 2021-26: 1,829 trades, 33.5%
  win, -0.118R, only 9% reach 3R, break-even win rate 39%, longest losing run per year 14/13/12/17/12/9. Maths: split 3
  empties after 18 losses in a row (x4/3 each), split 4 22, 6 29, 10 41; floor brake never. 58 start months, 12-month
  windows: C3 32 empty / 24 profit; BIGGER SPLIT IS WORSE (4: 39 empty, 6: 42) - the killer is the long slide, not one run;
  slow split k >= 0.5 = Off; loss mark 2,000 15 empty; write-off no better than the brake; edge gate 50 / 36% + brake looked
  best (0 empty, 31/58 profit to the end) BUT inside each half a high recent win rate predicts nothing (2021-23 -0.26 vs
  -0.23R, 2024-26 +0.004 vs -0.03R) = hindsight (2025). 40 noisy feeds (5 cents): from 2021 C3 40/40 empty (Off 39/40);
  from 2023 C3 36 empty / 4 profit (best +10,407 = TV), Off avg -3,727; C3 on 42k (= 5 more losses) 20/40 empty, on 100k
  11/40 empty (median +8,814). RECOMMENDED "Rule C Ultra" = Rule C split 3 + EXISTING group 35 'On - only cap the risk',
  most to lose 3,000, lock 50, 10% of the cushion: 58 starts 0 empty, worst -2,984, 13 in profit; 40 feeds from 2023 0 empty
  / 0 profit (about -2,866); from 2025 0 empty / 28 profit, median +4,337 (C3: 39 profit, +5,775, 1 empty; Off +648);
  biggest risk 289. It parks at the floor after a disaster (from Jul 2024: -2,904 to the end). No new code needed; told the
  user no money rule makes profit from losing entries.
  Follow-up (user uses TARGET 1R + Rule C SPLIT 1, "win rate 40-45%"): 1R entries 2021-26 = 2,467 trades, 43% win (38-50%
  by year) but break-even needs 49.9% (avg win +0.84R / loss -0.84R after costs) -> -0.114R, negative EVERY year (2025
  -0.001R); longest losing runs 10/10/11/9/9/8. Split 1 + 1R = doubling: 10k empty after 9 losses in a row. 58 start months:
  Off 1R 0 profitable 12-month windows; C1 1R 49/58 empty; every floor setting 0 empty AND 0 profit. 40 feeds from Jan
  2025 (best period): C1 1R 25 profit (median +8,482) but 15 EMPTY; Ultra on 1R (3k / 10% / lock 50) 1 profit, median
  -2,738; looser 3k / 50% 12 profit, median -1,576; 5k / 50% 14, median -3,167 - vs Ultra on 3R split 3: 28 profit, median
  +4,337 (Off 3R 37/40 profit, Off 1R 0/40). From 2021 / 2023 nothing profitable. Told the user: Ultra cannot fix 1:1
  (higher win rate but further below its break-even); 3R + Ultra is the better shape. Scripts: scratchpad ultra/exp6-8.
  Follow-up 2 (user: "stop not less than 8, not more than 15" = group 24 min / max stop 8 / 15, with 1R + split 1): 1R
  entries 894 trades, 45.5% win, break-even 48.5%, -0.048R (2024 +0.014, 2026 +0.055, others negative; runs 5-9); 3R + 8-15
  -0.082R. Neighbour grid (1R flat): a bigger MIN stop helps smoothly in both halves (min 0 / 8 / 10: 2021-23 -0.18 / -0.12 /
  -0.09R; 2024-26 -0.08 / -0.01 / 0.00) - real (commission per oz is a bigger share of small stops); the MAX 15 adds nothing.
  Real FxPro path, 58 starts: split 1 57/58 empty to the end; SPLIT 2 0 empty, 58/58 profit (median +2,676) - BUT 40 feeds:
  split 2 from 2021 34 empty / 6 profit, 2023 29 / 11, 2025 13 / 27 (median +1,809); split 1 30-38 empty; Off 0-2 profit;
  split 2 + floor 5k 25-50%: 0 empty, 2-4 profit (2021 / 2023), 16-19 (2025), median about -4,500. Feeds are fair (flat
  -0.033..-0.073R vs real -0.048R; real Off beats 25-30 of 40) but real split 2 beats 37 of 40 = a lucky order. Scripts:
  scratchpad ultra/exp9-10.
  Follow-up 3 (user: min stop 8, NO max, targets 1 / 1.3 / 1.5 / 2R + combinations): flat entries 2021-26 almost the same
  for every target: 1R 1,295 tr 47.7% win (need 49.4%) -0.025R; 1.3R -0.032; 1.5R -0.023; 2R -0.028; 2.5R -0.037; 3R -0.022;
  all about -0.12R in 2021-23 and +0.004..+0.025R in 2024-26 (t 0.1-0.56 = break-even, not proven). No max helped 1R
  (-0.025 vs -0.048 with max 15). Min-stop neighbours 6-12 similar shape. 40 feeds (min 8, no max): from 2021 every Rule C
  split 1/2/3 at every R empties 30-40/40; from 2023 19-32/40; from 2025 split 2/3 1 empty / 39 profit at 1 / 1.5 / 2R (1.5R
  C2 40/40, median +3,750; 2R C2 median +5,371); split 1 at 1.3-2R empties 25-34 even from 2025. Floors: 2R C2 + floor 5k /
  50% / lock 50 = from 2025 0 empty / 35 profit, median +5,269 (worst -4,506); from 2021 / 2023 median -4,849 / -4,961; real
  58 starts: 12-month windows 0 empty / 37 profit (Jul 2023+ starts 28/28, median +2,420), to the end from 2021-23 about
  -4,700..-4,960, from 2024+ +4,234..+7,121. 1R C2 + floor 3k / 50%: from 2025 31/40 profit, median +2,868; worst -3,000.
  Told the user: the target does not change the edge; results depend on whether the future looks like 2025-26 or 2021-23;
  a floor sets the worst case. Scripts: scratchpad ultra/qual.json, exp11-14 (v11.json, v13.json, v14.json).
  Follow-up 4 (user: "gold went from ~2,000 to 4,000-5,000 - optimise the stop to the price"): gold avg 1,793 / 1,799 /
  1,940 / 2,408 / 3,409 / 4,529 (2021..2026); median stop $5.25 -> $18.78 = 0.29% -> 0.43% of price; $8 = 0.45% of price in
  2021, 0.18% in 2026 -> $8 kept 22-25% of setups in 2021-23, 94% in 2026. Existing group 38 '% of price' (buffer = buPct % of
  the CHOCH level; group 24 min stop = % of the entry; LimAt / BufAt) tested, buffer 0.025%: EVERY min % still loses in
  2021-23 (-0.07..-0.24R) -> the price level is not the cause; buys and sells both lost 2021-23 (gold +8% sideways) and both
  ~0 in 2024-26 (+101% trend). Bigger min % better in both halves (smooth). Flat 0.4-0.7% min: -0.03..+0.01R, all 95% ranges
  include 0 (0.5%: 1R 105 trades/yr +0.009R, 2R 97/yr +0.008R). With C2 + floor (2R 5k / 1R 3k, 50%, lock 50), 40 feeds
  profit from 2021 / 2023 / 2025: $8 3/6/35, 0.3% 1/3/39, 0.35% 0/1/40, 0.4% 5/25/26, 0.45% 3/38/40, 0.5% 10/40/40 (1R:
  18/39/39), 0.6% 27/40/40 (median +1,732 2R / +850 1R from 2021), 0.7% 39/40/40 (+960 / +533; worst -4,909 / -2,931). Real
  58 starts, 0.5%: 0 empty, 58/58 profit to the end (2R +1,582..+2,616, 1R +1,179..+2,122); Off 0.5% from 2021 +235 / +303.
  Told the user: use % of price (consistent filter); 0.5-0.6% zone; entries still break-even, Rule C shape = many small wins,
  rare loss up to the floor. Scripts: scratchpad ultra/pct.json, exp15-18 (v15-v18.json).

- **Improvement study + high-win-rate strategies (Oct 2026, after v13.0; page https://claude.ai/artifact/2e5YMZQ6rBrPXdKN8b2fK9;
  scratchpad imp/ + hw2/)**. REAL FxPro costs from now on: spread at entry (npz sp, mean 0.19) + 0.07 commission per oz = about
  13 per lot per side (user's TV uses 30 -> TV looks worse than real; at 0.60/oz user settings -11,253, real -6,731).
  SMC, user settings 3R, real costs: 2021-23 -0.206R, 2024-26 +0.033R. Test copy of the EA core with filters (imp/mkcore.py:
  xFirst skip the first setup of the IST day, xYday no buy below yesterday's low / sell above yesterday's high (NY day),
  xLegMin CHOCH leg >= N bars, xToday with today's move in daily ATR, xMinPct min stop % of entry, hours). One at a time:
  min stop 0.5% -13 (feeds 21/40), 0.35% -573; others -1,777..-4,522; none positive in 2021-23. C5 = first + yday + leg12 +
  min 0.5%: 333 trades +847 (3R) / +933 (1R), A +0.027 B +0.060, 40/40 noisy feeds positive (median +773, worst +266),
  random entries beat it 6%. C4 (today 0.15 + hours 13-21 + first) +1,595, A +0.002, 40/40. C6 34/40. Rule 1+2 beats rule 3
  with filters (C5 1R +933 vs +207). No time rules (swap est.): real +1,746 but 5/40 feeds -> luck. Suggested now: TV
  commission ~13/side, rule 1+2, min stop 0.5% (unit %); possible v13.1 (NOT asked yet): first / yday / leg / today filters.
  High win rate (hw2/hw2.py, vectorised sim = old loop to the cent; swap est. long 4%/yr, short 1%/yr of price): textbook 5
  + 204-variant grid (RSI(2), buy the N-bar low, IBS; 15m/1h/4h/1D; pick on 2021-23). Wins 55-67% common, profit not: trend
  pullback 0.5R 67% win -6,122; London -1,878; soup -2,953; Bollinger -10,714. 1h dip-buyers: IBS +1,576, Double-10 longs
  +857, RSI(2) +530 (+0.007..+0.02R/trade); all 3 together +2,963 (2021 -443), 57% weeks up, worst week -270, drop -1,172;
  random same-exposure entries beat them 0.2-11%. Grid: 0 of 151 positive all 6 years; 15m 0/36; 1h 38/56. EURUSD: no data
  (Dukascopy blocked by the proxy) - needs the user's MT5 M1 export.

- **SMC + the high-win-rate strategies combined (Oct 2026, same page v2; scratchpad mix/)**. Side by side (one account,
  each $50; mix/combine.py): yours -6,731 -> -3,768; C5 +933 -> +3,896 (drop 444 -> 1,132); C6 +1,035 -> +3,999; weekly
  correlation SMC vs dips about 0; up to 4 trades open. As a filter (test core hj = core_i + per-minute flag file, last
  CLOSED 1h candle; flags all-buys / all-sells = the direction setting exactly; mix/flags.py T / R / RX / I / TR): yours best
  TR -2,273 (0/40 feeds); C5 none better; C6 + 1h RSI(2) < 50 buys / > 50 sells = +2,001 (399 tr, +0.105R, A +0.080 B +0.125,
  5/6 years, 40/40 feeds median +1,610, random 0/1,000). Best mix C6 + RSI filter + 3 dips +4,965 (-680 / +820 / +1,229 /
  +975 / +1,250 / +1,371), drop 1,264. 15 filter versions tried = some luck possible. Not built; needs written permission
  (v13.1 filters + a separate dip-buyer strategy / EA).

- **v13.1 RSI / EMA settings search (Oct 2026, after v13.1; scratchpad rsem/: lib.py, grid.py, stage2.py, an.py, an2.py,
  feeds.py, final.json; v13.1 core h131, real costs, $50, recovery off, 2021 - Oct 2026)**. 8,328 single runs: charts 1m / 15m
  x HTF off / favourable (sig 3) x bases yours / C5 / C6 x every RSI (tf 1m..1M, len 2/3/5/9/14/21, pullback / momentum, level
  20..80) and EMA (price vs 9/20/50/100/200, all 10 crosses); + 440 pairs of the A-picked tops; 16 finalists x 40 noisy feeds.
  'HTF favourable' (sig 3) and 'HTF filter' (hfOn) gave IDENTICAL trades in 9 of 9 settings -> reported as one.
  HTF fav alone, 1m yours: -6,731 -> -1,948 (0/40 feeds). Lower-tf RSI / EMA (1m / 5m / 15m) almost never help (yours fav: RSI-L
  3/252 + in both halves, EMA-L 0/45) -> leave the LOWER filter OFF. Picks on 2021-23 that held on 2024-26:
  1m yours + HTF fav + EMA 1M price vs EMA 20 +1,720 (941 tr, 74% buys, sells +662 too; 36/40 feeds, median +685; stable: 1W
  50/100/200 and 1M 20..200 all + in both halves) ; + RSI 4h(3) momentum 70 = +2,004 (448 tr, drop 692, 39/40, median +1,238)
  but RSI 4h(3) m70 is an ISLAND (neighbours mixed) -> trust the EMA part more. C5 + RSI 1h(3) pullback 80 +1,199 (drop 314,
  40/40 median +1,071; RSI 1h pullback zone all + in both halves). C6 + RSI 1h(2) pullback 50 (the recipe) +2,006 = the hindsight
  best, NOT the strict A-pick (RSI 1W(14) p50 A +1,166 B +192), but a stable zone (RSI 1h len 2-9, level 40-70 all +), 40/40
  median +1,514. C6 + HTF fav (no RSI / EMA) +1,252 (40/40, median +1,105); RSI / EMA add little on top (7/792 better both
  halves). 15m: yours plain +821 (331 tr, 40/40) is the best simple; filters beat its 2024-26 in 12/594 only; RSI 15m(14) p70 +
  RSI 1M(2) p20 +1,032 but 80 trades; HTF fav 15m +461, + RSI 1D(5) momentum 50 +764 (90 tr). 5-cent noise barely changes 15m.
- **1.5R + Rule C split 1.5 (Oct 2026; scratchpad ultra/exp19.py, v13.1 core h131, comm 0.13 = real, 10k, lev 100)**: split 1.5
  at 1.5R = one win pays all back, risk x5/3 per loss: 10k gone after 11 losses in a row (split 3: 18). Longest runs at 1.5R:
  yours 9-14 / yr, C5 up to 9, C6+RSI 11 (2024). No floor: yours EMPTY May 2021 / Jun 2023, C6+RSI EMPTY Jul 2024. With the
  Ultra floor (flMode 2, 3,000 / 50 / 10%): C6+RSI split 1.5 +3,161 from 2021 (40/40 feeds, median +2,240 vs split 3 +1,675,
  Off +1,380; worst drop median 2,376 vs 2,157); C5 split 1.5 31/40 (split 3 40/40, better); yours 0/40 from 2021 either split.
  Told the user: OK only with the floor ON and the C6 + RSI entries.
- **"Can Rule C carry less loss / survive longer streaks?" (Oct 2026; scratchpad rcmath/: R.json = real trade R lists, mc.py =
  4,000 reshuffled paths, 10k, base 50)**. Losses in a row to empty 10k (base 50 / 25 / 10): split 1 9/10/11, 1.5 11/13/15, 3
  18/20/24, 6 29/33/39, 10 41/49/58. Your entries 3R (-0.074R real costs), 3 years: Off 0.1% empty avg -3,518; split 3 75% empty
  avg -5,667; split 10 63% avg -6,247; base 25 57%; cap 300 81%; loss mark 1,000 16% avg -5,075; 'chase only after a win' (idea,
  not in code) 63%; Ultra floor 0% avg -2,243 worst5% -2,949. C6+RSI 1.5R (+0.092R) 3 y: Off avg +955; split 3 +1,222 (0.5% empty);
  split 1.5 +1,627 (3.8% empty); split 1.5 + floor +1,583 (0%, worst5% -863). Longest losing run in a year (shuffled): yours 3R
  median 11, P(>=12) 48%, P(>=18) 5%; C6+RSI 1.5R median 5, P(>=10) 2.6%, P(>=12) 0.7% (real 2024 had 11). Told the user: no money
  rule changes the average; levers = better entries (shorter streaks), floor (hard limit), split = target; nothing to build.
- **Target / mode grid (Oct 2026, v15.1 core; page https://claude.ai/artifact/CdhPe3x27wxA2gxwk1MNJw; scratchpad rr/: grid.py,
  g/res.jsonl, ci.py, data.json, page.html)**: 1,056 runs = 1m / 15m x 6 'Take trades on' modes (CHOCH, BOS, both, + the 3 HTF
  zone modes) x R1 / R2 / R1+R2 / R3 x targets 1-4R x variants (yours, HTF filter (not for zone modes), min stop 0.5%, C5, C6+RSI,
  no time rules); TV commission, recovery off, max open 0, risk 50 (1m) / 1,000 (15m). Win = trade closed in profit after costs.
  1m yours (R1+R2) every mode loses: win 40-44% at 1R, 30-35% 2R, 26-31% 3R, 24-31% 4R; -0.08..-0.18R. Best 1m (>= 100 trades,
  both halves +): CHOCH+BOS zone R2 C6+RSI 214 tr 53.3% / +0.106 (1R) .. 45.8% / +0.144 (4R); CHOCH zone R2 C6+RSI 54.1% / +0.130
  (1R); CHOCH R2 C6+RSI 53.2% / +0.092 (1R); BOS modes only with min 0.5% (+0.02..+0.06). Zone modes: R2 = R1+R2 (always with
  the HTF). 15m yours ~0 (-0.05..+0.04; 02:00 / weekend closes end most trades, target hardly matters); best CHOCH R2 min 0.5%
  53.5% / +0.052 (1R) .. +0.083 (4R), 184 tr; the 15m zone / BOS modes nothing positive in both halves. ALL top picks' 95% ranges
  include 0 (e.g. CHOCH+BOS zone R2 4R C6+RSI -0.020..+0.308, years -0.13 / +0.36 / +0.24 / +0.37 / +0.43 / 2026 -0.37);
  'no time rules' 15m picks big R but 22-27% win, few trades, swap not modelled, one half negative.
  REDONE as the user wants (scratchpad rr/grid2.py, g2/res.jsonl, an2.py, build2.py; same page, 864 runs, variants without 'no
  time rules'): 15m = NO entry hours / 02:00 close / weekend flatten / news (sessMode 2, auOn 0) + swap estimate (long 4%, short
  1% a year per 17:00 NY rollover, Wed x3; 0.02-0.08 R per trade, 3-17 nights held); 1m = time rules + automatic US news ON
  (the first grid had auOn 0 - my slip, told the user; effect about +-0.03 R, same best settings). 1m yours -0.09..-0.19 R, win
  39-43 / 30-35 / 27-33 / 26-32% at 1-4R; best CHOCH+BOS zone R2 C6+RSI 201 tr 51% +0.10 / 46% +0.13 / 45% +0.12 / 45% +0.11
  (both halves + at all 4); CHOCH zone R2 C6+RSI 162 tr +0.08..+0.12; CHOCH R1+R2 C6+RSI ~410 tr +0.05..+0.08; CHOCH+BOS R2 C6+RSI
  323 tr +0.06..+0.08; BOS / BOS zone nothing reliable; 2026 negative for the zone picks (-0.17..-0.36). 15m without time rules:
  only 2 of 219 runs (>= 100 trades) + in both halves (CHOCH+BOS R3 3R min 0.5% 500 tr 28% +0.10, range -0.06..+0.26; CHOCH R1
  1R HTF filter +0.01); gains = 2024-26 (gold's rise), 2021-23 lost; with the time rules 15m CHOCH R2 min 0.5% was + in both
  halves at all 4 targets (+0.05..+0.08) - without them 2021-23 negative at every target.
- **'Early CHOCH' rule study (Oct 2026; user's idea, test only, NOT built; scratchpad ec/: mkcore.py = core copy + structure log
  ecLog + signal gate ecFlags (no flags = repo harness byte-identical), rule.py, study.py, inspect15.py, an.py, h4.bin built on the
  broker clock, weekly HTF from Sunday)**: the chart's OWN structure; an opposite CHOCH before price reached 50% of the leg = early
  -> if the leg has OB / FVG zones (the 2 timeframes above the chart: 1m 5m+15m, 5m 15m+1h, 15m 1h+4h, 1h 4h+1D, 4h 1D+1W; zone
  rules as the zone modes: at / below 50%, not below the leg start, made after the leg start, touch line) it is not a signal;
  wait; a zone touch then the CHOCH back = signal; CHOCH back without a touch = no signal; close beyond the leg start = wait over.
  NOTE: in the engine a CHOCH = close beyond the latest floor = the START of the latest leg -> 'early' only on a bigger leg:
  leg A = from the floor before the last BOS, leg B = from the trend's start (its CHOCH); Z = zones, L = 50% line only.
  Your entries, 3R; 1m with your time rules + news, 5m..4h no time rules / news + swap est.; 2021 - Oct 2026. CHOCH only, trades /
  win / R: 1m base 2,903 33% -0.121, A -0.143, B 1,958 35% -0.110 (all lose); 5m base 308 +0.103, A -0.025, B 0.000 (worse);
  15m base 126 -0.054, A -0.067, B 68 32% +0.235 (halves +0.14 / +0.33; L 81 +0.279; ~11 trades a year; range -0.21..+0.68);
  1h / 4h 8-28 trades (meaningless). CHOCH + BOS: 1m -0.14, 5m -0.02, 15m +0.01..+0.04, 1h -0.15, 4h +0.08 (46). Told the user:
  no help on 1m / 5m; 15m leg B the one interesting result, not proven (few trades, best of 20 versions).
  TWEAK (user, same day): no waiting / zone touch - EVERY CHOCH is checked against the leg it breaks, also the legs made by early
  CHOCHs (a CHOCH right after an early one breaks the leg start = always valid; after early CHOCH + BOS the new leg's 50% applies);
  a BOS the same way as the last early CHOCH not traded (CHOCH + BOS mode). rule.run2 / study2.py / res2.json. CHOCH only: 1m base
  -0.121, A 2,615 -0.133, B 2,121 35% -0.102 (all lose); 5m A +0.004, B -0.053 (base +0.103); 15m A 122 -0.056, B 95 30% +0.168
  (halves +0.10 / +0.25; years +0.28 / -0.01 / +0.04 / -0.34 / +1.34 / +0.16; range -0.20..+0.53; trades a year 18 / 23 / 11 / 23 /
  13 / 7: 2025's 13 trades = +17R, the other 82 together about -1R; ~16R after swap = the first version's 68 trades, only 30
  trades shared); 1h B 22 -0.175; 4h B 9 +0.160. Early CHOCHs: leg A ~19% of CHOCHs, leg B ~41-45%.
  Zones vs the 50% line alone: the same (zones nearly always exist). CHOCH + BOS: 1m -0.13, 5m -0.02..-0.07, 15m -0.14..-0.02,
  1h -0.24..-0.16, 4h +0.02..+0.16 (37-49 trades).

- **'Is there a strategy with 50% wins at 1:2 on 5m / 15m?' (Nov 2026; user asked; test only, nothing built; scratchpad rr2/ + smc/
  - gone in a new session: eng.py = numba engine, signal at a bar's close, entry at the next open, every exit resolved on the 1m
  bars (stop first in a tie), real costs = the bar's spread + 0.07 commission + swap est.; strats.py, grid.py, ml.py, smc.py)**.
  Win = target hit before the stop, no time exits, 2021 - Oct 2026. Random entries: 33.3% before costs (theory 1 / 3), 28-33%
  after costs (5m ATR x1.5 30%, 15m ATR x3 33%); random longs by year 27-41%, shorts 28-36% (the trend years 2024-25 lift longs).
  29 known families (EMA cross / pullback, MACD, RSI, RSI(2), Bollinger, squeeze, Donchian, Supertrend, opening range London /
  NY, Asian range breakout / sweep, previous day sweep / breakout, engulfing, pin bar, inside bar, FVG + ICT silver bullet, break
  and retest, VWAP, stochastic, ADX, Heikin-Ashi, three candles, big candle, Ichimoku, swing BOS / CHOCH-like, liquidity sweep,
  order block) x trend filter (none, EMA 200, 1h EMA 50, 4h EMA 50) x hours (all, 03-12 NY, 08-12 NY) x stop (ATR x1 / 1.5 / 2 /
  3, own) = 6,096 runs, 5,774 with >= 300 trades: plain versions 25-36% (median 31%); best 5m 38.5% (swing break with the last
  break (5 each side) + 4h EMA 50 + NY morning, stop behind the swing, 532 tr, +0.13R, halves 37.8 / 39.2), best 15m 39.2% (MACD
  zero cross + 4h EMA 50 + NY morning, ATR x2, 493 tr, +0.15R, 38.3 / 40.1); NONE >= 40%, none 45 / 50%. Top 25 picked on 2021-23
  (5m 37.8%, 15m 39.8%) -> 2024-26 35.5% / 35.3%. Common factor of every top run = WITH the 4h EMA 50 in the New York morning
  (08-12 NY) + a wide stop: random entries with only that filter 34-36% (against the trend 30%); over all setups it lifts the
  mean win 30.0 -> 32.9% (5m), 31.7 -> 34.3% (15m) = about break-even, not an edge by itself. Runs with 60-299 trades showed up
  to 51.5% (66 trades) = small-sample luck; one year alone: 2025 had 10 of ~2,900 15m runs >= 50%, none repeated it.
  The user's SMC (v15.2 core; 5m HTF 1h, 15m HTF 4h; no time rules; comm 0.13; swap est.; rr 2; 504 runs): 15m plain 31-40%
  (CHOCH R1+R2 39.5%, 205 tr, +0.16R: 2021-23 30.2%, 2024-26 49.5%, years 37 / 22 / 35 / 40 / 61 / 50); 5m plain 28-35% (CHOCH
  R1+R2 35.4%, 509 tr; zone modes 28-30%); with the EMA HIGHER filter 4h / price vs EMA / 50 + kill zones New York + London close
  (07-12 NY): 5m CHOCH R1 38.1% (218 tr, +0.12R, every year >= 34%), + min stop 0.5% 40.7% (150 tr, +0.19R, halves 45 / 37);
  15m CHOCH+BOS R3 36.2% (304 tr). None >= 45%.
  Ceiling check (LightGBM on ~80 standard readings per bar, label = the 1:2 result, walk-forward by year + leave-one-year-out):
  AUC 0.49-0.52, as a strategy 30-36% (median 33%) = chance. THE FIRST RUN HAD A LOOK-AHEAD SLIP (the Asian range's final width
  was visible inside the Asian session) and showed 54% (5m, 278 trades); fixed -> 35%. Told the user (that is how 'high accuracy'
  backtests are made). Told the user: no mechanical 50% at 1:2; realistic 35-39%; 50% at 1:2 = +0.5R a trade; break-even 33.3%
  (about 35% after costs).

## Open items / next steps
00000000000000000. **Major Minor Signals - ORDER OF WORK decided by the user (29 Dec 2026)**: v2.0 plan below NOT approved ('No, save this research for now'). STEP 1: match the ORIGINAL
   indicator on every timeframe; the user sends more data of other timeframes -> fit the rules per timeframe (see 'PAUSED' item: what to ask), new version after the OK. STEP 2, only after that: add
   the study's findings (new star / dot etc.) as OPTIONAL settings, all OFF by default: OFF = works like the original, ON = adds them to it.
0000000000000000. **ACCURACY STUDY for Major Minor Signals - FINISHED, SAVED FOR LATER (29 Dec 2026)** (user: 'do whatever analysis you want ... find me the way so
   that you can make the signals more accurate'). All notes, numbers, scripts: `tools/mm_signals/study/README.md` (exact rule: `study/final/separate_program/RULE2.md` + `RULE3.md`). Report page
   (private): https://claude.ai/artifact/FpZ3GCrdxfC83BqXo6dVWg (source `study/final/page/`).
   RULE (15m close): DOT = price above (below) the closes of 60, 120 AND 250 days ago + close in the top (bottom) 10% of the last 50 candles (>= 0.4 - 1e-9), pause 16 candles; STAR = dot + year move >= 0.8
   normal years + calm (range % 14 days / 250 days < 1) + average place in 8 ranges >= 87%. Entry next open, stop = low / high of the last 100 candles, 1R / 2R / 3R, never deleted.
   21 years (June 2005 - 22 Dec 2026), every signal, wins 1R / 2R / 3R: old Minor 50 / 34 / 26%, old Major 50 / 34 / 25% (67% / 86% deleted later), DOT 57 / 40 / 32% (+0.10 / +0.17 / +0.20R after spread,
   commission, swap guess; 220 a year), STAR 67 / 55 / 46% (+0.30 / +0.61 / +0.75R; 34 a year in about 3 groups). Star by chart: 15m 67%, 30m 70%, 1h 72%, 4h 81%; below 15m show the 15m signals.
   HONEST LIMITS told the user: no star in 2026 and the 2026 dots on the user's chart no better than the old arrows (56 / 37 / 19%); bad star years 2006, 08, 12, 14, 16, 21; only 64 phases; mostly buys;
   first new rule FAILED its hidden exam, the core (place + calm) passed the second one with a small edge (55 / 43 / 33%); trend facts chosen on 57 other markets but all gold years are known now ->
   expect about 60% (guess); gold only (currencies 52%, silver 56% = nothing after costs). Checks: separate program = all 5,446 signals identical, 0 look-ahead; luck test 0 of 5,000.
   v2.0 PLAN: same look, star / dot as above, last signal's entry / SL / TP1-3 lines, table with the five facts + 'why no star' + real win rate, old arrows as an option (OFF), one static daily request (Basic
   plan). Next real test = the future.
00000000000000. **EAs (24 Dec 2026)**: all 3 delivered (Fractal v2.5, OB + FVG v1.0, OrderFlow v1.0). The user compiles them (MetaEditor F7) and sends errors / warnings;
   fix in tools/ea_gen (shared runtime = check all 3). Then demo account.
0000000000000. **SMC Fractal Strategy v2.4 FIX 3 DELIVERED (24 Dec 2026)**: the user tests it on an EMPTY chart (Basic allows 2 indicators) and sends the last table
   row (candles worked out, seconds). Still 'takes too long' -> ask whether the chart is empty, try iSec 8, iLtN 10000, iCbN 2000; the seconds in the table = the
   first real time measurement. Unknown: whether the indicator v2.0 fix 2 loads now on the user's plan.
000000000000. **SMC Fractal Strategy v2.3 DELIVERED (22 Dec 2026, see Versions)**: the user adds it as a NEW strategy and reports
   TradingView errors / warnings. ANSWERED by the user: 50% line inside a 4h POI (15m leg) = the 4h POI's aligned CHOCH trade, NOT the
   50% line trade -> iLnF stays OFF (default), no file change. Kill zones final wording: no boxes, only entry times, on every chart; a valid setup carries over to the next zone.
00000000000. **SMC Fractal Strategy v2.0 DELIVERED (20 Dec 2026)**: the user adds it as a NEW strategy and reports
   TradingView errors / warnings (parser only here); then checks trades on a chart 2 steps below the leg (lower-tf data
   limit, see Versions / the NEWEST entry). Q63-65 (break-even / partial / trailing details) never answered = my defaults
   (all OFF). The agreed rules are below (item 0000000000).
0000000000. **SMC Fractal Strategy v2 - the agreed redesign (20 Dec 2026; v1.0 file NOT changed; BUILT as v2.0)**. User: v1.0 misread
   the retracement (fixed H 1D / M 4h left only 1W-POI trades on 4h, 0 on 5m-1h; 1D chart errors by design). Agreed so far:
   everything is relative to the CHART tf, ladder 1m 5m 15m 1h 4h 1D 1W 1M (no 30m / 3m). Valid BOS / CHOCH = sweep check on
   ONE ABOVE the chart. Retracement started = a CHOCH against the trend on ONE BELOW the chart (1m chart: the 3-candle
   pullback confirming the leg's swing; pullback rule 3 ON). POIs of the chart tf and higher at 50%+ of the chart leg.
   Reaction CHOCH by POI tf: 5m->1m, 15m->1m, 1h->5m, 4h->15m, 1D->1h, 1W->4h, 1M->1D (may be BELOW the chart -> needs
   lower-tf data, request.security_lower_tf ~100k intrabars limit - told the user). Overlap: the newest / smallest tapped
   POI inside the bigger ones decides the CHOCH tf (1D+4h+1h tapped -> 5m); a POI closed through (own tf) dies -> fall back
   to the bigger live POI's CHOCH (also after a trade from the smaller one); any CHOCH at or above the waited tf counts;
   sweep of a POI = wick only, close beyond = dead, no candle limit. Optional (OFF): 'liquidity near the POI' (A) and
   'sweep of the POI' (B) - A's details (Q1-5: which swings, how near, wick, equal highs, how many) WAIT for the user's
   chart screenshots. One trade per POI; checkbox OFF 'several trades same side at once' (ON: at most one per POI tf, never
   the opposite side while one side is open). Entry / stop / target rules as v1.0 unless the user changes them. NO build
   before the screenshots + the full list + WRITTEN permission.
   Added (daily XAUUSD screenshots, 20 Dec): an FVG and its OB (candle 1 of the FVG, sits on top of it in a sell) = ONE zone;
   reaction can come at the FVG or (if none there) at the OB; touching the OB ends the FVG part (a CHOCH whose leg swing
   already reached the OB = the OB's reaction); the zone dies on a close beyond the OB's far edge; one trade from the FVG
   then one more from the OB is allowed (one after the other). Stop for a direct last-POI entry: a swing just beyond the
   POI + buffer, else (none / far) the POI edge + buffer ('just beyond' distance still open; Q23 rest waits for trade
   examples). LIQUIDITY (checkbox A): chart-tf only; any swing high OR any bullish candle (its HIGH) in the left leg (no
   sweep needed) = trapped buyers (mirror for buys); the nearest one below the POI, anywhere in the leg (also below 50%);
   taken = a wick above it (a close above also fine), the tap candle itself may take it; price reaching the POI takes all
   below it -> in effect the filter = 'the POI has liquidity in front of it' (asked the user to confirm). In-between / just
   before the POI / equal highs: still to be shown.
   More answers (20 Dec): liquidity filter A = optional (OFF); a bullish candle's high counts only if a later wick / close
   goes below that candle's low (trapped buyers); the FVG's candle 3 can count, candle 1 (OB) / 2 not; each POI dies on a
   close of ITS OWN tf; liquidity on the chart tf. RETRACEMENT (4h example of a daily down leg): the 4h CHOCH up broke the
   strong swing high that gave the strong 4h BOS down (same level as the daily liquidity) = the daily is ready for its
   retracement. Retracement CHOCH must be STRONG = checkbox, ON by default (OFF = any valid CHOCH); it needs its own sweep
   check one tf above (4h -> 1D); taking liquidity is not a rule; the retracement stays started until a new daily leg.
   A 4h CHOCH back WITH the trend AT a POI = a reaction (4h >= the POI's CHOCH tf, so it counts).
   Q41 = b: a 4h CHOCH back with the trend BEFORE price reached the 50% line (no POI touched) ENDS the retracement -> a
   new 4h CHOCH up is needed before POIs are looked at again. 50% LINE = a POI too: price touches the 50% line (even with
   no POI there) + a CHOCH of the aligned tf -> trade. Q42 aligned tf of the line = a POI of the LEG's tf (daily leg ->
   1h, any CHOCH at or above); Q43 touching the line is enough (sweep = checkbox A); Q44 stop = the retracement's extreme
   + buffer; Q45 a POI further on still gives its own trade (line = one trade, each POI one). The retracement CHOCH (one
   tf below) matters ONLY before the 50% line: price at the line / a 50%+ POI WITHOUT it -> still look for the aligned
   CHOCH there. Q46 yes: liquidity taken JUST BEFORE the line (line not touched) + aligned CHOCH = entry; Q47 'just
   before' = a setting, % of the leg, default 10%; Q48 no retracement CHOCH needed. A trade from the 50% LINE (no POI)
   ALWAYS needs a liquidity sweep first (changes Q43; POIs keep the optional checkbox A). Q49 that liquidity may be
   ANYWHERE in the left leg (not only the 10% zone); Q50 same types as for POIs (swing high / trapped bullish candle
   high, chart tf, wick enough). Q51 yes: when the line is NOT touched, price must still come within the 10% of it.
   Q52 LIQUIDITY TYPES (line + checkbox A) = (1) the SMC file's IDM rule mirrored: a minor swing (high[1] > high[2] and
   > high, f_pq msHiP / msHiB in the SMC file) in the left leg, the NEAREST one before the POI / line; taken = a wick
   beyond; + (2) the trapped bullish candle: its high, valid once a later wick / close goes below its low (mirror buys).
   REACTION / ENTRY (v1.0 menu A-G offered): Q53 the user picks the entries himself (checkboxes; defaults asked);
   Q54 the reaction swing must be made AFTER the POI tap; Q55 reaction CHOCH STRONG = checkbox, ON by default (OFF = any
   valid CHOCH); Q56 user: price cannot reach the stop before the entry (limit on the way) - asked about gaps / target
   first; Q57 stop = the leg's swing + buffer (as v1.0). Q56 more: a candle OPENING beyond the stop = cancel (no trade);
   price reaching the target before the fill = cancel. Q58 entries A-G = own checkboxes, defaults B + D ON.
   TARGET: Q59 default Higher leg (chart leg's extreme / BOS* level); Q60 Whichever comes first, 3R; Q61 minimum R 0 =
   off (small reward does not matter); Q62 ADD break-even / partial close / trailing stop settings (all OFF; details
   asked Q63-65).
000000000. **SMC Fractal Strategy v1.0 (20 Dec 2026)**: the user adds it as a NEW strategy and reports TradingView errors /
   warnings (parser only here). Then: internal / inner structure rules 'in chunks' (the user explains them); offered to fix
   the OrderFlow strategy's pause + force close. Test bench: tools/sfs_test (README).
00000000. **SMC OrderFlow SETTINGS STUDY (19 Dec 2026, user: best settings per chart 1m..1M + combined, as many tests as
   needed)** - FINISHED: SMC_OrderFlow_Settings_Study.xlsx (1m..1D, FINAL ANSWER sheet = tools/sof_opt/results/final.txt:
   1m / 5m / 15m no edge; 1h SIMPLE min 14 / trigger 5 / 2R / buffer 3 = +0.16 / +0.26R, after swap +0.10 / +0.19, 147 trades;
   4h ~0 and 1D negative after swap; tuned points overfit). Earlier checkpoint text: (15m / 1h / 4h / 1D; builder tools/sof_opt/mkxlsx.py,
   research.py + atr.py, results in tools/sof_opt/results). 5m research was running, 1m not done. Tuned settings fall to ~0R
   on 2024-26; best-supported = 1h, 0.5 ATR stop from the entry, 2R (+0.13 / +0.24R, small sample). Earlier: INTERRUPTED by the session limit. Scripts + findings so far: `tools/sof_opt/README.md` (record / replay / fast
   checked = the indicator's own signals; outcome on the 1m path with FxPro costs). 15m: defaults -0.15R, the pool ~0R before
   costs, models do not hold out of sample (ceiling ~+0.05R) - likely answer: no setting gives a proven edge; best levers =
   bigger stop buffer, HTF bias / HTF zone / HTF agrees / strong. Recordings (scratchpad opt/rec, ~40 MB each) are NOT saved -
   re-record with runall.py / runx.py (1m ~1 h with 2 workers, 4 GB each). Also delivered before it: the strategy file.
0000000. **SMC OrderFlow by EnthraX v1.0 (19 Dec 2026)**: the user adds it as a NEW indicator (Pine Editor -> new blank
   indicator -> paste -> Save -> Add to chart) and reports TradingView errors / warnings (not compiled here). Too many / too few
   signals -> the minimum points (tooltip has the table). Not profit-tested. footprint (F33, OFF) / syminfo.volumetype unverified.
000000. **OrderFlow Signals by EnthraX v1.1 fix 1 (18 Dec 2026)**: the user adds it as a NEW indicator (Pine Editor -> new
   blank indicator -> paste -> Save -> Add to chart) and removes v1.0; checks the B / C / D sections and the table title 'v1.1'.
   Not compiled here: request.footprint names (F33, OFF by default) and syminfo.volumetype unverified on TradingView. If the user
   wants fewer signals: min score 12 (1m ~10 a day) or 14 (~2 a day) - their choice, default kept at 10.
00000. **SMC Structure + Fractal FVG + OB by EnthraX v1.0, fix 3 (18 Dec 2026)**: the user compiles it (fix 2 = CE10117
   108,489 + the short title warning; both fixed, see Versions). If CE10117 again, that number is a 6th exact point (rebuild
   the models from the notes); next room without losing a function: look-only inputs still visible (the 15 'Show text'
   toggles, ~60-160 tokens each) - needs the user's OK. Offered: save the bench / suite / token-model scripts in tools/
   (needs the user's OK - new files).
0000. **OB + FVG Strategy v1.0 delivered (Dec 2026)**: TradingView compiled it (0 errors); the 128 inline warnings were fixed
   (see Versions) - the user re-adds the file and confirms 0 warnings. Offered: save the build + test scripts into tools/ (needs
   the user's OK - new files); fix the same inline warnings in the v3.3 / v17.3 indicators (127 / 161). Not profit-tested beyond
   the bench numbers. No MT5 EA for it yet.
000. **Early CHOCH rule (28 Oct 2026)**: the user says my reading is still partly wrong and will send screenshots of the
   exact rules later. Wait for them, restate the rule with numbers, then re-test (the study scripts were in the session
   scratchpad ec/ - gone in a new session; rebuild from the 'Early CHOCH' notes above). Likely gaps: which leg the 50% is
   measured on, and which structure the CHOCH comes from (the main CHOCH the strategy trades or the smaller internal one -
   in the engine a main CHOCH always closes beyond the start of the latest leg, so it is never 'before 50%' of that leg).
00. **Group 41**: ask the user to attach the EA once with "save the calendar to a file" ON and send
   SMC_calendar.csv -> test the REAL news list (CPI, FOMC ...) on 2021-2026. With group 29 releases only
   (1m, user settings): none -18,514 / windows -18,844 / +pre 1 h -18,708 / 2 h -18,302 / 4 h -18,070,
   all -0.13R per trade (tools/ea/preeffect.py) -> news blocking does not change the edge.
0a00. **v15.2 delivered (see Versions)**: the user compiles both (TradingView, MetaEditor F7). TradingView estimate ~99,781 of
   100,256 (v15.1 ~99,459 compiled): if CE10117, make room in the table texts (f_stTab1..4) or drop the EMA filters only with the
   user's OK. Kill zones / C5 / C6 not profit-tested here (the user said no test).
0a0. **v15.1 delivered (see Versions)**: the user compiles the 3 files (TradingView x2, MetaEditor F7) and reports errors. The
   complete TradingView file is CLOSE to the token limit (estimate ~99,450 of 100,256; v15.0 at ~98,500 passed): if CE10117, the
   no RSI / EMA file still fits (~97,690) and the next room is the table texts (f_stTab1..4). Zone / MSS / pause modes were NOT
   profit-tested (the user did not ask) - only the target / mode grid (see data). CE10235 + barstate.islast warning FIXED after
   delivery (see Versions). Then Strategy Tester + demo.
0a. **v15.0 delivered (see Versions)**: the user compiles the 3 files (TradingView complete + no RSI / EMA, MetaEditor F7) and
   reports errors. If TradingView says CE10117 again: my token model is only 2 points (fix2 104,405 / 34,058 outline tokens;
   v14.0 100,771 / 30,725) -> compiled ~= 100,771 + 1.09 x (tokens - 30,725); more room = the zone engine / table texts.
   The F1-F5 list below is what v15.0 built (kept for reference).
   OLD: **v14.0 TradingView FAILED CE10117: 100,771 tokens (limit 100,256, over by 515)**; v13.1 passed -> my estimate (104,405 x
   tokens / 34,058 = ~94,200) was WRONG: the marginal cost is about 1 compiled token per outline.py token (fix 3 removed 4,263
   -> about 4,300; v14 added 930 -> about 1,000), with a big fixed part. Calibrate from now on: compiled ~= 100,771 + (my tokens
   - 30,725). Next version (number not given yet) - user features being collected, NO build before written permission:
   F1 (confirmed): new switch at the end of section 4 "Use closer / further, the rule 3 distance and the leg size on the
   1-minute chart only", ON by default (user's wish): on charts above 1 minute ignore skip closer / further (old boxes AND the
   separate-unit boxes), the v13.1 min stop % of the price (stMnPct / InMnPct, user said make it 1m-only too), the rule 3
   'near the broken level' distance (rule 3 itself still works; no fall back there), and the leg size min / max. Seconds
   charts count as 1 minute. Big signal candle: TWO boxes sharing the one unit dropdown - the old box = 1-minute (and seconds)
   charts, a new box (default 0 = off) = all charts above 1 minute; not tied to the switch. Make room in TV by compacting code
   (no feature removed - the user said so). F2 (CONFIRMED): REMOVE completely the loss mark "Start again from the base
   risk when the losses carried reach" (section 7: stLmOn / stLmAmt, EA InLmOn / InLmAmt, table row 50 / EA row, counters
   cntLm); KEEP the hard-cap choice "Start again from the base risk (forget the losses)" (CAP_BASE) - the user
   confirmed. F3 (mostly answered; my model of the zone life sent for confirmation): 3 new 'Take trades on' modes CHOCH /
   BOS / CHOCH+BOS "- HTF order block zone", ALL chart timeframes, always WITH the HTF direction. Zones searched on the HTF +
   the 2 timeframes above it (1m chart: 15m / 1h / 4h; 15m chart: 4h / 1D / 1W), inside the HTF leg's pullback zone (line
   setting, default 50%; at ~50% only OBs, FVGs only beyond the line). New settings: 'only the biggest timeframe's zones
   count' (ON = biggest present wins, OB + FVG together; OFF = all count); 'use order blocks'; 'use FVGs'; 'FVG: only its far
   half (touch at its 50% line)' (OFF = whole FVG, touch at its near edge); 'second visit counts if it takes the first
   visit's liquidity' (OFF = it does not). OB = last opposite candle before a move that leaves an FVG (zone = its high-low).
   A zone DIES only when a candle of ITS OWN timeframe closes beyond its far side (15m zone -> 15m close, 1h -> 1h, 4h -> 4h)
   or the HTF leg changes; a wick beyond (even above the 100% swing) is fine. After a touch, EVERY with-HTF chart CHOCH counts
   while the zone is alive and price has not closed beyond it (user's example: sell, buy CHOCH ignored, next sell CHOCH below
   the zone taken); a CHOCH after the zone died needs a NEW zone. Entry / stop / target as now. EXTRA setting (asked last):
   'the HTF CHOCH* line counts as a zone' - after an HTF BOS, the HTF CHOCH* line (100%, the leg start) works like a zone:
   chart price reaches it, no HTF candle closes beyond it, then the chart CHOCH back with the HTF -> trade (mirror for buys).
   FULL LIST + suggestions (zone line 50, biggest-tf ON, OB ON, FVG ON, far half ON, second visit ON, CHOCH* line ON, dead
   zone cancels a waiting order, both OB + FVG off = error, version v15.0 both files, no notes) SENT, asked WRITTEN permission. F4 news switch: answers =
   my suggestions (above 1m ignore windows 1-3, automatic US news, EA calendar news, 'no new trades before news'; US
   holidays keep working; default ON; end of section 10). F5 confirmed by the user's earlier message.
   F5: 'Take trades on' keeps ONLY 6 choices: CHOCH only, BOS
   only, CHOCH and BOS + the 3 OB-zone modes; REMOVE favourable / against / auto (9 choices). (Favourable = the section 4
   'Higher-timeframe filter' switch - same trades.) EA: give the new modes NEW enum numbers so old .set values 3-11 do not
   silently become OB modes. F6..: waiting for the user.
0. **v15.0** (v14.0 superseded): the user compiles all 3 (TradingView x2 + MetaEditor F7) and reports errors / warnings.
   (v13.1: MetaEditor 0 errors, TradingView fix 3 confirmed working by the user.) Then
   Strategy Tester (Every tick based on real ticks) and a demo account. Fix compile errors with a patch, re-run
   `tools/ea` checks before delivering.
1. **Waiting for the user's data**: v11.1 one-year backtests 2023, 2024, 2025, 2026 (loss recovery,
   floor, groups 36 / 37, daily limits all OFF, Properties initial capital 100,000), MT5 XAUUSD M1 bars
   2023 -> today [RECEIVED: tools/data/gold_m1_utc.npz, 2021-2026], optional 2025 runs (against mode; equilibrium ON). Then: edge per year, stop-size rule,
   target from each trade's best point (MFE), hours / days, with vs against the HTF, streaks. Choose
   rules on 2023-24, check them on 2025-26, report in plain English -> next version.
2. **ATR minimum stop: tested, NOT recommended** (v11.2 became the stop buffer unit) (see above). Edge monitor (pause when the win
   rate of the last N trades falls below X%) not tested. The 5.75-year loss is the real issue: confirm
   in TradingView (v11.1 one-year backtests), then test any new idea on the 5.75 years BEFORE building.
3. **Open question**: the auto mode's alternatives - (b) opposite trades from the HTF break until the
   equilibrium touch, then NOTHING; (c) the same, then BOTH directions. Not decided yet.
