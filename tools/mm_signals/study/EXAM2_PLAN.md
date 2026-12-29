# Second (last) exam - written BEFORE the hidden years were opened

Why a second exam: the first new rule failed the first exam (2015 - 2020: 51.5% at 1:1). All years May 2011 - Oct 2026 are now known.
Never used until now (locked in the loader, only the number of rows and the clock were checked):
* gold 15-minute candles June 2004 - April 2011 (file XK, public GitHub repository BaseMax/XAUUSD-LSTM)
* daily closes of gold futures April 1975 - April 2011 (public GitHub repository robcarver17/pysystemtrade), and of about 60 other futures markets

## The one finished rule ("aligned + calm")
On the 15-minute candle close (trading days start at 17:00 New York):
1. Place in a range = (close - low) / (high - low), 0% .. 100% (cut at 0 and 100). Eight ranges: today so far, yesterday, this week so far, the last 10, 20, 50, 100, 200 closed days.
2. Average place >= 87% = BUY side, <= 13% = SELL side. (STAR: 92% / 8%.)
3. Calm market: average true range of the last 14 closed days (in % of the price) is below its average of the last 250 closed days.
4. Signal = first candle where 2 + 3 are true; the same side needs a pause of 16 candles. Entry = next candle's open. No signal in the first 250 days of the data.
5. Stop = lowest low (highest high) of the last 100 candles. Targets 1, 2, 3 times the risk. Stop first when a candle touches both. Cost 0.012% of the price.
Daily version for the futures closes: ranges of the last 5, 10, 20, 50, 100, 200 closes, average place >= 86% / <= 14%, calm = 14-day / 250-day average of the daily move.

## What the known years say (chosen on them, so too good)
15m, 2012 - 2025, same file: 1,143 signals: 62.0 / 46.6 / 36.7% at 1:1 / 1:2 / 1:3 = +0.23 / +0.38 / +0.46R; one trade at a time 277 / 179 / 147 trades 60 / 41 / 31%.
Not calm: 46.8 / 28.5 / 21.2% = -0.07 / -0.15 / -0.16R. Any calm candle 51 / 35 / 27%. Futures closes 2012 - 2024: next day +0.146 of a normal day (t +2.1), not calm +0.041.
64 other markets 2011 - 2024: next day +0.034 (t +3.1), plus in 49 of 63. So the honest guess for gold is SMALLER: about 54 - 57% at 1:1.

## Questions and pass marks (fixed now)
P1. 15m candles June 2005 - April 2011: win rate at 1:1 at least 53% AND result at 1:2 after costs above 0 AND better than any calm candle of the same side and year at 1:2.
P2. Gold futures closes 1976 - April 2011, aligned + calm days: next-day move in the direction of the signal above 0 with t >= 1.65 (weekly blocks).
Verdict: both = CONFIRMED (small edge, the numbers of the exam are the ones to tell). One = UNCLEAR (may be offered as an option, said openly). None = DROPPED, no more searching on gold.
Side questions (no verdict): star grade; calm against not calm; opposite trades; other borders (81, 84, 90%); 30m / 1h / 4h candles; other stops; the machine models trained on 2011 - 2026; the old v1.0 arrows; the first failed rule; other futures markets before May 2011 (is it a general law?).

Program: exam2.py, parts main ctrl tf ml old day fut. Opened once; nothing is changed afterwards.

---
# RESULT (opened once, 29 Dec 2026; nothing changed afterwards)
P1 PASSED: 15m June 2005 - April 2011: 523 signals 55.4 / 42.5 / 32.8% at 1:1 / 1:2 / 1:3 = +0.10 / +0.26 / +0.30R after costs; better than any calm candle of the same side and year by +0.029R (1:1), +0.051R (1:2), -0.045R (1:3).
 Buys 496: 57.5 / 44.6 / 34.6%; sells only 27: 18.5% (gold went up 4 times in these years). Star 339: 60.8 / 45.8 / 36.1% = +0.21 / +0.36 / +0.43R. One trade at a time: 109: 55.0%, 76: 40.8%, 58: 32.8%.
P2 PASSED: gold futures closes 1976 - April 2011: 1,519 days, next day +0.118 of a normal day (t +3.4), 7 of 7 sub-periods in plus; not calm +0.029 (t +0.8).
VERDICT: CONFIRMED, small edge. The numbers of the exam are the ones to tell.
Not confirmed on the 15m candles: 'calm is better than not calm' (not calm 498 signals 58.2 / 42.1 / 33.2%). Confirmed on the daily closes and on 50 other futures markets (calm +0.076 t +9.7, not calm +0.042 t +5.6).
Old v1.0 arrows in the same years: Minor 2,423: 50.1 / 34.4 / 27.1%, Major 941: 52.0 / 35.2 / 26.8%. First failed rule: 52.4 / 38.3 / 29.5%.
