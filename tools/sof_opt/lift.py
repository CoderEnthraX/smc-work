import numpy as np, pickle, sys, outcome as OC, pool as PL
cs = int(sys.argv[1]); name = sys.argv[2] if len(sys.argv) > 2 else 'base'; bf = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
X = pickle.load(open('pool_%d_%s.pkl' % (cs, name), 'rb'))
o = X['out'][bf]
def R(Rt):
    win = o['mfe'] >= Rt
    return np.where(win, Rt, np.where(o['st'] > 0, -1.0, o['mtm'])) - o['costR']
A = X['year'] <= 2023; Bm = ~A
print('records', len(A), 'avg cost R %.3f  median risk %.2f' % (np.mean(o['costR']), np.median(o['rk'])))
for Rt in (1, 2, 3):
    g = R(Rt)
    print('\n== target %sR: all %+.3f (A %+.3f B %+.3f)' % (Rt, g.mean(), g[A].mean(), g[Bm].mean()))
    rows = []
    feats = [(PL.FN[j], X['of'][:, j]) for j in range(15)] + [(p, X[p].astype(bool)) for p in PL.PN] + \
            [('deep', X['dp'].astype(bool)), ('htfAgree', X['ag'].astype(bool)), ('strong', X['sg'].astype(bool)),
             ('CONT', X['ty'] == 0), ('PB', X['ty'] == 1), ('HTFPB', X['ty'] == 2), ('tierM', X['k'] == 0), ('tierI', X['k'] == 1), ('tierN', X['k'] == 2),
             ('buy', X['d'] == 1)]
    for nm, f in feats:
        if f.sum() < 30: rows.append('%-10s n=%d' % (nm, f.sum())); continue
        rows.append('%-10s n=%7d share %4.1f%%  with %+.3f (A %+.3f B %+.3f)  without %+.3f  lift A %+.3f B %+.3f' % (
            nm, f.sum(), 100 * f.mean(), g[f].mean(), g[f & A].mean(), g[f & Bm].mean(), g[~f].mean(),
            g[f & A].mean() - g[~f & A].mean(), g[f & Bm].mean() - g[~f & Bm].mean()))
    print('\n'.join(rows))
