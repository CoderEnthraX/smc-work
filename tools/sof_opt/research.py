# research.py - per chart: (1) item usefulness (with vs without, both halves), (2) best points per item with ALL items ON
# (coordinate descent on 2021-23), best minimum score / trigger, then the 2024-26 check.
import sys, json, numpy as np, pickle, search as S, replay as RP, outcome as OC
cs = int(sys.argv[1]); minA = int(sys.argv[2])
ev = S.Ev(cs, 'base')
ITEMS = [('of', j) for j in range(15) if j != 10] + [('P', j) for j in range(6)] + [('x', k) for k in ('dpPt', 'haPt', 'sgPt', 'ctPt', 'pbPt', 'hpPt')]
NM = {('of', j): n for j, n in enumerate(['Volume spike', 'Absorption', 'Exhaustion', 'Strong delta', 'Delta divergence', 'Stopping volume', 'Effort vs result',
      'No supply / demand', 'Delta flip', 'Imbalance stacking', 'Footprint', 'MFI divergence', 'OBV divergence', 'RSI divergence', 'HTF bias'])}
NM.update({('P', j): n for j, n in enumerate(['Chart order block', 'Chart FVG', 'HTF zone', 'Swing sweep', 'Day/week/month sweep', 'Equal highs/lows sweep'])})
NM.update({('x', 'dpPt'): 'Deep (pullback line)', ('x', 'haPt'): 'HTF trend agrees', ('x', 'sgPt'): 'Strong leg', ('x', 'ctPt'): 'CONT type',
           ('x', 'pbPt'): 'PB type', ('x', 'hpPt'): 'HTF PB type'})
def getw(P, it):
    t, j = it
    return P[RP.OFP[j]] if t == 'of' else P['P'][j] if t == 'P' else P[j]
def setw(P, it, v):
    t, j = it
    if t == 'of': P[RP.OFP[j]] = v
    elif t == 'P': P['P'][j] = v
    else: P[j] = v
def base():
    P = json.loads(json.dumps(dict(RP.DEF))); P['kz'] = 'none'; P['fpOn'] = 0
    for j in range(15): P[RP.OFN[j]] = 1 if j != 10 else 0
    P['PO'] = [1] * 6
    return P
def evalP(P):
    x = ev.run(P)
    if x is None: return None
    tr, g = x; A = tr['year'] <= 2023
    return g, A, tr
def score(P):
    x = evalP(P)
    if x is None: return -9
    g, A, _ = x
    if A.sum() < minA: return -9 + A.sum() / minA
    gA = g[A]; return float(gA.mean() / (gA.std() / np.sqrt(len(gA)) + 1e-9))
def desc(P):
    x = evalP(P)
    if x is None: return 'no signals'
    g, A, tr = x; B = ~A
    yrs = {int(k): round(float(g[tr['year'] == k].mean()), 2) for k in np.unique(tr['year'])}
    f = lambda m: '%d tr, win %.0f%%, avg %+.3fR' % (m.sum(), 100 * (g[m] > 0).mean(), g[m].mean()) if m.sum() else '0 tr'
    return '2021-23: %s | 2024-26: %s | years %s | %.2f/day' % (f(A), f(B), yrs, len(g) / (ev.daysA + ev.daysB))
out = {'cs': cs}
lines = ['=' * 100, 'CHART %d s' % cs]
for R, bf in ((2.0, 3.0), (3.0, 3.0), (2.0, 1.0)):
    P = base(); P['R'] = R; P['bf'] = bf
    # make it loose so items can be measured: min score low, trigger 0, no repeat filter off
    P.update(scMin=0, ofMin=0, nrOn=0)
    x = evalP(P)
    if x is None: continue
    g, A, tr = x
    # (1) usefulness: score parts of each signal -> with vs without
    sc_rows = []
    pp = ev.B.pp; since = pp['since']; fire = pp['fire']
    s_ = np.where(tr['D'] == 1, 0, 1); I = tr['I']
    lines.append('\n-- usefulness, loose signals (every setup), target %sR, buffer %s: all %s' % (R, bf, desc(P)))
    for j in range(15):
        if j == 10: continue
        has = fire[s_, 14, I] if j == 14 else since[s_, j, I] < P['scWin']
        if has.sum() < 20: lines.append('  %-24s too rare (%d)' % (NM[('of', j)], has.sum())); continue
        la = g[has & A].mean() - g[~has & A].mean(); lb = g[has & ~A].mean() - g[~has & ~A].mean()
        verdict = 'USEFUL' if la > 0.01 and lb > 0.01 else 'HARMFUL' if la < -0.01 and lb < -0.01 else 'no clear effect'
        lines.append('  %-24s share %5.1f%%  lift 21-23 %+.3f  24-26 %+.3f  -> %s' % (NM[('of', j)], 100 * has.mean(), la, lb, verdict))
        out.setdefault('lift_%s_%s' % (R, bf), {})[NM[('of', j)]] = (la, lb, verdict)
    lines.append('  (SMC points: see pool lift below)')
