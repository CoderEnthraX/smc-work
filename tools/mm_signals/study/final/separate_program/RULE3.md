# The final design (plain words) - gold, 15-minute candles

Sections 1 (candles), 2 (trading days and weeks), 3 (SCORE), 4 (CALM: A14 / A250 < 1) and 7 (trade: entry, stop, results, cost) of RULE2.md stay exactly as they are. New:

## 8. Three moves
L(k) = natural logarithm of the close of the k-th last CLOSED day before the day of candle i (k = 1: the last closed day).
S = 1.2533 x average of |L(k) - L(k+1)| for k = 1 .. 60 (60 numbers).
MOVE(n) = (ln(close of candle i) - L(n)) / (S x square root of n), for n = 60, 120, 250.
UP(i): MOVE(60) > 0 and MOVE(120) > 0 and MOVE(250) > 0. DOWN(i): all three < 0.
At least 250 closed days must exist before the day of candle i (then L(250) exists), otherwise neither.

## 9. Trigger
H50 / L50 = highest high / lowest low of the last 50 candles, candle i included. POS(i) = (close of candle i - L50) / (H50 - L50) - 0.5 (0 when H50 = L50).

## 10. Signals
BUY(i): UP(i) and POS(i) >= 0.4. SELL(i): DOWN(i) and POS(i) <= -0.4.
A buy signal at candle i when BUY(i) is true, BUY(i-1) was false, and i minus the candle number of the last buy signal is at least 16 (no last one: fine). Sells the same with their own counter.
Every signal is a STAR when, at that candle, all three are true: |MOVE(250)| >= 0.8 ; CALM(i) ; SCORE(i) >= 0.37 for a buy, <= -0.37 for a sell. Otherwise it is a DOT.
(The star is only a mark on the signal. It does not change which signals exist.)

## 11. Output
For each data file `out3_<file name>.csv` with the columns
t_signal (open time of the signal candle), side (1 / -1), star (1 / 0), move60, move120, move250, pos50, score, a14_over_a250, t_entry, entry, stop, r1, r2, r3 (+k won, -1 lost, empty = open), cost_r
and a table: STAR and DOT, buys and sells: number, win % and average net R for k = 1, 2, 3.
