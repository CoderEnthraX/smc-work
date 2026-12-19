# pool.py - every (candle, side) that has an eligible candidate, with all score parts as features + trade results
import numpy as np, fast as F, replay as RP, outcome as OC, pickle, sys
FN = ['spike', 'absorb', 'exhaust', 'sdelta', 'ddiv', 'stopvol', 'effort', 'nosupply', 'dflip', 'imbal', 'footp', 'mfidiv', 'obvdiv', 'rsidiv', 'htfbias']
PN = ['cOB', 'cFVG', 'hZone', 'swSweep', 'dwmSweep', 'eqSweep']


def build(cs, name, scWin=3, bfs=(1.0,)):
    r = F.load(cs, name); B = F.Book(r); pp = B.pp
    cv = pp['cv']; ci = pp['ci']
    sd, c, ty, k, a0, w = (cv[:, j] for j in range(6))
    side = np.where(sd == 1, 0, 1)
    # keep every record (each = a possible setup); features
    mask = c & 63; dp = (c >> 6) & 1; ag = (c >> 7) & 1; sg = (c >> 8) & 1
    since = pp['since']; fire = pp['fire']
    ofa = np.zeros((len(ci), 15), bool)
    for j in range(15):
        ofa[:, j] = fire[side, 14, ci] if j == 14 else since[side, j, ci] < scWin
    X = dict(i=ci, d=np.where(side == 0, 1, -1), ty=ty, k=k, w=w, dp=dp, ag=ag, sg=sg, mask=mask, of=ofa, fok=r['fok'][ci],
             year=B.year[ci], nyMin=B.nyMin[ci], istH=B.istH[ci], dow=B.dow[ci])
    for j in range(6): X[PN[j]] = (mask >> j) & 1
    # unique (bar, side) setups for outcomes
    key = side.astype(np.int64) * B.n + ci
    uk, inv = np.unique(key, return_inverse=True)
    sig = [(int(q % B.n), 1 if q // B.n == 0 else -1, 0, False, 0, 0) for q in uk]
    out = {}
    for bf in bfs:
        tr = OC.trades(r, sig, bf)
        out[bf] = {kk: tr[kk][inv] for kk in ('st', 'mfe', 'mtm', 'costR', 'rk', 'held')}
    X['out'] = out
    return X


if __name__ == '__main__':
    cs = int(sys.argv[1]); name = sys.argv[2]
    X = build(cs, name, bfs=(0.0, 0.5, 1.0, 2.0, 3.0))
    pickle.dump(X, open('/tmp/claude-0/s/626716654269/scratchpad/opt/pool_%d_%s.pkl' % (cs, name), 'wb'))
    print('records', len(X['i']))
