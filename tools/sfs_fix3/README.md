# Speed fix 3 of SMC Fractal Strategy v2.4 (24 Dec 2026)

The user (TradingView **Basic**: 20 seconds, about 5,000 chart candles, 100,000 smaller candles) got 'Script takes too long to calculate' on
every timeframe with v2.4, fix 1 and fix 2. Fix 3 = the calculation rebuilt; the trading rules are the same.

## What was wrong
- Too much work per candle for 20 seconds (15m chart: about 6,000 Pine lines per chart candle in v2.4, 2,800 in fix 2, 635 now).
- Fix 1 and 2 put `request.security_lower_tf` inside `if` = TradingView's dynamic request mode (our own mistake). Now ONE static request at global
  scope (`calc_bars_count = nReq`) and `dynamic_requests = false`. `csec / kC / kG / kB / nL / tfL / nReq` must stay simple values: never `var`.
- My line counts are not TradingView's time. It cannot be measured here.

## How it works now
1. Swing trackers (3-candle pullback) work only when a side has no level (`sync` / `setSw`); not with the trailing stop.
2. A group of smaller candles that reaches no level is done at once (highest high / lowest low): `f_low`.
3. Zones below the leg timeframe are found from the candles only when a 2nd CHOCH asks (`f_zHit`); entries C / F keep the lists (`zAll`).
4. `f_obT` (order block touched) looks at the leg timeframe's candles only when asked.
5. Higher timeframe candles are folded from the finished lower ones (`f_fold` / `f_agEnd`), not from every chart candle.
6. The legs, reactions and orders start at the first chart candle with smaller candles (`full`); before that only structure and zones.
7. The clock: `timenow` moves about once a second while the history runs. When the whole chart would need more than 1.4 x iSec, old candles are skipped
   (`goB`), the newest part is worked out from there.

## Files
| File | What it is |
|---|---|
| `build3.py` + `p/` | builds the delivered file from fix 2 (`new2.txt` in the archive) |
| `test_tools.tar.gz` | test programs and reference files, to unpack in a new scratchpad (paths in the scripts point to the old one: replace them) |

`oldU.txt` = the reference: v2.4 as first delivered, only the zones below the leg take no number unless entry C / F is on. All comparisons need
iLtN = iCbN = iSec = 0 (the tools set that).

| Test | What it does |
|---|---|
| `ref3.py make w m` / `run w m file` | 108 suite runs: calls, fills, drawings, table, trades, state every 7th candle against saved results |
| `trim3.py`, `live3.py`, `zh.py` | small candle memory, every candle drawn live, `f_zHit` against the zone lists |
| `win4.py`, `clk3.py` | late start (iLtN), time limit with a pretend slow computer |
| `pl3.py`, `pl3z.py`, `ref3.py run w m file stop` | planted mistakes |
| `lines3.py`, `mainl.sh` | Pine lines run per chart candle, whole script / main block |
