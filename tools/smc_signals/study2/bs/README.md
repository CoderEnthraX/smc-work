# Buy / sell volume at the Minor arrows (2 Jan 2027, test only, nothing built)
Result: `Buy_Sell_Volume_Test_Minor_Arrows.xlsx` (repo root). 19 ways (list M in feat.py), 3.7 million settings on 1m .. 4h.
Order: bsig.py sec [XK | pair] -> scan.py sec (every chart) -> pool.py 0..3 (one setting for all charts) -> exam.py 0123 (other gold years + 11 pairs) -> comb.py 0..3 -> fin.py, lead.py, wb.py. look.py = checks (16,800 values written again 0 wrong, 0 use later candles).
Working data stays in the scratchpad st31/bs (never commit).
