# The rule (plain words) - gold, 15-minute candles

## Data
Two numpy files. `gold_2021_2026.npz`: every row = one minute that had prices. `gold_2004_2011.npz`: every row = one 15-minute candle.
Fields: `t` = open time of the row (unix seconds, UTC), `o h l c` = mid prices in dollars, `sp` = spread in dollars. Times without prices are missing.
Work on each file on its own (nothing is carried from one file to the other).

## 1. Candles
A 15-minute candle = all rows with the same floor(t / 900). A quarter hour without any row has no candle (it is skipped, the next candle simply follows).

## 2. Trading days and weeks
New York clock with US summer time (use a real time zone database; in 2004-2006 the summer time started on the first Sunday of April and ended on the last Sunday of October,
since 2007 it starts on the second Sunday of March and ends on the first Sunday of November). A new trading day starts at 17:00 New York. A trading day exists only when it has at
least one candle (a candle belongs to the day in which it opens). A trading week starts on Sunday 17:00 New York (= the trading day that starts Sunday 17:00 and all that follow until the next Sunday 17:00).
Day open / high / low / close = from its candles. "Closed days" = the trading days that exist before the trading day of candle i (the current day is never one of them).

## 3. Places in 8 ranges (at the close of candle i)
Place in a range = (close of candle i - low of the range) / (high of the range - low of the range) - 0.5; when the high equals the low the place is 0; then cut to -0.5 .. +0.5.
The 8 ranges:
 1. today so far: highest high / lowest low of the candles of the current trading day up to and including candle i
 2. yesterday: high / low of the last closed day
 3. this week so far: highest high / lowest low of the candles of the current trading week up to and including candle i
 4. - 8. the last 10, 20, 50, 100, 200 closed days: highest day high / lowest day low
SCORE(i) = average of the 8 places (between -0.5 and +0.5).

## 4. Calm
Range of a day in percent = 100 * TR / close of the day, TR = max(high, close of the day before) - min(low, close of the day before) (first day of the file: high - low).
A14 = average of it over the last 14 closed days, A250 = over the last 250 closed days. CALM(i) is true when A14 / A250 < 1.

## 5. Conditions
At least 250 closed days must exist before the day of candle i. BUY(i): SCORE(i) >= T and CALM(i). SELL(i): SCORE(i) <= -T and CALM(i).
Two levels, each calculated on its own: T = 0.37 and T = 0.42.

## 6. Signal
A buy signal at candle i when BUY(i) is true, BUY(i-1) was false, and i minus the candle number of the last buy signal is at least 16 (no last one: fine).
The same for sells (own counter). (BUY and SELL can never be true together.)

## 7. Trade
Entry = open of the first row in the file after the last row of the signal candle (no such row: no trade).
Stop = lowest low of the last 100 candles, signal candle included (buy) / highest high (sell). Risk = distance entry - stop; not above 0 = no trade.
Then go through the rows, the entry row first: when the row touches the stop (low <= stop for a buy, high >= stop for a sell) the trade is lost = -1 R;
otherwise when it reaches the target entry + k x risk (buy: high >= target; sell mirrored) it is won = +k R. Stop first when both happen in the same row.
Targets k = 1, 2, 3, every target on its own. A trade that has neither after 57,600 rows (minute file) or 3,840 rows (15-minute file), the entry row included, or at the end of the
file, is "open" and left out of the statistics of that target.
Cost in R = (spread of the entry row + 0.07) / risk. Net result = result - cost.
