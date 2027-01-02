# Major Minor Signals by EnthraX - rules read from the user's 40 + 6 pictures (28 Dec 2026)

Job: a Pine v6 indicator (.txt) that gives the same BUY / SELL arrows and the same look as an indicator on the user's chart
(OANDA XAUUSD, 15m). Written OK: "Give me the trading view indicator. Pine script in a text file. With the same looking layout."
Own name only (EnthraX), never the other author's name. File: `Major_Minor_Signals_by_EnthraX_v1.0.txt` (repo root).

## The rule (25 of 25 arrows, 16 Nov - 28 Dec 2026, 0 extra)
- Minor swing = zigzag of new highs / lows of the last 100 candles (99..120 fit). A further extreme moves the swing and DELETES its arrow
  (that is how losers vanish).
- Major swing (star) = the same zigzag with a rolling 7-days-by-time window (5.25 .. 21.75 days fit).
- BO price = swing +- 1.0 x WMA(true range, 14) of the candle BEFORE the swing candle.
- Signal = first CLOSED candle after the swing that closes beyond the BO price while WMA(close, 14) turns / runs that way (= close beyond SMA 15).
- Main trade = last Major signal: SL = swing -/+ 3 ticks, TP = week low + 62.5% of the 7-day range at the signal (SELL mirrored),
  entry = round number (3580.000; my best guess: last round 10 between the BO price and the close, else the close).
- Range % = (last closed close - week low) / (week range); ATR % = WMA(TR, 14) incl. the live candle / price; zones = outer 12.5%;
  "Next" = the nearer zone (guess); bars = last closed bar - signal bar; 1 "pip" = 0.001; hover times = New York.
- Real result of ALL arrows (FxPro 15m 2021 - Oct 2026, costs in): 69% of the arrows are deleted later; 1R 49.0% win -0.058R,
  2R 33.3% -0.039R, 3R 25.1% -0.033R = loses a little. Only the arrows left on the chart: 1R 95.5%, 2R 85.3%, 3R 71.5%.
  On the user's candles since 16 Nov: 55 shown live, 30 deleted, 25 kept.

## Layout (measured)
- Table top left, 3 columns, 6 rows, size 8, bold except row 4, rows 1-4 merged: "XAUUSD  .  M15   8m 51s" #F2F5FE on #1B1D24; "MAIN BUY  +8565
  pips" #FF5D73 on #16070C; "Next  LONG zone" white on #080609; "Range 21.2%  ATR 0.12%" #C2C5CD on #111015; "Major | BUY | 285 bars", "Minor |
  BUY | 21 bars" white on #0B0B0F, BUY cell #DDE8FF / #050D1F (SELL cell guess #FFDDE4 / #1F050B).
- Arrows label.style_arrowup / down size normal, BUY #26E3B0, SELL #FF4D64; tip BUY = min(low - 0.38 ATR, min(low before, low after) - 1.5% of the
  visible price range), SELL mirrored.
