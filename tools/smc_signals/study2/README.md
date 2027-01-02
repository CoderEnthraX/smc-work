# Better signals? (2 Jan 2027, test only, nothing built)
Gold 5m / 15m / 30m / 1h (5m: 2011-18 + 2021-26; others 2004 - Oct 2026). Needs the scratchpad helpers (steng / study / eng / lib).
- ev.py: signal tables (pullback signal, Minor arrow with BO 0..3, with / without the average, 13 other triggers, random candles) with ~60 readings.
- one.py: each reading alone. trig.py: average 14 replaced. comb.py: 1-4 conditions chosen on other years + LightGBM. simple.py: hand rules. fxt.py: 11 currency pairs (15m, 1h).
- Volume surge = average volume of the last 5 candles > 1.3 x the 50 candles before them.
