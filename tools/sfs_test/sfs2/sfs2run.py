# sfs2run.py - runs SMC_Fractal_Strategy_by_EnthraX_v2.0 (its OWN Pine, translated by p2p + the m3 bench) bar by bar on real
# gold candles with the TradingView-style broker of ../sfs/sfsrun.py. Adds request.security_lower_tf (o, h, l, c, time,
# time_close of the intrabars of any lower timeframe, built from the 1m base candles, session-aligned like TradingView OANDA)
# and strict array indexes (a negative / out-of-range index stops the run, as TradingView would). Test only.
import sys, os, re, math as _m
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'sfs'))
sys.path.insert(0, os.path.join(HERE, '..', 'of12'))
sys.path.insert(0, os.path.join(HERE, '..', 'm3'))
sys.path.insert(0, os.path.join(HERE, '..', 'ob'))
import bench as B
import ofrun as O
import sfsrun as S
import sdata as SD

SRC = os.environ.get('SFS2', '/home/user/smc-work/SMC_Fractal_Strategy_by_EnthraX_v2.0.txt')
TFM = {'1': 60, '5': 300, '15': 900, '60': 3600, '240': 14400, 'D': 86400}
LIMIT = {'n': None}      # optional intrabar limit (number of chart bars from the end that get intrabars)

# strict indexes
def _get(self, i):
    if not isinstance(i, (int, np.integer)) or i < 0 or i >= len(self):
        raise IndexError('array.get index %r size %d' % (i, len(self)))
    return list.__getitem__(self, i)
def _set(self, i, v):
    if i < 0 or i >= len(self):
        raise IndexError('array.set index %r size %d' % (i, len(self)))
    list.__setitem__(self, i, v)
def _rem(self, i):
    if i < 0 or i >= len(self):
        raise IndexError('array.remove index %r size %d' % (i, len(self)))
    return list.pop(self, i)
B.PArr.get = _get
B.PArr.set = _set
B.PArr.remove = _rem


class S2Env(S.SEnv):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.g['request'].sltf = self.sltf2
        self._ltf = {}

    def ltf(self, tf):
        """every intrabar of timeframe tf: arrays of open time, close time, o, h, l, c (UTC seconds)"""
        r = self._ltf.get(tf)
        if r is not None: return r
        d = self.data
        m = TFM[tf]
        bt = d.bt.astype(np.int64)
        if tf == 'D':
            key = d.ss.astype(np.int64)
        else:
            key = d.ss + ((bt - d.ss) // m) * m
        i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(key) - 1]])
        st = key[i0]
        nx = np.array([S.next_17(int(x)) for x in st], dtype=np.int64)
        tc = nx if tf == 'D' else np.minimum(st + m, nx)
        r = dict(t=st, tc=tc, o=np.round(d.bo[i0], 2), h=np.round(np.maximum.reduceat(d.bh, i0), 2),
                 l=np.round(np.minimum.reduceat(d.bl, i0), 2), c=np.round(d.bc[i1], 2))
        self._ltf[tf] = r
        return r

    def sltf2(self, sym, tf, vals):
        d = self.data
        P_ = B.PArr
        i = self.i
        if LIMIT['n'] is not None and i < len(d.Tl) - LIMIT['n']:
            return tuple(P_([]) for _ in range(6))
        t0 = d.Tl[i]
        tcl = self.cbar_close(i)
        if TFM.get(tf) == d.cs or tf in ('', None):
            return (P_([d.Ol[i]]), P_([d.Hl[i]]), P_([d.Ll[i]]), P_([d.Cl[i]]), P_([t0 * 1000]), P_([tcl * 1000]))
        r = self.ltf(tf)
        a = int(np.searchsorted(r['t'], t0)); b = int(np.searchsorted(r['t'], tcl))
        return (P_(r['o'][a:b].tolist()), P_(r['h'][a:b].tolist()), P_(r['l'][a:b].tolist()), P_(r['c'][a:b].tolist()),
                P_((r['t'][a:b] * 1000).tolist()), P_((r['tc'][a:b] * 1000).tolist()))


REW = [('request.security_lower_tf(', 'request.sltf(')]


def make(cs, date, n, ovr=None, extra=(), src=SRC, wconv='fri', comm=0.13):
    """cs = chart seconds (60 / 300 / 900 / 3600 / 14400 / 86400), date = first chart bar (UTC date)"""
    old = S.SEnv
    S.SEnv = S2Env
    try:
        ex = list(REW) + list(extra)
        if cs >= 14400:
            env, d, br = _sd_make(cs, date, n, ovr, wconv, ex, src)
        else:
            n0 = O.find_index(cs, date)
            env, d, br = S.make(cs, n0, n, ovr, src=src, wconv=wconv, comm=comm, extra=ex)
    finally:
        S.SEnv = old
    return env, d, br


def _sd_make(cs, date, n, ovr, wconv, ex, src):
    d = SD.SData(cs, date, n)
    real = d.cs
    if real == 86400: d.cs = 14400
    env, d2, br = S.make(real, 0, d.n, ovr, data=d, wconv=wconv, extra=ex, src=src)
    d.cs = real
    tfm = env.g['timeframe']
    if real == 86400:
        tfm.period = 'D'; tfm.multiplier = 1; tfm.isminutes = False; tfm.isdaily = True; tfm.isintraday = False; tfm.isdwm = True
    tfm.in_seconds = lambda tf=None: real if tf is None else B.TFSEC[tf]
    return env, d, br


run = S.run

if __name__ == '__main__':
    import time as _tm, json
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    env, d, br = make(cs, date, n, ovr)
    t0 = _tm.time()
    log = run(env, d, br, n)
    g = env.g
    print('bars', n, 'secs %.1f' % (_tm.time() - t0))
    print('closed', len(br.closed), 'open', len(br.open), 'net %.2f' % sum(t.pnl for t in br.closed), 'anom', br.anom[:5])
    print({k: env.reg.nlive[k] for k in ('line', 'label', 'box')}, {k: len(env.reg.objs[k]) for k in ('line', 'label', 'box', 'table')})
    print('candles seen', [g['EN'][k].n + 1 for k in range(8)])
    nE = sum(1 for f, c in log for x in c if x[0] == 'E')
    print('entry calls', nE, 'fills', sum(1 for f, c in log for x in f if x[0] == 'F'))
