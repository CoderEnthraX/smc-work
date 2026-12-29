"""
Look-ahead test for RULE3: keep only the first N raw rows, run program A3 again and compare everything up to the cut with the full run.
usage: lookahead3.py <file> <part 0..3>      each part = 11 cuts; results are appended to lookahead3_<file>.jsonl
kinds of cuts: random row (inside a day, usually inside a candle), 1 row after a new trading day began (right after 17:00 New York),
one full candle after it, the last row of a trading day, right after a signal candle.
"""
import json, pickle, sys, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np
import rule_a as A, rule3_a as A3
NY = ZoneInfo('America/New_York')
name, part = sys.argv[1], int(sys.argv[2])
F = pickle.load(open('a3_%s.pkl' % name, 'rb')); C, days = F['C'], F['days']; raw = A.load(name)
rng = np.random.default_rng(300 + part)
first_ready = int(np.nonzero(~np.isnan(F['pos']))[0][0]); k0 = int(F['day_no'][first_ready]) + 1
D = lambda: days[int(rng.integers(k0, len(days)))]
cuts = [('random row', int(rng.integers(C['last_row'][first_ready], len(raw['t']) - 1)) + 1) for _ in range(4)]
cuts += [('1 row into a new trading day', int(C['first_row'][D()['first']]) + 1) for _ in range(2)]
cuts += [('1 candle into a new trading day', int(C['last_row'][D()['first']]) + 1) for _ in range(1)]
cuts += [('last row of a trading day', int(C['last_row'][D()['last']]) + 1) for _ in range(1)]
star = [A3.star(F, i, s) for i, s in F['signals3']]
cuts += [('right after a signal candle', int(C['last_row'][F['signals3'][int(rng.integers(len(F['signals3'])))][0]]) + 1) for _ in range(2)]
cuts += [('right after a STAR signal candle', int(C['last_row'][F['signals3'][int(rng.choice(np.nonzero(star)[0]))][0]]) + 1)]
full_trade = {(x['i'], x['side']): x for x in F['trades_signals3']}
out = open('lookahead3_%s.jsonl' % name, 'a')
for kind, n in cuts:
    rows = {k: v[:n].copy() for k, v in raw.items()}
    R = A3.calculate3(rows)
    m = len(R['C']['t'])
    whole = n == len(raw['t']) or raw['t'][n] // 900 != raw['t'][n - 1] // 900         # is the last candle of the cut data finished?
    e = m if whole else m - 1                                                          # compare finished candles only
    same = lambda a, b: bool(np.array_equal(a[:e], b[:e], equal_nan=True))
    r = dict(file=name, kind=kind, rows=n, last_row_ny=dt.datetime.fromtimestamp(int(raw['t'][n - 1]), NY).strftime('%a %Y-%m-%d %H:%M'), finished=bool(whole), candles=e)
    r['moves'], r['pos'], r['score'], r['calm'] = same(R['moves'], F['moves']), same(R['pos'], F['pos']), same(R['score'], F['score']), same(R['calm_value'], F['calm_value'])
    a = [(int(i), int(s), A3.star(R, i, s), float(A.stop_at(R['C'], i, s))) for i, s in R['signals3'] if i < e]
    b = [(int(i), int(s), A3.star(F, i, s), float(A.stop_at(C, i, s))) for i, s in F['signals3'] if i < e]
    r['signals'] = a == b; r['n_signals'] = len(a); r['last_candle_is_signal'] = bool(a and a[-1][0] == e - 1); r['last_is_star'] = bool(a and a[-1][0] == e - 1 and a[-1][2])
    # trades of the last 30 signals: a result decided before the cut must be the same, everything else must be open / without a row
    ticks = {k: A.in_ticks(rows[k]) for k in 'ohl'}; bad = 0; checked = 0
    for i, s, _, _ in a[-30:]:
        x, y = A.trade(rows, ticks, R['C'], i, s, A.FILES[name]), full_trade[(i, s)]
        for k in (1, 2, 3):
            want = y['r'][k] if y['r'][k] is not None and y['end_row'][k] < n else None
            bad += x['r'][k] != want; checked += 1
    r['trade_results_checked'], r['trades_different'] = checked, bad
    out.write(json.dumps(r) + '\n'); out.flush()
    print('%-34s cut after %s NY, candle %s, %6d candles, %4d signals: moves %s pos %s score %s calm %s signals+stars+stops %s | trade results %d, different %d' % (
        kind, r['last_row_ny'], 'finished  ' if whole else 'unfinished', e, len(a), *['same' if r[q] else 'DIFFERENT' for q in ('moves', 'pos', 'score', 'calm', 'signals')], checked, bad), flush=True)
