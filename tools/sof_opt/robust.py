# robust.py - per chart: (1) bootstrap 95% range of the research picks, (2) neighbours (+-1 point per item, min score +-1/2),
# (3) a SIMPLE version: indicator default points, only min score / trigger chosen on 2021-23; writes robust_<cs>.pkl / .txt
import sys, json, numpy as np, pickle, search as S, replay as RP, outcome as OC
from research_names import ITEMS, NM, get as getw
cs = int(sys.argv[1]); minA = int(sys.argv[2])
ev = S.Ev(cs, 'base'); rng = np.random.default_rng(1)
def setw(P, it, v):
    t, j = it
    if t == 'of': P[RP.OFP[j]] = v
    elif t == 'P': P['P'][j] = v
    else: P[j] = v
def evalP(P):
    x = ev.run(P)
    if x is None: return None
    tr, g = x; return g, tr['year'] <= 2023, tr
def stats(P):
    x = evalP(P)
    if x is None: return None
    g, A, tr = x; B = ~A
    def ci(v):
        if len(v) < 5: return (np.nan, np.nan)
        bs = rng.choice(v, (2000, len(v))).mean(1); return (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
    return dict(nA=int(A.sum()), nB=int(B.sum()), a=float(g[A].mean()) if A.any() else np.nan, b=float(g[B].mean()) if B.any() else np.nan,
                ciB=ci(g[B]), ciAll=ci(g), all=float(g.mean()), win=float((g > 0).mean()), perday=len(g) / (ev.daysA + ev.daysB),
                years={int(y): float(g[tr['year'] == y].mean()) for y in np.unique(tr['year'])}, t=tr['t'] if 't' in tr else None)
out = {'cs': cs}; L = ['=' * 100, 'CHART %d s robustness' % cs]
res = pickle.load(open('research_%d.pkl' % cs, 'rb'))
for b in res['best']:
    P = b['P']; s0 = stats(P)
    if s0 is None: continue
    L.append('\n## research pick %sR buffer %s: 21-23 %+.3f (%d) | 24-26 %+.3f (%d), 95%% range 24-26 %+.3f..%+.3f, all years %+.3f..%+.3f' % (
        b['R'], b['bf'], s0['a'], s0['nA'], s0['b'], s0['nB'], s0['ciB'][0], s0['ciB'][1], s0['ciAll'][0], s0['ciAll'][1]))
    nb = []
    for it in ITEMS:
        for dv in (-1, 1):
            v = getw(P, it) + dv
            if v < 0 or v > 6: continue
            Q = json.loads(json.dumps(P)); setw(Q, it, v); s = stats(Q)
            if s: nb.append((NM[it] + ' %+d' % dv, s['a'], s['b'], s['nA'] + s['nB']))
    for dv in (-2, -1, 1, 2):
        Q = json.loads(json.dumps(P)); Q['scMin'] = max(1, P['scMin'] + dv); s = stats(Q)
        if s: nb.append(('min score %+d' % dv, s['a'], s['b'], s['nA'] + s['nB']))
    bs = np.array([x[2] for x in nb if not np.isnan(x[2])]); as_ = np.array([x[1] for x in nb if not np.isnan(x[1])])
    L.append('   %d neighbours: 2021-23 positive %d%% (median %+.3f) | 2024-26 positive %d%% (median %+.3f)' % (
        len(nb), 100 * (as_ > 0).mean(), np.median(as_), 100 * (bs > 0).mean(), np.median(bs)))
    out.setdefault('picks', []).append(dict(R=b['R'], bf=b['bf'], s=s0, nb=nb))
# simple version
for R, bf in ((1.5, 3.0), (2.0, 3.0), (3.0, 3.0)):
    best = None
    for scMin in range(8, 30):
        for ofMin in range(0, 9):
            P = json.loads(json.dumps(dict(RP.DEF))); P['kz'] = 'none'; P.update(R=R, bf=bf, scMin=scMin, ofMin=ofMin)
            x = evalP(P)
            if x is None: continue
            g, A, _ = x
            if A.sum() < minA: continue
            t = g[A].mean() / (g[A].std() / np.sqrt(A.sum()) + 1e-9)
            if best is None or t > best[0]: best = (t, P)
    if best is None: L.append('\n## simple %sR: too few signals' % R); continue
    s = stats(best[1])
    L.append('\n## SIMPLE (default points, only min score / trigger chosen) %sR buffer %s: min score %d trigger %d -> 21-23 %+.3f (%d) | 24-26 %+.3f (%d) range %+.3f..%+.3f | win %.0f%% | %.2f a day | years %s' % (
        R, bf, best[1]['scMin'], best[1]['ofMin'], s['a'], s['nA'], s['b'], s['nB'], s['ciB'][0], s['ciB'][1], 100 * s['win'], s['perday'],
        {y: round(v, 2) for y, v in s['years'].items()}))
    out.setdefault('simple', []).append(dict(R=R, bf=bf, scMin=best[1]['scMin'], ofMin=best[1]['ofMin'], s=s))
txt = '\n'.join(L); print(txt); open('robust_%d.txt' % cs, 'w').write(txt); pickle.dump(out, open('robust_%d.pkl' % cs, 'wb'))
