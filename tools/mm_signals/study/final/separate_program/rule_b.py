"""
Program B = the same rule written a second time in another way (pandas group / rolling functions, vectorised), only to find
slips in program A. Does not import program A for the calculation; compares with A's saved results at the end.
"""
import pickle, sys
import numpy as np, pandas as pd
FOLDER = '/tmp/claude-0/s/626716654269/scratchpad/indep2/'
MOST = {'gold_2021_2026': 57600, 'gold_2004_2011': 3840}


def table(rows):
    df = pd.DataFrame(rows)
    df['q'] = df['t'] // 900
    df['row'] = np.arange(len(df))
    c = df.groupby('q').agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), last_row=('row', 'max')).reset_index()
    c['t'] = c['q'] * 900
    ny = pd.to_datetime(c['t'], unit='s', utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)   # New York wall clock
    # hours since a Sunday 17:00 New York (4 Jan 1970 was a Sunday)
    since = ny - pd.Timestamp('1970-01-04 17:00')
    c['day'] = since // pd.Timedelta(days=1)
    c['week'] = since // pd.Timedelta(days=7)
    g = c.groupby('day')
    c['h_today'], c['l_today'] = g['h'].cummax(), g['l'].cummin()
    w = c.groupby('week')
    c['h_week'], c['l_week'] = w['h'].cummax(), w['l'].cummin()
    d = g.agg(high=('h', 'max'), low=('l', 'min'), close=('c', 'last'))
    pc = d['close'].shift(1)
    up = np.fmax(d['high'], pc)                                 # fmax ignores the missing 'day before' of day 1
    dn = np.fmin(d['low'], pc)
    d['pct'] = 100 * (up - dn) / d['close']
    d['closed'] = np.arange(len(d))                             # number of days before this one
    for n in (1, 10, 20, 50, 100, 200):
        d['hh%d' % n] = d['high'].rolling(n).max().shift(1)
        d['ll%d' % n] = d['low'].rolling(n).min().shift(1)
    d['a14'] = d['pct'].rolling(14).mean().shift(1)
    d['a250'] = d['pct'].rolling(250).mean().shift(1)
    c = c.merge(d.drop(columns=['high', 'low', 'close', 'pct']), left_on='day', right_index=True, how='left')
    total = 0.0
    for hi, lo in [('h_today', 'l_today'), ('hh1', 'll1'), ('h_week', 'l_week')] + [('hh%d' % n, 'll%d' % n) for n in (10, 20, 50, 100, 200)]:
        width = c[hi] - c[lo]
        p = ((c['c'] - c[lo]) / width.where(width != 0) - 0.5)
        p = p.where(width != 0, 0.0).clip(-0.5, 0.5)
        total = total + p
    c['score'] = (total / 8).where(c['closed'] >= 250)
    c['calm'] = (c['a14'] / c['a250']).where(c['closed'] >= 250)
    c['stop_buy'] = c['l'].rolling(100, min_periods=1).min()
    c['stop_sell'] = c['h'].rolling(100, min_periods=1).max()
    return c, d


def signals(c, T):
    out = []
    for side in (1, -1):
        on = ((c['score'] * side >= T) & (c['calm'] < 1)).to_numpy()
        starts = np.nonzero(on & ~np.r_[False, on[:-1]])[0]
        last = -10 ** 9
        for i in starts:
            if i - last >= 16:
                out.append((int(i), side)); last = i
    return sorted(out)


def trades(rows, c, sig, most):
    tick = {k: np.rint(rows[k] * 200).astype(np.int64) for k in 'ohl'}
    lr = c['last_row'].to_numpy(); sb, ss = c['stop_buy'].to_numpy(), c['stop_sell'].to_numpy()
    out = []
    for i, side in sig:
        e = lr[i] + 1
        if e == len(rows['t']):
            out.append((i, side, None, None, None, None)); continue
        # everything seen from the side of the trade: up = good
        entry = side * tick['o'][e]
        stop = side * int(np.rint((sb if side == 1 else ss)[i] * 200))
        risk = entry - stop
        if risk <= 0:
            out.append((i, side, int(e), None, None, None)); continue
        good = side * tick['h' if side == 1 else 'l'][e:e + most]
        bad = side * tick['l' if side == 1 else 'h'][e:e + most]
        far = 10 ** 9
        first = lambda m: int(np.argmax(m)) if m.any() else far
        s = first(bad <= stop)
        res = []
        for k in (1, 2, 3):
            w = first(good >= entry + k * risk)
            res.append(None if s == far and w == far else (-1 if s <= w else k))
        out.append((i, side, int(e), risk / 200, tuple(res), (rows['sp'][e] + 0.07) / (risk / 200)))
    return out


if __name__ == '__main__':
    for name in MOST:
        z = np.load(FOLDER + name + '.npz')
        rows = {k: z[k] for k in ('t', 'o', 'h', 'l', 'c', 'sp')}
        c, d = table(rows)
        A = pickle.load(open(FOLDER + 'work/a_%s.pkl' % name, 'rb'))
        print('=====', name, 'candles', len(c), 'days', len(d), 'weeks', c['week'].nunique())
        print(' candles equal:', all(np.array_equal(c[k].to_numpy(), A['C'][k]) for k in ('t', 'o', 'h', 'l', 'c')),
              ' last rows equal:', np.array_equal(c['last_row'], A['C']['last_row']))
        print(' day numbers equal:', np.array_equal(c['closed'], A['day_no']), ' weeks: same borders:',
              np.array_equal(np.r_[True, np.diff(c['week']) != 0], np.r_[True, np.array([A['days'][k]['week_first'] for k in A['day_no']])[1:] == np.arange(1, len(c))]))
        sA, sB = A['score'], c['score'].to_numpy(); rA, rB = A['calm_value'], c['calm'].to_numpy()
        print(' candles with a score A / B:', (~np.isnan(sA)).sum(), (~np.isnan(sB)).sum(), ' same places:', np.array_equal(np.isnan(sA), np.isnan(sB)))
        print(' largest difference score %.2e' % np.nanmax(np.abs(sA - sB)), ' calm %.2e' % np.nanmax(np.abs(rA - rB)))
        for T in (0.37, 0.42):
            print('  T', T, ' smallest |score -+ T|: %.2e' % np.nanmin(np.abs(np.abs(sA) - T)), ' smallest |calm - 1|: %.2e' % np.nanmin(np.abs(rA - 1)))
            sB_ = signals(c, T)
            print('  signals A / B', len(A['signals'][T]), len(sB_), 'equal:', [(int(i), s) for i, s in A['signals'][T]] == sB_)
            tb = trades(rows, c, sB_, MOST[name])
            bad = 0
            for x, y in zip(A['trades'][T], tb):
                ya = (x['i'], x['side'], x['entry_row'], x['risk'] if x['why'] == 'trade' else None,
                      tuple(x['r'][k] for k in (1, 2, 3)) if x['why'] == 'trade' else None, x['cost_r'])
                same = ya[:3] == y[:3] and ya[4] == y[4] and (ya[3] == y[3] or abs(ya[3] - y[3]) < 1e-12) and (ya[5] == y[5] or abs(ya[5] - y[5]) < 1e-12)
                bad += not same
                if not same: print('     DIFF', ya, y)
            print('  trades compared', len(tb), 'different', bad)
        c.to_pickle(FOLDER + 'work/b_%s.pkl' % name); d.to_pickle(FOLDER + 'work/bd_%s.pkl' % name)
