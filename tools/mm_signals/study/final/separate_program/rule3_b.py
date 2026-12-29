"""
Program B3 = RULE3.md a second time in another way (pandas rolling / shift on a day table, vectorised), only to find slips in A3.
Uses my own program B for candles, days, score and calm value.
"""
import csv, pickle, sys
import numpy as np, pandas as pd
import rule_b as B


def table3(rows):
    c, d = B.table(rows)
    lc = np.log(d['close'])
    chg = lc.diff().abs()                                       # |change| of day j against the day before
    d3 = pd.DataFrame(index=d.index)
    d3['s'] = 1.2533 * chg.rolling(60).mean().shift(1)          # the last 60 changes between closed days
    for n in (60, 120, 250):
        d3['L%d' % n] = lc.shift(n)                             # n-th last closed day before this day
    c = c.merge(d3, left_on='day', right_index=True, how='left')
    x = np.log(c['c'])
    ok = c['closed'] >= 250
    for n in (60, 120, 250):
        c['m%d' % n] = ((x - c['L%d' % n]) / (c['s'] * n ** 0.5)).where(ok)
    H = np.rint(c['h'].rolling(50, min_periods=1).max() * 200); Lo = np.rint(c['l'].rolling(50, min_periods=1).min() * 200); K = np.rint(c['c'] * 200)
    w = H - Lo; p = K - Lo
    c['pos'] = np.where(w > 0, p / w.where(w > 0) - 0.5, 0.0)
    M = c[['m60', 'm120', 'm250']]
    c['up'], c['down'] = M.gt(0).all(axis=1), M.lt(0).all(axis=1)
    c['buy'] = c['up'] & (w > 0) & (p * 10 >= w * 9)
    c['sell'] = c['down'] & (w > 0) & (p * 10 <= w)
    c['star_buy'] = (c['m250'].abs() >= 0.8) & (c['calm'] < 1) & (c['score'] >= 0.37)
    c['star_sell'] = (c['m250'].abs() >= 0.8) & (c['calm'] < 1) & (c['score'] <= -0.37)
    return c, d


def signals3(c):
    out = []
    for side, col in ((1, 'buy'), (-1, 'sell')):
        on = c[col].to_numpy(); last = -10 ** 9
        for i in np.nonzero(on & ~np.r_[False, on[:-1]])[0]:
            if i - last >= 16:
                out.append((int(i), side)); last = i
    return sorted(out)


if __name__ == '__main__':
    for name in (sys.argv[1:] or B.MOST):
        z = np.load(B.FOLDER + name + '.npz'); rows = {k: z[k] for k in ('t', 'o', 'h', 'l', 'c', 'sp')}
        c, d = table3(rows)
        R = pickle.load(open(B.FOLDER + 'work/a3_%s.pkl' % name, 'rb'))
        print('=====', name)
        for j, n in enumerate((60, 120, 250)):
            a, b = R['moves'][:, j], c['m%d' % n].to_numpy()
            print(' MOVE(%d): same candles %s, largest difference %.1e, smallest |MOVE| %.1e, exactly 0: %d' % (n, np.array_equal(np.isnan(a), np.isnan(b)), np.nanmax(np.abs(a - b)), np.nanmin(np.abs(a)), int((a == 0).sum())))
        ok = ~np.isnan(R['pos'])
        print(' POS largest difference %.1e' % np.max(np.abs(R['pos'][ok] - c['pos'].to_numpy()[ok])), ' UP / DOWN equal:', np.array_equal(R['up'], c['up']), np.array_equal(R['down'], c['down']),
              ' BUY / SELL equal:', np.array_equal(R['conditions']['buy'], c['buy']), np.array_equal(R['conditions']['sell'], c['sell']))
        print(' smallest distance of |MOVE(250)| to 0.8: %.1e,  of SCORE to +-0.37: %.1e' % (np.nanmin(np.abs(np.abs(R['moves'][:, 2]) - 0.8)), np.nanmin(np.abs(np.abs(R['score']) - 0.37))))
        sg = signals3(c)
        print(' signals A3 / B3', len(R['signals3']), len(sg), 'equal:', [(int(i), int(s)) for i, s in R['signals3']] == sg)
        tb = B.trades(rows, c, sg, B.MOST[name])
        lines = list(csv.DictReader(open(B.FOLDER + 'out3_%s.csv' % name))); bad = none = 0
        for r, y in zip(lines, tb):
            i, side, e, risk, res, cost = y; q = c.iloc[i]
            good = int(r['t_signal']) == q['t'] and int(r['side']) == side and int(r['star']) == int(q['star_buy'] if side == 1 else q['star_sell'])
            for col, v in (('move60', q['m60']), ('move120', q['m120']), ('move250', q['m250']), ('pos50', q['pos']), ('score', q['score']), ('a14_over_a250', q['calm']), ('cost_r', cost)):
                good &= (r[col] == '') if v is None else (r[col] != '' and abs(float(r[col]) - v) < 5.1e-7)
            good &= int(r['t_entry']) == rows['t'][e] and float(r['entry']) == rows['o'][e] and float(r['stop']) == (q['stop_buy'] if side == 1 else q['stop_sell'])
            good &= tuple(None if r['r%d' % k] == '' else int(r['r%d' % k]) for k in (1, 2, 3)) == (res or (None, None, None))
            none += res is None
            bad += not good
            if not good and bad < 4: print('   DIFF', r, y)
        print(' lines of out3 csv compared with program B3:', len(lines), len(tb), ' different:', bad, ' signals without a trade:', none)
        c.to_pickle(B.FOLDER + 'work/b3_%s.pkl' % name)
