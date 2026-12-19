# recordx.py - record.py for 1h / 4h / D / W / M charts (bench copy with session-aligned candles + grouped lower-timeframe candles)
import sys
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/ob')
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/m3')
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/opt/m3x')
import bench as B
assert 'm3x' in B.__file__
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/opt')
import record as R  # imports sofrun -> ofrun (they import 'bench' = the m3x copy already loaded)
import ofrun as O, numpy as np
assert O.B is B


def sltf(self, sym, tf, vals):
    d = self.data
    t0 = d.Tl[self.i]; t1 = int(d.Tnext[self.i])
    a = int(np.searchsorted(d.bt, t0)); b = int(np.searchsorted(d.bt, t1))
    bt = d.bt[a:b]
    sec = B.TFSEC.get(tf, 60)
    if sec <= 60 or b <= a:
        o, h, l, c, v = d.bo[a:b], d.bh[a:b], d.bl[a:b], d.bc[a:b], d.bv[a:b]
    else:
        k = (bt - t0) // sec
        i0 = np.flatnonzero(np.concatenate([[True], k[1:] != k[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(k) - 1]])
        o = d.bo[a:b][i0]; h = np.maximum.reduceat(d.bh[a:b], i0); l = np.minimum.reduceat(d.bl[a:b], i0); c = d.bc[a:b][i1]
        v = np.add.reduceat(d.bv[a:b], i0)
    P_ = B.PArr
    return (P_(np.round(o, 2).tolist()), P_(np.round(h, 2).tolist()), P_(np.round(l, 2).tolist()), P_(np.round(c, 2).tolist()), P_(v.tolist()))


O.OEnv.sltf = sltf
CSX = {3600: 3600, 14400: 14400, 86400: 86400, 604800: 604800, 2628000: 2628000}


def nbars(cs):
    d = B.Data(cs, 0, 10)  # builds the whole chart series internally
    return d


def chart_times(cs):
    z = np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz'); t = z['t'].astype(np.int64)
    if cs < 14400:
        return np.unique(t // cs) * cs
    tf_ = {14400: '240', 86400: 'D', 604800: 'W', 2628000: 'M'}[cs]
    ss_, d17_, off_ = B.session_starts(t)
    key = B.Data.bucket(tf_, t, ss_, d17_, off_)
    i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]]))
    return key[i0] if cs < 2628000 else t[i0]