- Signal candle body blue (#2586FA; a line open -> close, 4 px at ~7.6 px per bar).
- Dot "." size 10 / star U+2721 size 12, label.style_none at the swing price, grey.
- Entry line white solid 2, SL #FF5D73 dashed 2, TP green dashed 2 + band +-0.6% of the visible range, all from one bar before the signal, extend
  right; Major High / Low grey-blue dashed 1 from the swing, text light blue; PDH / PDL orange dotted 1 from the day's first bar.
- Line texts bold size 8 on chart.bg_color: last bar + 2 (label_left) when the last candle is visible, else at the right visible bar (label_right);
  minimum gap 4.7% of the visible price range, thin leader line in the live view.
- Name at the bottom centre, small bold grey, about 4% above the bottom.
- Hover texts: arrow "Minor BO BUY  3588.546 / Pivot 3581.675  2026-12-28 08:30 / BO confirmation only"; dot "Minor BUY / 3581.675"; BUY + SL text "MAIN BUY
  3580.000 / SL 3567.927   TP 3667.158 / ACTIVE"; TP "PROGRESS TARGET / 3667.158 / TRACKING // 10% // TO TP 78698.0 PIPS / ANCHOR 3580.000 // RANGE
  87158.0P"; "Last Major Low / 3567.930"; "PDL / 3606.640"; table row 2 "MAIN BUY active +12420 pips" + the main text; row 3 "Next: LONG reversal zone /
  Waiting for the current directional reversal zone."; row 4 "1W / from - to / Low High / Long zone 11.5% away / Spread --"; bars cells "BO confirmation
  2026-12-28 09:00".

## Files
base.py (candles + lists S / S23 of the signals), eng.py (the rule), win.py (7-day window), all.py (CSV + picture candles, signals 23-25), chk25.py,
joint.py (search over triggers), rules.py, life.py (arrows shown / deleted), perf.py + perf.out (real result), tbl.py (ATR %).
m15.csv.gz = the user's OANDA 15m candles (unpack to m15.csv), px_candles.csv = candles read from the pictures (px.pkl).

## The file + its tests (29 Dec 2026)
`Major_Minor_Signals_by_EnthraX_v1.0.txt` (462 lines, 36 inputs). tests/ runs the file's OWN Pine as Python (needs side by side: gk/ = this folder with
m15.csv unpacked + px.pkl, m3/ ob/ of12/ = tools/sfs_test, mm/ = tests).
- t25.py: 25 of 25 arrows on the exact candle, 0 extra, 3 stars, BO / SL / TP / range / ATR / bars / hover texts of the live picture.
- cmp.py 0..5: every candle against ref.py (the rules written again): 16 runs 1m .. 1D, history + live, changed settings = 0 wrong; max 93 lines / 179
  labels, nothing auto-deleted. Found + fixed: an exactly flat average was decided by rounding (now flat = no signal).
- last.py 0..3: main trade, table, lines, texts at 640 random moments with the newest candle open = 0 wrong; rare.py = new week high / low and the target
  reached on the open candle + a 101-candle window.
