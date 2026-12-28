# Final exam of the new signals - plan, written BEFORE the hidden years are opened (29 Dec 2026)

**Rule** = `RULE.md` (15m gold candles; trend vote of 6 look-backs, quiet time REST, last 500-candle extreme, outer quarter of the
50-candle range, stop = other side of the 100-candle range, entry = next open, all signals counted, costs in). Nothing is changed after opening.

**Hidden data (never used in any search):**
| part | years | source | prices inside the candle |
|---|---|---|---|
| E1 | Jan 2015 - Jun 2018 | Dukascopy ticks | minutes |
| E2 | Jul 2018 - Dec 2020 | ejtraderLabs 15m candles (99% the same signals as FxPro in 2021) | 15m candles, stop first |
| E3 | 2 Oct - 22 Dec 2026 | the user's own OANDA chart file | 15m candles, stop first |

**Search result (May 2011 - Dec 2014, Jan 2021 - Oct 2026):** strong signals (REST >= 1) 500: 67.0 / 46.0 / 35.0% at 1R / 2R / 3R, +0.31 / +0.35 / +0.37R;
normal signals (REST >= 0.6) 1,164: 60.1 / 41.0 / 32.3%, +0.18 / +0.21 / +0.27R; trend without quiet time (REST < 0.6) about 54% / +0.07R; against the trend loses.
Outside markets: silver 2011-14 trend yes, quiet time no; EURUSD + 11 currency pairs nothing. So the exam decides if the gold effect is real.

**Questions, fixed now:**
1. MAIN: strong signals, 1R: mean net result above 0 with a weekly t of at least 1.65 (E1 + E2 + E3 together).
2. Normal signals, 1R: the same test.
3. Quiet time: do signals with REST >= 1 win more often at 1R than trend signals with REST < 0.6 (one-sided p < 5%, shuffled inside every year)?
4. Trend: do trend signals beat the mirrored signals against the trend (net R at 1R)?
5. For the report only: 2R, 3R, "half at 1R, stop to entry, rest 3R", buys / sells, every year, 1h and 4h candles, the old v1.0 arrows on the same years,
   silver 2015-18, and three more facts that looked good or doubtful in the search: 250-day side agrees, calm market (range 14d / 60d < 0.9), all six look-backs agree.

**What happens after it:**
- 1 passes: the new version gets two levels: star = REST >= 1, dot = REST >= 0.6.
- 1 fails, 2 or 4 passes: quiet time is dropped or only the trend part is used.
- all fail: I tell the user that no reliable improvement was found and propose only the honest changes (no deleted arrows, real win rate in the table).
- Expected honest size: about half of the search result. Numbers from the exam are the ones to tell the user, not the search numbers.