# SMC points usefulness from the pool (every candidate)
import pool as PL
X = PL.build(cs, 'base', bfs=(3.0,))
o = X['out'][3.0]; Ay = X['year'] <= 2023
for R in (2.0, 3.0):
    g = np.where(o['mfe'] >= R, R, np.where(o['st'] > 0, -1.0, o['mtm'])) - o['costR']
    lines.append('\n-- SMC parts usefulness (every candidate setup), %sR buffer 3: all 21-23 %+.3f  24-26 %+.3f' % (R, g[Ay].mean(), g[~Ay].mean()))
    feats = [(n, X[p].astype(bool)) for n, p in zip(['Chart order block', 'Chart FVG', 'HTF zone', 'Swing sweep', 'Day/week/month sweep', 'Equal highs/lows sweep'], PL.PN)] + \
            [('Deep (pullback line)', X['dp'].astype(bool)), ('HTF trend agrees', X['ag'].astype(bool)), ('Strong leg', X['sg'].astype(bool)),
             ('CONT type', X['ty'] == 0), ('PB type', X['ty'] == 1), ('HTF PB type', X['ty'] == 2), ('Main tier', X['k'] == 0), ('Internal tier', X['k'] == 1),
             ('Inner tier', X['k'] == 2), ('Buys', X['d'] == 1)]
    for n, f in feats:
        if f.sum() < 20: lines.append('  %-24s too rare (%d)' % (n, f.sum())); continue
        la = g[f & Ay].mean() - g[~f & Ay].mean() if (f & Ay).any() and (~f & Ay).any() else np.nan
        lb = g[f & ~Ay].mean() - g[~f & ~Ay].mean() if (f & ~Ay).any() and (~f & ~Ay).any() else np.nan
        verdict = 'USEFUL' if la > 0.01 and lb > 0.01 else 'HARMFUL' if la < -0.01 and lb < -0.01 else 'no clear effect'
        lines.append('  %-24s share %5.1f%%  lift 21-23 %+.3f  24-26 %+.3f  -> %s' % (n, 100 * f.mean(), la, lb, verdict))
        out.setdefault('smc_%s' % R, {})[n] = (la, lb, verdict)
# (2) best points per item with ALL items ON
best = None
for R, bf in ((2.0, 3.0), (3.0, 3.0), (2.0, 1.0), (4.0, 3.0)):
    P = base(); P['R'] = R; P['bf'] = bf
    sc = score(P)
    for rnd in range(2):
        for it in ITEMS + [('m', 'scMin'), ('m', 'ofMin'), ('m', 'scWin')]:
            if it[0] == 'm':
                vals = range(1, 40) if it[1] == 'scMin' else range(0, 12) if it[1] == 'ofMin' else range(1, 8)
                cur = P[it[1]]
                for v in vals:
                    Q = json.loads(json.dumps(P)); Q[it[1]] = v; s2 = score(Q)
                    if s2 > sc + 1e-9: sc, P = s2, Q
                continue
            for v in range(0, 7):
                Q = json.loads(json.dumps(P)); setw(Q, it, v); s2 = score(Q)
                if s2 > sc + 1e-9: sc, P = s2, Q
    if best is None or sc > best[0]: best = (sc, P)
    lines.append('\n-- best points with ALL items ON, target %sR buffer %s (chosen on 2021-23): t %.2f' % (R, bf, sc))
    lines.append('   ' + desc(P))
    lines.append('   points: ' + ', '.join('%s %d' % (NM[it], getw(P, it)) for it in ITEMS))
    lines.append('   minimum total score %d, order-flow trigger %d, an item counts for %d candles' % (P['scMin'], P['ofMin'], P['scWin']))
    # most possible total score
    mx = sum(getw(P, ('of', j)) for j in range(15) if j != 10) + max(P['ctPt'] + P['dpPt'] + P['sgPt'], P['pbPt'], P['hpPt'] + P['dpPt']) + P['haPt'] + sum(P['P'])
    lines.append('   most possible total score with these points: %d' % mx)
    out.setdefault('best', []).append(dict(R=R, bf=bf, t=sc, P=P, desc=desc(P), mx=mx))
txt = '\n'.join(lines)
print(txt)
open('research_%d.txt' % cs, 'w').write(txt)
pickle.dump(out, open('research_%d.pkl' % cs, 'wb'))