- plant.py: 16 planted mistakes, all caught (3 of them only by rare.py).
- draw.py: draws the output as a picture (compared with the user's screenshot).
Not compiled by TradingView here (parser only).

## v1.1 (29 Dec 2026) - look only, signals = v1.0
`Major_Minor_Signals_by_EnthraX_v1.1.txt` (47 inputs; 5 new at the end of section 4, 6 in section 6 Compare mode). User: arrows tiny when zoomed out, blue candle only a thin line, line texts +2.
- Arrow = label TEXT U+1F805 / U+1F807 (label_up / label_down without background, size 32): same screen size at every zoom. Original measured: 18 x 36 px, head 16 px
  high, stem 4 px, at every zoom. y = lowest low (highest high) of the signal candle and its neighbours; the label keeps its own pixel gap. Types Triangle / Chart arrow (= v1.0).
- Blue candle = line as wide as the candle body; pixels from the visible candles: 'Width of the chart in pixels' 1455 / (visible + free space right max(10, 12%)) x TradingView's
  body rule. Goes away with the arrow like the original (no blue candle without an arrow in its 40 pictures). 'Painted for ever' = plotcandle, exact, but stays blue after a removal.
- Line texts size 10 (was 8).
- Checks: tests/oldnew.py (v1.0 = v1.1: alerts, signals, trade, table, line places), t25, cmp 0..5, last 0..3 = 0 wrong; look2.py = picture of both looks on one chart, lim.py = drawing limits. Glyph / widths NOT seen on TradingView yet.
- 1h photos (user, 29 Dec): both Major arrows + SL 3567.927 + BUY 3600 match; TP original 3746.958, ours 3739.899; the original's BUY / SL / TP lines start 2 candles after the signal
  (21:30 IST), ours 1 candle before it.
- COMPARE MODE (user's wish, OFF by default): both indicators on one chart. Orange triangle = our BUY, pink = our SELL, 9% of the visible range further away, 'M / m dd HH:mm' (IST)
  of the signal candle at the newest 30, thin bar in the signal candle, letter M / m left of the swing, thin dotted yellow lines with texts on the left side, table to the other side, no
  name, two invisible plots make room on the price scale. 'Signal signs: extra distance' (section 4) moves the signs in the normal look.

## v1.2 (29 Dec 2026) - fitted to the original on every timeframe (rules: match/NOTES.md, last part)
`Major_Minor_Signals_by_EnthraX_v1.2.txt` (48 inputs). tests12/ (needs the same side-by-side folders, fit/ = data, fiteng, trade, want, base15): pics12 = the 57 arrows + stars of the pictures: 56 right, the
57th (1D 14 Mar 2022) one candle later because the average is flat to 0.001 (other feed); c12 0..19 = the file's own Pine against separate rules, every candle, 1m .. 1M incl. 3m / 30m / 2h / 3h,
~120,000 candles: 0 wrong, 0 auto-deleted; last12 = open candle (table, lines, nothing placed far back by candle number): only +-1 pip rounding ties; plant12: 8 of 12 planted mistakes caught
(the other 4 need cases these candles do not have); set12 = 6 other setting sets. Parser OK, not compiled by TradingView. Arrow size 56 / distance are calculated from the measured pictures, not seen.

## v1.3 (29 Dec 2026)
`Major_Minor_Signals_by_EnthraX_v1.3.txt` (48 inputs; iZn -> iCan "cancel when the target is reached first"). New main trade engine, range windows, one daily request for 1W+ (f_day), row 3, star before its arrow, looks.
tests13/ (put next to gk/ m3/ ob/ of12/ fit/): t13 = state per timeframe as in the pictures; c13 0..19 = own Pine vs ref13 (separate rules) every candle 1m .. 1M: 0 wrong (one 0.001 tie on 5m; 1W / 1M only the
unfinished last candle of the test data); pics13 56 of 57 arrows; last13 0..7 open candle ~380 moments: only half-pip ties; fday = the file's daily window 5,593 days 0 wrong; plant13 / pl2: 13 of 15 planted
mistakes caught, "number beyond the swing" can never matter, stop + target in one candle of a running trade never came up (by reading). of12/ofrun.py line 281 must use d.TCl when present. Parser OK, not compiled by TradingView.

## v1.4 (29 Dec 2026)
Rule wrong (an opposite Major swing replaced a running trade); see match/NOTES.md. Replaced by v1.5.

## v1.5 (29 Dec 2026) - final main trade rule from gold + BTC + EURUSD (rules: match/NOTES.md, last part)
`Major_Minor_Signals_by_EnthraX_v1.5.txt` (48 inputs). New: ARM -> WAIT -> trade, stop in pips (forex 0.0001), opposite arrow ends the setup, a running trade ends only at SL / TP, range window from the candle's close, row 3,
look of planned trades, own arrow for the rare Major signal without a Minor one. 'Cancel when the target is reached first' is OFF now.
tests15/ (put next to gk/ m3/ ob/ of12/ fit/ and the files of tests13/ + tests/cmp.py; btc/ = get.py, sim.py + 15m.npy / 1h.npy made from btc_coinbase.npz: t = seconds, p = o h l c x 100):
- build15.py = v1.4 -> v1.5; ref15.py = the rules written again; c15.py 0..25 = the file's own Pine against ref15 after every candle: user's candles 15m 1h 4h 1D 1W 1M 5m 1m, FxPro gold 1m .. 4h (5 live), Coinbase
  15m .. 4h = 140,000 candles 0 wrong, nothing auto-deleted (range only: first 61 candles of 1D, 9 months that end on a weekend = the reference counts from the calendar month end).
- last15.py 0..11 = open candle, table, lines, texts, styles, colours, arrows, 830 moments incl. EURUSD-like prices with 5 decimals: 0 wrong. set15.py = 12 setting sets, history + live.
- pic15.py = state per picture: 10 gold timeframes + BTC 30m / 1h / 4h as in the original; pics15.py = 56 of 57 arrows. No EURUSD candles here (network).
- plant15.py / plant15b.py / both15.py = 30 planted mistakes, 30 caught (the last two look for / make the rare moments). cntx.py = how often a Major signal has no Minor arrow.
- m5, score5 / 7 / 8 / 9, tfchk, trg = search of the trigger; px2.py = CONT BUY measured. Parser OK, declared before use OK, not compiled by TradingView.

## v3.1 (2 Jan 2027)
`Major_Minor_Signals_by_EnthraX_v3.1.txt` from v3.0, tests_v31/ (put next to the files of tests_v30/): build_v31.py; sig31.py = signs + MACD arrows against the study's separate engine; off31.py = new add-ons OFF = v3.0; live31.py = drawing limits;
plant31.py = 14 planted mistakes (the volume one only shows with setting set 2 on 30m / 1m); order_both.py = which signal comes first does not matter.
