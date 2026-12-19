# mkcombo.py - put the chosen settings of several charts together (each trade 1R risk), by entry time
import pickle, numpy as np, datetime, sys
NAME = {60: '1m', 300: '5m', 900: '15m', 3600: '1h', 14400: '4h', 86400: '1D'}
C = {cs: pickle.load(open('combo_%d.pkl' % cs, 'rb')) for cs in NAME if __import__('os').path.exists('combo_%d.pkl' % cs)}
PORTS = {'1h + 4h + 1D (simple 2R)': [(3600, 'simple 2.0R'), (14400, 'simple 2.0R'), (86400, 'simple 2.0R')],
         '1h + 4h (simple 2R)': [(3600, 'simple 2.0R'), (14400, 'simple 2.0R')],
         'all charts (simple 2R)': [(c, 'simple 2.0R') for c in (60, 300, 900, 3600, 14400, 86400)],
         '1h + 4h + 1D (tuned 2R buffer 3)': [(3600, 'tuned 2.0R bf3.0'), (14400, 'tuned 2.0R bf3.0'), (86400, 'tuned 2.0R bf3.0')],
         'every chart alone (simple 2R)': None}
rows = []; L = []
def yr(t): return np.array([datetime.datetime.utcfromtimestamp(int(x)).year for x in t])
def summ(name, parts):
    t = np.concatenate([C[c][k]['t'] for c, k in parts if c in C and k in C[c]]); g = np.concatenate([C[c][k]['g'] for c, k in parts if c in C and k in C[c]])
    lab = np.concatenate([[NAME[c]] * len(C[c][k]['g']) for c, k in parts if c in C and k in C[c]])
    o = np.argsort(t); t, g, lab = t[o], g[o], lab[o]; y = yr(t); A = y <= 2023
    eq = np.cumsum(g); dd = float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max())
    ys = {int(k): (int((y == k).sum()), float(g[y == k].sum())) for k in np.unique(y)}
    r = dict(name=name, n=len(g), a=float(g[A].mean()), b=float(g[~A].mean()), sumR=float(g.sum()), dd=dd, years=ys,
             parts={NAME[c]: int((lab == NAME[c]).sum()) for c, _ in parts if c in C})
    L.append('%-36s %5d trades | avg 21-23 %+.3f  24-26 %+.3f | total %+.1fR | worst drop %.1fR | per year %s | %s' % (
        name, r['n'], r['a'], r['b'], r['sumR'], dd, {k: '%d tr %+.1fR' % v for k, v in ys.items()}, r['parts']))
    return r
for nm, parts in PORTS.items():
    if parts is None:
        for c in C: rows.append(summ('%s alone (simple 2R)' % NAME[c], [(c, 'simple 2.0R')]))
    else: rows.append(summ(nm, parts))
txt = '\n'.join(L); print(txt); open('combo.txt', 'w').write(txt); pickle.dump(rows, open('combo_rows.pkl', 'wb'))
