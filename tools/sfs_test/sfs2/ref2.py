# ref2.py - separate reference for the v2 strategy's candles + structure (test only):
#  1. candles of every timeframe: below the chart = TradingView intrabars rebuilt from the 1m base (session-aligned buckets,
#     time_close = the bucket end or the 17:00 New York session end); at / above the chart = ../sfs/ref.py candles (chart bars
#     grouped by bucket, complete at the bar that closes at the bucket end or the session's last bar, else late at the next);
#  2. the structure of each timeframe = the SMC indicator file (its own Pine) run on those candles, with the sweep check as an
#     oracle (the next timeframe candle's close is known), plus the swing of each break (price + candle) and the swings the
#     3-candle pullback trackers confirm;
#  3. a separate timing model per engine: a candle whose break needs the check waits for its next-timeframe candle, candles
#     completed meanwhile wait behind it.
import sys, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'sfs'))
sys.path.insert(0, os.path.join(HERE, '..', 'of12'))
sys.path.insert(0, os.path.join(HERE, '..', 'm3'))
sys.path.insert(0, os.path.join(HERE, '..', 'ob'))
import bench as B
import sfsrun as S
import ref as R

TFS = ('1', '5', '15', '60', '240', 'D', 'W', 'M')
SEC = (60, 300, 900, 3600, 14400, 86400)

REW = [R.REW[0], R.REW[1],
       (R.REW[2][0], R.REW[2][1].replace('__mark(s, o, isCho, d, rp)', '__mark(s, o, isCho, d, rp, rb)')),
       R.REW[3],
       ('    [plP, plB] = loT.update(_swpL)\n', '    [plP, plB] = loT.update(_swpL)\n    __trk(phP, plP)\n')]
_PROG = {}


def smc_prog():
    if 'p' not in _PROG:
        text = open(R.SMC, encoding='utf-8').read()
        for a, b in REW:
            assert text.count(a) == 1, ('SMC rewrite not found', a[:60])
            text = text.replace(a, b)
        tmp = os.path.join(HERE, '_smc_ref2_%d.txt' % os.getpid())
        open(tmp, 'w', encoding='utf-8').write(text)
        _PROG['p'] = B.Prog(tmp, 'REF2')
        os.remove(tmp)
    return _PROG['p']


def nn(v):
    return None if B.isna(v) else B.norm(v)


def lv(o):
    """(price, x1, sg-flag) of a level or None"""
    return None if B.isna(o) else (nn(o.price), int(o.x1))


def structure(base, cl, k, flags, ovr):
    """per candle: pre / post view (trend, ceiling, floor, run high, run low), events [(d, kind, strong, swing price, swing
    candle)], need (the break waits for the check), conf (swings confirmed by the trackers: high, low)"""
    chkC, chkB = flags
    cs = {0: 60, 1: 300, 2: 900, 3: 3600}.get(k, 14400)
    d = R.CData(base, cl, cs)
    env = B.Env(smc_prog(), d, ovr, False, True)
    R.safe_sec(env)
    g = env.g
    cur = {}

    def conf(dd, price, isCho):
        on = (chkC if isCho else chkB) and k < 7
        if not on: return True
        cur['need'] = True
        u = cl[cur['i']].get('up')
        if u is None:
            cur['noup'] = True
            return True
        return (u['c'] - price) * dd > 0

    def mark(s, o, isCho, dd, rp, rb):
        if not B.isna(rp):
            o.sgx = (not isCho) and bool(s.idmHit)
        cur['ev'].append((dd, 2 if isCho else 1, bool(isCho and getattr(s, 'sgx', False)), nn(rp), None if B.isna(rb) else int(rb)))

    def snap():
        cur['pre'] = (g['trendDir'], lv(g['ceilS']), lv(g['florS']), nn(g['mRunHi']), nn(g['mRunLo']))

    def trk(ph, pl):
        cur['trk'] = (nn(ph), nn(pl))
    g['__conf'] = conf; g['__mark'] = mark; g['__snap'] = snap; g['__trk'] = trk
    out = []
    n = len(cl)
    for i in range(n):
        cur.clear(); cur['i'] = i; cur['ev'] = []; cur['need'] = False; cur['trk'] = (None, None)
        env.step(i, n)
        post = (g['trendDir'], lv(g['ceilS']), lv(g['florS']), nn(g['mRunHi']), nn(g['mRunLo']))
        ev = sorted(cur['ev'], key=lambda x: -x[0])
        out.append(dict(pre=cur['pre'], post=post, ev=ev, need=cur['need'], trk=cur['trk'], noup=cur.get('noup', False)))
    return out


