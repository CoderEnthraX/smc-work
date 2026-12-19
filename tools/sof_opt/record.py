# record.py - run the indicator's own Pine and store, per candle, every piece of the score so any setting can be replayed.
import sys, os, pickle, time
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/sof')
import sofrun as S, ofrun as O
import numpy as np

EXTRA = [
    ('type Cd\n    int    c = -1', 'float[] recA = array.new_float()\ntype Cd\n    int    sd = 0\n    int    c = -1'),
    ('method take(Cd cd, int c, int ty, int k, bool a, string tx, float l) =>\n    if (a or',
     'method take(Cd cd, int c, int ty, int k, bool a, string tx, float l) =>\n    recA.push(cd.sd)\n    recA.push(c)\n    recA.push(ty)\n    recA.push(k)\n    recA.push(a ? 1 : 0)\n    if (a or'),
    ('Cd cdB = Cd.new()', 'Cd cdB = Cd.new(sd = 1)'),
    ('Cd cdS = Cd.new()', 'Cd cdS = Cd.new(sd = -1)'),
    ('            ch.take(hpPt + pp', '            recA.push(win ? 9 : 8)\n            ch.take(hpPt + pp'),
]
BITS = dict(p0Pt=1, p1Pt=2, p2Pt=4, p3Pt=8, p4Pt=16, p5Pt=32, dpPt=64, haPt=128, sgPt=256, ctPt=0, pbPt=0, hpPt=0)
BASE = dict(uM=True, uI=True, uN=True, hpEarly=True, grMode='A and B', ofMin=0, scMin=1, nrOn=False, haOn=True, dpOn=True, sgOn=True,
            sgOnly=False, ctOn=True, pbOn=True, hpOn=True, p0On=True, p1On=True, p2On=True, p3On=True, p4On=True, p5On=True)


def record(cs, date, n, ovr=None, bits=True, check=False):
    o = dict(BASE)
    if bits: o.update(BITS)
    o.update(ovr or {})
    n0 = O.find_index(cs, date) if isinstance(date, str) else date
    env, d = S.make(cs, n0, n, ovr=o, extra=EXTRA)
    g = env.g
    T = np.array(d.T); ob = np.zeros(n, np.int32); osl = np.zeros(n, np.int32); fk = np.zeros(n, bool); qt = np.zeros(n, np.int8)
    atr = np.zeros(n); cands = [None] * n; sig = []
    for i in range(n):
        env.step(i, n)
        bA = g['bA']; sA = g['sA']
        m1 = m2 = 0
        for j in range(15):
            if bA.get(j): m1 |= 1 << j
            if sA.get(j): m2 |= 1 << j
        ob[i] = m1; osl[i] = m2; fk[i] = bool(g['fOk']); qt[i] = int(g['qTr'] or 0)
        a = g.get('atrV'); atr[i] = a if a is not None and a == a else np.nan
        r = list(g['recA'].a) if hasattr(g['recA'], 'a') else list(g['recA'])
        if r:
            cl = []; k = 0; w = 1
            while k < len(r):
                if r[k] in (8, 9): w = int(r[k]) - 8; k += 1; continue
                cl.append((int(r[k]), int(r[k + 1]), int(r[k + 2]), int(r[k + 3]), int(r[k + 4]), w)); w = 1; k += 5
            cands[i] = cl
        if check: sig.append((bool(g['sigB']), bool(g['sigS'])))
    return dict(cs=cs, n0=n0, T=T, O=np.array(d.O), H=np.array(d.H), L=np.array(d.L), C=np.array(d.C), ob=ob, os=osl, fok=fk, qtr=qt,
                atr=atr, cands=cands, sig=sig, ovr=o)


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    t0 = time.time(); r = record(cs, date, n); print('secs', time.time() - t0)
    print(sum(1 for c in r['cands'] if c), r['cands'][next(i for i, c in enumerate(r['cands']) if c)])
