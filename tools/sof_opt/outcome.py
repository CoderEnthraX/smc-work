# outcome.py - trade result of a signal on the 1-minute path (like the indicator's box, but minute by minute):
# entry = signal candle close, stop = beyond the signal candle + buffer, stop first when a minute touches both.
import numpy as np, numba
z = np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz')
MT = z['t'].astype(np.int64); MH = z['h'] / 100.0; ML = z['l'] / 100.0; MC = z['c'] / 100.0; MSP = z['sp'] / 100.0
COMM = 0.14  # 0.07 per oz per side


@numba.njit(cache=True)
def walk(mt, mh, ml, mc, t0s, ds, ens, sls, hor):
    n = len(t0s)
    out = np.empty((n, 4))  # stopped(0/1), mfe price (before the stop minute), mtm price at the end, minutes held
    for q in range(n):
        j = np.searchsorted(mt, t0s[q])
        d = ds[q]; en = ens[q]; sl = sls[q]; tend = t0s[q] + hor
        mfe = 0.0; st = 0.0; k = j; last = en
        while k < len(mt) and mt[k] < tend:
            if (d > 0 and ml[k] <= sl) or (d < 0 and mh[k] >= sl):
                st = 1.0; break
            f = (mh[k] - en) if d > 0 else (en - ml[k])
            if f > mfe: mfe = f
            last = mc[k]
            k += 1
        out[q, 0] = st; out[q, 1] = mfe; out[q, 2] = (last - en) * d; out[q, 3] = k - j
    return out


def trades(r, sig, bf=1.0, bfU='Price', hor_bars=300):
    """sig = list of (i, d, ...) from replay.signals -> dict of arrays"""
    if not sig:
        return None
    cs = r['cs']
    I = np.array([s[0] for s in sig]); D = np.array([s[1] for s in sig], np.int64)
    en = r['C'][I]
    b = bf if bfU == 'Price' else en * bf / 100.0
    sl = np.where(D > 0, r['L'][I] - b, r['H'][I] + b)
    rk = np.maximum(np.abs(en - sl), 0.01)
    t0 = r['T'][I] + cs
    w = walk(MT, MH, ML, MC, t0.astype(np.int64), D, en, sl, hor_bars * cs)
    j = np.searchsorted(MT, t0); j = np.minimum(j, len(MT) - 1)
    cost = MSP[j] + COMM
    return dict(I=I, D=D, t=r['T'][I], en=en, rk=rk, st=w[:, 0], mfe=w[:, 1] / rk, mtm=w[:, 2] / rk, held=w[:, 3], costR=cost / rk,
                ty=np.array([s[2] for s in sig]), a=np.array([s[3] for s in sig]), sc=np.array([s[4] for s in sig]), k=np.array([s[5] for s in sig]))


def result_R(tr, R):
    """net R per trade for target R (stop = -1, target = +R, neither = mark to market at the end), minus costs"""
    win = tr['mfe'] >= R
    g = np.where(win, R, np.where(tr['st'] > 0, -1.0, tr['mtm']))
    return g - tr['costR']
