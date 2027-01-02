# Volume surge test (2 Jan 2027)
Rule: average volume of the last n candles / average of the m candles before them >= limit. n 1-50, m 20-150, limit 1.2-5.0 (255,450 settings) x up to 30 signal types x 9 charts (1m .. 4h).
Result file: `Volume_Surge_Test_Gold_All_Timeframes.xlsx` (repo root).
Order: sig.py sec [PAIR] -> grid.py sec -> final.py sec (neighbour-averaged choice, hidden blocks, hour control, 11 pairs) -> check.py (recount, feeds, one setting) -> verdict.py -> wb.py.
Needs the scratchpad helpers of ../README.md; grids (gr*.pk, ~1 GB each) stay in the scratchpad, never commit them.
Checks: recount from raw candles with pandas 3 charts x all signal types x 4 settings = 0 wrong; two feeds mark the same candles 73-87% (15m, 1h), 66-72% (4h).
Four targets + one setting for all charts (2 Jan 2027, later): sig4.py (reached 0.5 / 1 / 1.5 / 2R) -> comb9.py 0..5 (one surge setting for all 9 charts, equal weight, 6 hidden parts) -> rep.py (tables).
