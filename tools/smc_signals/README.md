# SMC structure indicator v2.1 = v2.0 + SIGNALS (pullback with the trend)
- build21.py: makes the file from v2.0 (the structure engine is not touched).
- study/: steng.py (separate structure engine + signal rule), chkst.py (engine = the indicator's own Pine), study.py / st2.py / fx.py (confirmations, stops, currency pairs), fin.py + r*.txt (final rule).
- bench/ + bx.py: runs the file's own Pine on gold candles. sep21.py: signals, grades, prices, table, lines, alerts = separate rules.
  off.py: signals OFF = v2.0, signals ON = everything of v2.0 unchanged. plant.py: 16 planted mistakes. (Paths point to the old scratchpad.)
- 3 checks: chart structure, higher timeframe structure (last closed candle: 1m-15m 5m-1h 15m-4h 1h-1D 4h-1W 1D-1M), price against the closes of 60 / 120 / 250 days ago.
