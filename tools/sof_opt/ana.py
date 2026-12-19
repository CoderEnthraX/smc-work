import numpy as np, fast as F, replay as RP, outcome as OC
RS = [0.5, 1, 1.5, 2, 3, 4]
def st(tr, R, mask=None):
    if tr is None: return dict(n=0)
    g = OC.result_R(tr, R)
    if mask is not None: g = g[mask]; y = tr['year'][mask]
    else: y = tr['year']
    if len(g) == 0: return dict(n=0)
    A = g[y <= 2023]; B = g[y >= 2024]
    return dict(n=len(g), win=float((g > 0).mean()), avg=float(g.mean()), A=float(A.mean()) if len(A) else np.nan, nA=len(A),
                B=float(B.mean()) if len(B) else np.nan, nB=len(B), yr={int(k): round(float(g[y == k].mean()), 3) for k in np.unique(y)},
                se=float(g.std() / np.sqrt(len(g))))
def line(s, R):
    if s['n'] == 0: return 'n=0'
    return 'R%-4s n=%5d win %4.1f%% avg %+.3f (A %+.3f n%d | B %+.3f n%d) yrs %s' % (R, s['n'], 100*s['win'], s['avg'], s['A'], s['nA'], s['B'], s['nB'], s['yr'])
