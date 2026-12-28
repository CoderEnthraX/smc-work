# The rule (plain words) - gold, 15-minute candles

## Data
`gold_2011_2014.npz` and `gold_2021_2026.npz` (numpy). Every row = one minute that had prices: `t` = open time of the minute
(unix seconds, UTC), `o h l c` = mid prices in dollars, `sp` = the spread in dollars. Minutes without prices are missing.
Work on each file on its own (nothing is carried from one file to the other).

## 1. Candles
A 15-minute candle = all minutes with the same floor(t / 900). A quarter hour without any minute has no candle (it is skipped,
the next candle simply follows).

## 2. Trading day
New York clock with US summer time. A new trading day starts at 17:00 New York. A trading day exists only when it has at least
one candle (a candle belongs to the day in which it opens). Close of a day = close of its last candle.

## 3. Trend vote (at the close of candle i)
For n = 10, 15, 20, 30, 40, 60: compare the close of candle i with the close of the n-th existing trading day before the
trading day of candle i (n = 1 would be the day before). Above = +1, below = -1, equal = 0. A look-back whose day does not
exist yet (start of the file) is left out. Vote = sum / number of look-backs that exist (no look-back at all: vote 0).
Trend UP when vote >= 0.5, trend DOWN when vote <= -0.5, else no trend.

## 4. Rest (quiet time)
Candle j is a "new extreme of n candles" when its high >= the highest high of the last n candles (candle j included) or its low
<= the lowest low of the last n candles (included). At the start of the file the window is just shorter.
rest_n(i) = number of candles since the last new extreme of n candles (0 when candle i itself is one).
REST(i) = the biggest of rest_50 / 50, rest_100 / 100, rest_150 / 150, rest_200 / 200.

## 5. Last big extreme
Go through the candles in order: candle j has a new 500-candle high (like in 4, n = 500) and no new 500-candle low -> state UP;
a new low and no new high -> state DOWN; both or none -> state stays. Before the first one: no state.

## 6. Place in the range
P(i) = (close - lowest low) / (highest high - lowest low) of the last 50 candles, candle i included.

## 7. Conditions
BUY(i): trend UP, REST(i) >= R, state UP, P(i) > 0.75.
SELL(i): trend DOWN, REST(i) >= R, state DOWN, P(i) < 0.25.
Three levels of R: 0 (no quiet time needed), 0.6 and 1.0. Every level is calculated on its own.

## 8. Signal
A buy signal at candle i when BUY(i) is true, BUY(i-1) was false, and i minus the candle number of the last buy signal is at least 32.
The same for sells (own counter).

## 9. Trade
Entry = open of the first minute in the file after the signal candle's last minute (no such minute: no trade).
Stop = lowest low of the last 100 candles, signal candle included (buy) / highest high (sell). Risk = distance entry - stop; not
above 0 = no trade.
Then go through the minutes, the entry minute first: when the minute touches the stop (low <= stop for a buy, high >= stop for a sell)
the trade is lost = -1 R; otherwise when it reaches the target entry + k x risk (buy: high >= target; sell mirrored) it is won = +k R.
Stop first when both happen in the same minute. Targets k = 1, 2, 3, every target on its own. A trade that has neither after
57,600 minute rows (rows of the file, the entry minute included), or at the end of the file, is "open" and left out of the statistics
of that target.
Cost in R = (spread of the entry minute + 0.07) / risk. Net result = result - cost.
