# sdata.py - session-aligned chart bars for 4h / 1D charts (TradingView OANDA / FxPro: 4h from 17:00 New York, D = 17:00 to
# 17:00), with each bar's real close time (TCl: the 4h bar or the session's end, whichever first; D: the next 17:00 NY).
import numpy as np
import sfsrun as S
import bench as B

NPZ = '/home/user/smc-work/tools/data/gold_m1_utc.npz'
_CACHE = {}


def bars(cs):
    if cs in _CACHE: return _CACHE[cs]
    z = np.load(NPZ)
    t = z['t'].astype(np.int64)
    o, h, l, c = (z[k].astype(np.float64) / 100.0 for k in ('o', 'h', 'l', 'c'))
    v = z['tv'].astype(np.float64)
    ss, d17, off = B.session_starts(t)
    key = ss if cs == 86400 else ss + ((t - ss) // cs) * cs
    i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(t) - 1]])
    ct = key[i0]
    nxt = np.array([S.next_17(int(x)) for x in ct], dtype=np.int64)
    tcl = nxt if cs == 86400 else np.minimum(ct + cs, nxt)
    r = dict(t=ct, o=o[i0], h=np.maximum.reduceat(h, i0), l=np.minimum.reduceat(l, i0), c=c[i1], v=np.add.reduceat(v, i0), tc=tcl,
             bt=t, bo=o, bh=h, bl=l, bc=c, bv=v)
    _CACHE[cs] = r
    return r


class SData(B.Data):
    def __init__(self, cs, date, n, pre_days=70):
        r = bars(cs)
        import datetime
        t0 = int(datetime.datetime.strptime(date, '%Y-%m-%d').replace(tzinfo=datetime.timezone.utc).timestamp())
        n0 = int(np.searchsorted(r['t'], t0))
        n = min(n, len(r['t']) - n0)
        s = slice(n0, n0 + n)
        self.n = n
        self.T = r['t'][s]; self.O = r['o'][s].round(2); self.H = r['h'][s].round(2); self.L = r['l'][s].round(2); self.C = r['c'][s].round(2)
        self.V = r['v'][s]; self.cs = cs
        self.TCl = r['tc'][s].tolist()
        a = np.searchsorted(r['bt'], self.T[0] - pre_days * 86400); b = np.searchsorted(r['bt'], self.TCl[-1])
        self.bt, self.bo, self.bh, self.bl, self.bc, self.bv = (r[k][a:b] for k in ('bt', 'bo', 'bh', 'bl', 'bc', 'bv'))
        self.ss, self.d17, self.off = B.session_starts(self.bt)
        self.css, self.cd17, self.coff = B.session_starts(self.T)
        self.htf = {}
        self.Tl = self.T.tolist(); self.Ol = self.O.tolist(); self.Hl = self.H.tolist(); self.Ll = self.L.tolist(); self.Cl = self.C.tolist()
        self.Vl = self.V.tolist(); self.HLl = ((self.H + self.L + 2 * self.C) / 4).tolist()
        self.H2l = ((self.H + self.L) / 2).tolist(); self.H3l = ((self.H + self.L + self.C) / 3).tolist()
        self.O4l = ((self.O + self.H + self.L + self.C) / 4).tolist()
        self.TMl = [int(x) * 1000 for x in self.Tl]


def make(cs, date, n, ovr=None, wconv='fri', extra=()):
    """S.make for a session-aligned 4h / 1D chart"""
    d = SData(cs, date, n)
    real = d.cs
    if real == 86400:
        d.cs = 14400          # the bench's timeframe table has no 1D: build with 4h, then fix the timeframe namespace
    env, d2, br = S.make(real, 0, d.n, ovr, data=d, wconv=wconv, extra=extra)
    d.cs = real
    tfm = env.g['timeframe']
    if real == 86400:
        tfm.period = 'D'; tfm.multiplier = 1; tfm.isminutes = False; tfm.isdaily = True; tfm.isintraday = False; tfm.isdwm = True
    tfm.in_seconds = lambda tf=None: real if tf is None else B.TFSEC[tf]
    return env, d, br
