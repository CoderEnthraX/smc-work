# Checkpoint 24 Dec 2026: speed fix 3 of SMC Fractal Strategy v2.4 (NOT delivered)

The delivered file `SMC_Fractal_Strategy_by_EnthraX_v2.4.txt` is still fix 2. The user reports 'Script takes too long to
calculate' on EVERY timeframe with it. Their TradingView plan = **Basic**: 20 seconds, about 5,000 chart candles, 100,000 smaller candles.

## Why fix 1 / fix 2 did not help
- Fix 1 and 2 put `request.security_lower_tf` inside `if` = TradingView's dynamic request mode (our own mistake; tell the user).
- Fix 3: one static request at global scope (`calc_bars_count = nReq`), 25,000 smaller candles, a time limit (the script reads `timenow`).
- `csec / kC / kG / kB / nL / tfL / nReq` must stay simple values: never `var`.

## What is here
| File | What it is |
|---|---|
| `round1_tested.txt` | fix 3, round 1 = complete file (short title SMC FS2.4c, 109 inputs) |
| `build_round1.py` + `p_round1/` | builds it from fix 2 (`new2.txt` in the archive) |
| `p_round2/` | round 2, code blocks only: WRITTEN, NEVER BUILT OR RUN |
| `test_tools.tar.gz` | test programs and reference files, to unpack in a new scratchpad (paths in the scripts point to the old one: replace them) |

## Round 1 results (against the original v2.4)
- 108 of 108 suite runs, 5 of 5 trimming runs, 8 of 8 live runs identical (calls, fills, drawings, table, trades, state).
- Pine lines per chart candle, fix 2 -> round 1: 1m 481 -> 274, 5m 1,183 -> 599, 15m 2,881 -> 1,410, 1h 2,582 -> 1,301, 4h 2,981 -> 1,412.
- Parser PARSED OK, declared before use OK, ASCII.
- **Problem: size.** Token estimate middle 88,200, worst 100,809; the limit is 100,256 (fix 2: 85,600 / 97,029, it compiled). So round 1 may or
  may not compile. Cause: 13 more functions, outside values per function 506 -> 803.
- NOT run on it: time limit with a slow clock, late start, iCbN, planted bugs, inline titles, shadowing, CE10235, external elements.

## Round 2 (goal: smaller and about 40% less work again)
1. Swing trackers work only when a side has no level (`sync` / `swp`; not with the trailing stop).
2. A group of smaller candles that reaches no level is done at once (highest high / lowest low).
3. Zones below the leg timeframe are found only when a 2nd CHOCH asks (`f_zHit` in `zhit.pine`); entries C / F keep the lists (`zAll`).
4. `f_obT` looks at the leg timeframe's candles only when asked (`f_zOt`, `mD`, `mS`, `gN`, `gB` are gone).
5. Folded into the main part: f_chart, f_smaller, f_small, f_late, f_upNow, f_new, f_events, f_cand, f_level, f_probe.

## Next steps
1. Adapt the build script: `state.pine` has no `f_eNew` / `f_lgNew` any more; put `zhit.pine` before `f_r2`, and in `f_r2` use
   `if p < kG and not zAll` -> `ok := f_zHit(p, r.d, lo, hi, sp, st)`; default of `iSec` 15 -> 12.
2. Adapt `cmp3.py`: reference `oldU.txt` (zones below the leg take no ids unless C / F); compare swH / swL only with the trailing stop ON and the zone
   lists below the leg only with C / F ON. Adapt `mkT.py` to the new `f_trim`.
3. Check `f_zHit` against the lists at many random moments.
4. Run `all3.py` (108), `trim3.py` (5), `live3.py` (8), `lines3.py`; `size3.sh` must give a worst case of about 97,500 or less.
5. Then the checks that round 1 is missing (list above), and deliver under the same file name.

Shortcut if round 2 gives trouble: round 1 with only the functions f_chart, f_smaller, f_late and f_upNow folded into the main part (size).
