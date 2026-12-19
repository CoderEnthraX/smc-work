import numpy as np, pickle, sys
from sklearn.linear_model import Ridge
import lightgbm as lgb
cs = int(sys.argv[1]); name = sys.argv[2]; bf = float(sys.argv[3]); Rt = float(sys.argv[4])
X = pickle.load(open('pool_%d_%s.pkl' % (cs, name), 'rb'))
o = X['out'][bf]
y = np.where(o['mfe'] >= Rt, Rt, np.where(o['st'] > 0, -1.0, o['mtm'])) - o['costR']
def feats(full):
    cols = [X['of'][:, j] for j in range(15) if j != 10] + [X[p] for p in ('cOB', 'cFVG', 'hZone', 'swSweep', 'dwmSweep', 'eqSweep', 'dp', 'ag', 'sg')]
    cols += [X['ty'] == t for t in range(3)] + [X['k'] == t for t in range(3)] + [X['d'] == 1]
    h = X['nyMin'] // 60
    cols += [h == t for t in range(24)]
    if full:
        cols += [np.log(o['rk']), X['dow'], X['nyMin'], X['year'] * 0]
    return np.column_stack(cols).astype(np.float32)
A = X['year'] <= 2023; B = ~A
days = {}
for nm, full in (('linear (settings only)', False), ('LightGBM (everything)', True)):
    F = feats(full)
    if full:
        m = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.03, num_leaves=31, min_child_samples=500, subsample=0.8, subsample_freq=1, verbose=-1)
    else:
        m = Ridge(alpha=10.0)
    m.fit(F[A], y[A]); pa = m.predict(F[A]); pb = m.predict(F[B])
    print('== %s  %d %.1f  bf %.1f  %sR   all A %+.3f  B %+.3f' % (nm, cs, 0, bf, Rt, y[A].mean(), y[B].mean()))
    for q in (0.5, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995):
        th = np.quantile(pa, q)
        sa = pa >= th; sb = pb >= th
        print('  top %4.1f%% (by 2021-23 cut)  A %+.3f n%7d   B %+.3f n%7d' % (100 * (1 - q), y[A][sa].mean(), sa.sum(), y[B][sb].mean() if sb.sum() else np.nan, sb.sum()))
    if not full:
        names = ['of%d' % j for j in range(15) if j != 10] + ['cOB', 'cFVG', 'hZone', 'swSweep', 'dwmSweep', 'eqSweep', 'deep', 'htfAgree', 'strong', 'CONT', 'PB', 'HTFPB', 'M', 'I', 'N', 'buy'] + ['h%02d' % t for t in range(24)]
        co = m.coef_
        print('  coefs:', ', '.join('%s %+.3f' % (n, c) for n, c in sorted(zip(names, co), key=lambda x: -abs(x[1]))[:25]))
