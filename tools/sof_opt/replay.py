# replay.py - the indicator's signal rule rebuilt from the recorded score parts (record.py), for any scoring setting.
import numpy as np
OFN = ['spOn', 'abOn', 'exOn', 'sdOn', 'dvOn', 'stOn', 'evOn', 'nsOn', 'flOn', 'skOn', 'fpOn', 'mfOn', 'obOn', 'rsOn', 'hbOn']
OFP = ['spPt', 'abPt', 'exPt', 'sdPt', 'dvPt', 'stPt', 'evPt', 'nsPt', 'flPt', 'skPt', 'fpPt', 'mfPt', 'obPt', 'rsPt', 'hbPt']
OFM = ['spMu', 'abMu', 'exMu', 'sdMu', 'dvMu', 'stMu', 'evMu', 'nsMu', 'flMu', 'skMu', 'fpMu', 'mfMu', 'obMu', 'rsMu', 'hbMu']
DEF = dict(spOn=1, abOn=1, exOn=1, sdOn=1, dvOn=1, stOn=1, evOn=1, nsOn=1, flOn=1, skOn=1, fpOn=0, mfOn=1, obOn=1, rsOn=1, hbOn=1,
           spPt=1, abPt=2, exPt=2, sdPt=1, dvPt=2, stPt=2, evPt=1, nsPt=1, flPt=1, skPt=1, fpPt=1, mfPt=1, obPt=1, rsPt=1, hbPt=1,
           scWin=3, scMin=15, ofMin=4, nrOn=1, nrN=10, nrOpp=1, allM=0,
           uM=1, uI=0, uN=0, ctOn=1, ctPt=2, pbOn=1, pbPt=0, hpOn=1, hpPt=3, hpEarly=0, sgOn=1, sgPt=1, sgOnly=0, aOnly=0,
           dpOn=1, dpPt=2, haOn=1, haPt=2, P=[2, 1, 3, 2, 3, 2], PO=[1, 1, 1, 1, 1, 1])
for m in OFM: DEF[m] = 0


def prep(r):
    """per-bar arrays independent of the scoring setting"""
    n = len(r['T'])
    ob, os_ = r['ob'], r['os']
    fire = np.zeros((2, 15, n), bool)
    for j in range(15):
        fire[0, j] = (ob >> j) & 1
        fire[1, j] = (os_ >> j) & 1
    # bars since last fire (conditions 0..13), condition 14 = state
    since = np.full((2, 15, n), 10 ** 6, np.int32)
    idx = np.arange(n)
    for s in range(2):
        for j in range(14):
            last = np.where(fire[s, j], idx, -10 ** 6)
            last = np.maximum.accumulate(last)
            since[s, j] = idx - last
    # candidates flattened
    ci, cv = [], []
    for i, cl in enumerate(r['cands']):
        if cl:
            for c in cl:
                ci.append(i); cv.append(c)
    cv = np.array(cv, np.int64).reshape(-1, 6)
    return dict(n=n, fire=fire, since=since, ci=np.array(ci, np.int64), cv=cv)


def cand_points(pp, P):
    """returns per candidate-record: side, points, ok(eligible), a"""
    cv = pp['cv']
    sd, c, ty, k, a0, w = (cv[:, j] for j in range(6))
    mask = c & 63; dp = (c >> 6) & 1; ag = (c >> 7) & 1; sg = (c >> 8) & 1
    po = np.array(P['PO'], bool); pw = np.array(P['P'], np.int64) * po
    en = (mask[:, None] >> np.arange(6)) & 1
    anyp = (en * po).sum(1) > 0
    pts = (en * pw).sum(1)
    ut = np.array([P['uM'], P['uI'], P['uN']], bool)[k]
    isC, isP, isH = ty == 0, ty == 1, ty == 2
    dpu = dp.astype(bool) & bool(P['dpOn'])
    okC = isC & bool(P['ctOn']) & (anyp | dpu) & ((sg == 1) | (not P['sgOnly']))
    okP = isP & bool(P['pbOn']) & anyp
    okH = isH & bool(P['hpOn']) & ((w == 1) | bool(P['hpEarly']))
    ok = ut & (okC | okP | okH)
    tot = np.where(isC, P['ctPt'] + pts + dpu * P['dpPt'] + ag * P['haPt'] * P['haOn'] + sg * P['sgPt'] * P['sgOn'],
          np.where(isP, P['pbPt'] + pts + ag * P['haPt'] * P['haOn'],
                   P['hpPt'] + pts + P['haPt'] * P['haOn'] + P['dpPt'] * P['dpOn']))
    a = np.where(isC, ag.astype(bool) & anyp, np.where(isP, ag.astype(bool), True))
    if P['aOnly']: ok = ok & a
    return sd, tot, ok, a, ty, k


def best_cands(pp, P):
    n = pp['n']
    sd, tot, ok, a, ty, k = cand_points(pp, P)
    ci = pp['ci']
    best = np.full((2, n), -1, np.int64); bty = np.full((2, n), -1, np.int8); ba = np.zeros((2, n), bool); bk = np.full((2, n), -1, np.int8)
    sel = np.flatnonzero(ok)
    # first max wins (strict >): iterate in record order
    for j in sel:
        s = 0 if sd[j] == 1 else 1; i = ci[j]
        if tot[j] > best[s, i]:
            best[s, i] = tot[j]; bty[s, i] = ty[j]; ba[s, i] = a[j]; bk[s, i] = k[j]
    return best, bty, ba, bk


def of_scores(pp, P):
    n = pp['n']; since = pp['since']; fire = pp['fire']
    sc = np.zeros((2, n), np.int64); of = np.zeros((2, n), np.int64); okm = np.ones((2, n), bool)
    for j in range(15):
        if not P[OFN[j]]: continue
        p = P[OFP[j]]
        act = fire[:, 14] if j == 14 else since[:, j] < P['scWin']
        sc += act * p
        if j < 14: of += act * p
        if P[OFM[j]] or P['allM']: okm &= act
    return sc, of, okm


def signals(r, pp, P, fok=None, cache=None):
    best, bty, ba, bk = best_cands(pp, P) if cache is None or 'best' not in cache else cache['best']
    sc, of, okm = of_scores(pp, P)
    f = r['fok'] if fok is None else fok
    to = sc + best
    sig = f & okm & (best >= 0) & (of >= P['ofMin']) & (bool(P['allM']) | (to >= P['scMin']))
    both = sig[0] & sig[1]
    sb = sig[0] & ~(both & ~(to[0] > to[1])); ss = sig[1] & ~(both & ~(to[1] > to[0]))
    out = []
    lsB = lsS = -10 ** 7
    idx = np.flatnonzero(sb | ss)
    nrN = P['nrN'] if P['nrOn'] else 0
    for i in idx:
        b = sb[i] and i - lsB >= nrN; s = ss[i] and i - lsS >= nrN
        if b:
            lsB = i
            if P['nrOpp']: lsS = -10 ** 7
        if s:
            lsS = i
            if P['nrOpp']: lsB = -10 ** 7
        if b: out.append((i, 1, int(bty[0, i]), bool(ba[0, i]), int(to[0, i]), int(bk[0, i])))
        if s: out.append((i, -1, int(bty[1, i]), bool(ba[1, i]), int(to[1, i]), int(bk[1, i])))
    return out