# ------------------------------------------------------------------------------------------------ candles
def intrabars(d, tf, bars):
    """intrabar candles of timeframe tf for the chart bars in 'bars' (TradingView: open time inside the chart bar)"""
    m = {'1': 60, '5': 300, '15': 900, '60': 3600, '240': 14400}.get(tf)
    bt = d.bt.astype(np.int64)
    if tf == 'D':
        key = d.ss.astype(np.int64)
    else:
        key = d.ss + ((bt - d.ss) // m) * m
    i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(key) - 1]])
    st = key[i0]
    o = np.round(d.bo[i0], 2); h = np.round(np.maximum.reduceat(d.bh, i0), 2); l = np.round(np.minimum.reduceat(d.bl, i0), 2)
    c = np.round(d.bc[i1], 2)
    tcl = getattr(d, 'TCl', None)
    out = []
    for j in bars:
        t0 = d.Tl[j]; t1 = tcl[j] if tcl is not None else t0 + d.cs
        a = int(np.searchsorted(st, t0)); b = int(np.searchsorted(st, t1))
        for q in range(a, b):
            s_ = int(st[q])
            if tf == 'D':
                te = S.next_17(s_)
            else:
                te = min(s_ + m, S.next_17(s_))
            out.append(dict(o=float(o[q]), h=float(h[q]), l=float(l[q]), c=float(c[q]), ts=s_, te=te, bar=j, t=te * 1000))
    return out


def all_candles(d, kC, kB, ib_bars, wconv='fri'):
    """every timeframe kB..7: list of candles with ts / te (seconds), the chart bar that processes it, 'up' = the next
    timeframe's candle that holds it"""
    cl = {}
    for k in range(kB, kC):
        cl[k] = intrabars(d, TFS[k], ib_bars)
    hi = R.candles(d, kC, wconv)
    tcl = getattr(d, 'TCl', None)
    for k in range(kC, 8):
        lst = []
        for c in hi[k]:
            # a candle still open at the end of the data is kept (bar None = never processed) so that a lower candle
            # waiting for it stays held like in the Pine
            b = c['b']
            te = tcl[b] if tcl is not None else d.Tl[b] + d.cs
            lst.append(dict(o=c['o'], h=c['h'], l=c['l'], c=c['c'], ts=c['id'] if k < 7 else c['id'], te=te,
                            bar=None if c['at'] is None else c['at'][0], t=te * 1000,
                            _up=c.get('up'), _id=c['id'], a=c['a'], b=b))
        cl[k] = lst
    # up links
    for k in range(kB, 7):
        if k + 1 < kC:
            idx = {c['ts']: c for c in cl[k + 1]}
            m = {'1': 60, '5': 300, '15': 900, '60': 3600, '240': 14400}[TFS[k + 1]]
            for c in cl[k]:
                # the next intrabar timeframe's candle that holds it: the last one that opens at or before it in its chart bar
                cand = [u for u in cl[k + 1] if u['bar'] == c['bar'] and u['ts'] <= c['ts']]
                c['up'] = cand[-1] if cand else None
        elif k + 1 == kC:
            byb = {c['a']: c for c in cl[kC]}
            for c in cl[k]:
                c['up'] = byb.get(c['bar'])
        else:
            byid = {}
            for u in cl[k + 1]:
                byid[u['_id']] = u
            for c in cl[k]:
                u = c.get('_up')
                c['up'] = byid.get(u['id']) if u is not None else None
    return cl


# ------------------------------------------------------------------------------------------------ timing
class REng:
    """one timeframe's engine in time: view after each action, the candle held for the check, the queue behind it"""
    def __init__(self, k, cl, st):
        self.k = k; self.cl = cl; self.st = st
        self.view = (0, None, None, None, None)
        self.held = None; self.queue = []
        self.last = -1          # last candle whose break part ran
        self.pre_n = -1         # last candle whose pre part ran
        self.orphan = 0

    def _done(self, i, out):
        self.view = self.st[i]['post']; self.last = i
        c = self.cl[i]
        for e in self.st[i]['ev']:
            out.append((self.k,) + e + (c['te'],))

    def cand(self, i, out):
        if self.held is not None:
            if self.cl[i].get('up') is not self.cl[self.held].get('up'):
                self.orphan += 1
            self.queue.append(i)
            return
        self.pre_n = i
        if self.st[i]['need'] and self.k < 7 and self.cl[i].get('up') is not None:
            self.held = i
            self.view = self.st[i]['pre']
        else:
            self._done(i, out)

    def resolve(self, up, out):
        if self.held is not None and self.cl[self.held].get('up') is up:
            for i in [self.held] + self.queue:
                self.pre_n = i
                self._done(i, out)
            self.held = None; self.queue = []

    @property
    def pend(self):
        return self.held is not None
