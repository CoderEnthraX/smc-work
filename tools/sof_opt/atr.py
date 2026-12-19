# atr.py - stop size study: stop = entry -/+ k x ATR14 (chart tf, Wilder)  [mode 'E']
# or beyond the signal candle + k x ATR [mode 'C'];  signal sets: defaults / every setup / research best
import sys, json, numpy as np, pickle, search as S, replay as RP, outcome as OC
cs = int(sys.argv[1])
ev = S.Ev(cs, 'base'); r = ev.r
H, L, C = r['H'], r['L'], r['C']
pc = np.r_[C[0], C[:-1]]
tr_ = np.maximum(H - L, np.maximum(abs(H - pc), abs(L - pc)))
atr = np.empty(len(C)); atr[:14] = np.nan; atr[13] = tr_[:14].mean()
for i in range(14, len(C)): atr[i] = (atr[i - 1] * 13 + tr_[i]) / 14
def base():
    P = json.loads(json.dumps(dict(RP.DEF))); P['kz'] = 'none'; P['fpOn'] = 0
    for j in range(15): P[RP.OFN[j]] = 1 if j != 10 else 0
    P['PO'] = [1] * 6
    return P
sets = {}
P = json.loads(json.dumps(dict(RP.DEF))); P['kz'] = 'none'; sets['indicator defaults'] = P
P = base(); P.update(scMin=0, ofMin=0, nrOn=0); sets['every setup (loose)'] = P
try:
    rb = pickle.load(open('research_%d.pkl' % cs, 'rb'))['best']
    sets['research best (2R pick)'] = rb[0]['P']
except Exception as e: print('no research pkl', e)
f0 = r['fok']
KS = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0]
RS = [1.0, 1.5, 2.0, 3.0, 4.0]
lines = ['=' * 100, 'CHART %d s  ATR stop study (ATR14 of the chart candles)' % cs]
out = {}
for nm, P in sets.items():
    f = f0 if ev.kzm[P.get('kz', 'none')] is None else (f0 & ev.kzm[P['kz']])
    sig = ev.B.sig(P, fok=f)
    if not sig or len(sig) < 10: lines.append('\n## %s: %d signals - too few' % (nm, len(sig) if sig else 0)); continue
    I = np.array([s[0] for s in sig]); D = np.array([s[1] for s in sig], np.int64)
    ok = ~np.isnan(atr[I]); I, D = I[ok], D[ok]
    yr = ev.year[I]; A = yr <= 2023
    en = C[I]; t0 = (r['T'][I] + cs).astype(np.int64)
    j = np.minimum(np.searchsorted(OC.MT, t0), len(OC.MT) - 1); cost = OC.MSP[j] + OC.COMM
    lines.append('\n## %s: %d signals (%d in 2021-23, %d in 2024-26); median ATR %.2f; median candle stop (buffer 0) %.2f = %.2f ATR' % (
        nm, len(I), A.sum(), (~A).sum(), np.median(atr[I]), np.median(np.where(D > 0, en - L[I], H[I] - en)),
        np.median(np.where(D > 0, en - L[I], H[I] - en) / atr[I])))
    res = {}
    for mode in ('E', 'C'):
        lines.append('  stop %s' % ('= entry -/+ k x ATR' if mode == 'E' else '= beyond the signal candle + k x ATR'))
        lines.append('    k     ' + ''.join('   %4.1fR: 21-23 / 24-26 / win' % R for R in RS))
        for k in KS:
            if mode == 'E': sl = np.where(D > 0, en - k * atr[I], en + k * atr[I])
            else: sl = np.where(D > 0, L[I] - k * atr[I], H[I] + k * atr[I])
            rk = np.maximum(abs(en - sl), 0.01)
            w = OC.walk(OC.MT, OC.MH, OC.ML, OC.MC, t0, D, en, sl, 300 * cs)
            tr = dict(st=w[:, 0], mfe=w[:, 1] / rk, mtm=w[:, 2] / rk, costR=cost / rk)
            row = '    %-5s ' % k
            for R in RS:
                g = OC.result_R(tr, R)
                a, b = g[A].mean() if A.any() else np.nan, g[~A].mean() if (~A).any() else np.nan
                res[(mode, k, R)] = (a, b, (g > 0).mean(), len(g), {int(y): float(g[yr == y].mean()) for y in np.unique(yr)})
                row += '   %+.3f / %+.3f / %2.0f%%     ' % (a, b, 100 * (g > 0).mean())
            lines.append(row)
    # best by the worse half (robust), then by 2021-23 only
    rob = max(res, key=lambda q: min(res[q][0], res[q][1]))
    pa = max(res, key=lambda q: res[q][0])
    for lab, q in (('best by the WORSE half (both halves count)', rob), ('best on 2021-23 only (then check 2024-26)', pa)):
        a, b, w, n, ys = res[q]
        lines.append('  %s: %s k %s, %sR -> 21-23 %+.3f, 24-26 %+.3f, win %.0f%%, years %s' % (
            lab, 'entry-ATR' if q[0] == 'E' else 'candle+ATR', q[1], q[2], a, b, 100 * w, {y: round(v, 2) for y, v in ys.items()}))
    out[nm] = res
txt = '\n'.join(lines); print(txt)
open('atr_%d.txt' % cs, 'w').write(txt); pickle.dump(out, open('atr_%d.pkl' % cs, 'wb'))
