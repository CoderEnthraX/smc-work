import pickle, datetime as dt, numpy as np
import rule_a as A, rule3_a as A3
UTC = dt.timezone.utc; f = lambda s: dt.datetime.fromtimestamp(int(s), UTC).strftime('%Y-%m-%d %H:%M')
for n in A.FILES:
    R = pickle.load(open('a3_%s.pkl' % n, 'rb')); C = R['C']; T = {q: A.in_ticks(C[q]) for q in 'hlc'}
    ready = np.nonzero(~np.isnan(R['pos']))[0]
    N = len(ready); tie_b = tie_s = miss_b = miss_s = 0; ex = []
    q = R['conditions']
    parts = np.array([A3.trigger_parts(T, i) for i in ready])
    p, w = parts[:, 0], parts[:, 1]
    tb = (10 * p == 9 * w) & (w > 0); ts = (10 * p == w) & (w > 0)
    # what plain float arithmetic says on those tie candles
    hi = np.array([C['h'][i - 49:i + 1].max() for i in ready]); lo = np.array([C['l'][i - 49:i + 1].min() for i in ready]); c = C['c'][ready]
    wd = np.where(hi > lo, hi - lo, 1); pf = np.where(hi > lo, (c - lo) / wd - 0.5, 0)
    print('=====', n, 'candles', N, '| ties POS = +0.4:', tb.sum(), 'float says no on', (tb & ~(pf >= 0.4)).sum(), '| ties POS = -0.4:', ts.sum(), 'float says no on', (ts & ~(pf <= -0.4)).sum(),
          '| float says yes although below the limit:', (~tb & (pf >= 0.4) & (10 * p < 9 * w)).sum() + (~ts & (pf <= -0.4) & (10 * p > w)).sum())
    print('   on tie candles the plain float value of POS:', sorted(set(repr(float(x)) for x in pf[tb]))[:8], sorted(set(repr(float(x)) for x in pf[ts]))[:8])
    # other ways to write the same comparison with floats
    v2 = (c - lo) >= 0.9 * (hi - lo); v3 = np.where(hi > lo, (c - lo) / wd, 0.5) >= 0.9; v4 = np.where(hi > lo, 100 * (c - lo) / wd, 50) >= 90
    for t, v in (('(c-L) >= 0.9*(H-L)', v2), ('(c-L)/(H-L) >= 0.9', v3), ('100*(c-L)/(H-L) >= 90', v4)): print('   other float formula', t, ': no on', (tb & ~v).sum(), 'of the ties')
    e, g = [(int(i), int(s)) for i, s in R['signals3']], [(int(i), int(s)) for i, s in R['signals3_float']]
    print('   signals exact', len(e), 'plain float', len(g), ' only exact', len(set(e) - set(g)), ' only float', len(set(g) - set(e)))
    for i, s in sorted(set(e) ^ set(g)): 
        a, b = A3.trigger_parts(T, i)
        print('     ', 'exact only' if (i, s) in set(e) else 'float only', f(C['t'][i]), 'side', s, 'star', A3.star(R, i, s), 'close - L50 = %.3f, H50 - L50 = %.3f, POS exact %.6f' % (a / 200, b / 200, a / b - 0.5))
    # effect on the averages
    for key in ('trades_signals3', 'trades_signals3_float'):
        tr = R[key]; print('   ', key, [('k%d' % k, len([1 for x in tr if x['r'][k] is not None]), '%.4f' % np.mean([x['r'][k] - x['cost_r'] for x in tr if x['r'][k] is not None])) for k in (1, 2, 3)])
