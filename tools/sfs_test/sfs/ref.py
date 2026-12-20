# ref.py - an independent reference for the strategy's candles + structure + sweep check (test only):
#  1. candles of every timeframe from the chart bars by bucket (numpy groupby), with the chart bar (and step) where each one
#     is complete: its last bar when that bar closes at the bucket end (or the session's last bar, 1m..1D), else the next bar;
#  2. the structure of each timeframe = the SMC file (fix 4, its own Pine) run on those candles as its chart, with the
#     sweep check as an ORACLE: the break condition also asks the next timeframe candle's close (known in advance);
#  3. a separate timing model: a candle whose break needs the check waits until its next-timeframe candle is complete,
#     the candles completed meanwhile wait behind it. Gives, per chart bar, what each engine shows and the events it emits.
import sys, os, re, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfsrun as S
import bench as B

SMC = '/home/user/smc-work/SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.0.txt'
TFS = S.TFS
INIT_VIEW = (0, None, None, 'nan', 'nan')
SLF = ('x1', 'price', 'sid', 'born', 'swpP', 'swpB', 'refP', 'idmP', 'idmB', 'idmHit', 'swpT')


def nn(v):
    return 'nan' if B.isna(v) else B.norm(v)


def slv(o):
    return None if B.isna(o) else tuple(nn(getattr(o, f)) for f in SLF)


def safe_sec(env):
    """request.security past the end of the 1m base (display values only) = na instead of an error"""
    orig = env.rsec
    NAN = float('nan')

    def safe(sym, tf, fn, lookahead=None, gaps=None):
        try:
            return orig(sym, tf, fn, lookahead, gaps)
        except IndexError:
            g = env.g
            save = (g['H'], g['S_open'], g['S_high'], g['S_low'], g['S_close'])
            g['H'] = lambda s, j: NAN
            g['S_open'] = g['S_high'] = g['S_low'] = g['S_close'] = NAN
            try:
                return fn()
            finally:
                g['H'], g['S_open'], g['S_high'], g['S_low'], g['S_close'] = save
    env.g['request_security'] = safe


# ------------------------------------------------------------------------------------------------ 1. candles
class Bk:
    """the bucket rule of the bench (TradingView's time(tf) / time_close(tf) emulation), without the strategy"""
    def __init__(self, d, wconv):
        self.data = d; self.wconv = wconv; self._tcache = {}
    bucket = S.SEnv.bucket
    cbar_close = S.SEnv.cbar_close


def candles(d, kS, wconv='fri'):
    n = len(d.Tl)
    bk = Bk(d, wconv)
    tc = getattr(d, 'TCl', None)
    tcl = list(tc) if tc is not None else [t + d.cs for t in d.Tl]
    islast = [tcl[j] == S.next_17(d.Tl[j]) for j in range(n)]
    out = {}
    for k in range(kS, 8):
        tf = TFS[k]
        ids = np.array([bk.bucket(tf, j)[0] for j in range(n)], dtype=np.int64)
        ends = [bk.bucket(tf, j)[1] for j in range(n)]
        brk = np.flatnonzero(np.concatenate([[True], ids[1:] != ids[:-1]]))
        last = np.concatenate([brk[1:] - 1, [n - 1]])
        O = np.array(d.Ol); H = np.array(d.Hl); L = np.array(d.Ll); C = np.array(d.Cl)
        hi = np.maximum.reduceat(H, brk); lo = np.minimum.reduceat(L, brk)
        cl = []
        for q, (a, b) in enumerate(zip(brk, last)):
            a = int(a); b = int(b)
            if tcl[b] >= ends[b] or (k <= 5 and islast[b]):
                at = (b, 3)
            elif b + 1 < n:
                at = (b + 1, 1)
            else:
                at = None          # still open at the end of the data
            cl.append(dict(id=int(ids[a]), a=a, b=b, o=O[a], h=float(hi[q]), l=float(lo[q]), c=C[b], t=tcl[b] * 1000, at=at))
        out[k] = cl
    # the next timeframe candle of each candle: the bucket of its LAST chart bar
    for k in range(kS, 7):
        up = out[k + 1]
        by = {}
        for u in up:
            for j in range(u['a'], u['b'] + 1): by[j] = u
        for c in out[k]:
            c['up'] = by[c['b']]
    return out


# ------------------------------------------------------------------------------------------------ 2. structure (SMC + oracle)
REW = [
    ("        if (d == 1 ? close > s.price : close < s.price) and (td == -d or not altMode or s.idmHit or na(s.idmP))\n",
     "        if (d == 1 ? close > s.price : close < s.price) and (td == -d or not altMode or s.idmHit or na(s.idmP)) and __conf(d, s.price, td == -d)\n"),
    ("                if altMode and not s.idmHit and not na(s.idmP) and (d == 1 ? close > s.price : close < s.price) and not na(s.swpP)\n",
     "                if altMode and td != -d and not s.idmHit and not na(s.idmP) and (d == 1 ? close > s.price : close < s.price) and not na(s.swpP)\n"),
    ("""            [rp, rb] = f_retExt(src, d == -1, true)
            if not na(rp)
                o.drop()
                o := mkSLine(rp, rb, d == 1 ? 3 : 2, drawOk)
                o.armIdm()
""", """            [rp, rb] = f_retExt(src, d == -1, true)
            if not na(rp)
                o.drop()
                o := mkSLine(rp, rb, d == 1 ? 3 : 2, drawOk)
                o.armIdm()
            __mark(s, o, isCho, d, rp)
"""),
    ("    f_idmChk(ceilS, 1)\n    f_idmChk(florS, -1)\n", "    f_idmChk(ceilS, 1)\n    f_idmChk(florS, -1)\n    __snap()\n"),
]


class CData(B.Data):
    def __init__(self, base, cl, cs):
        self.__dict__.update({k: v for k, v in base.__dict__.items()})
        self.htf = {}
        t = np.array([x['t'] // 1000 for x in cl], dtype=np.int64)
        o = np.array([x['o'] for x in cl]); h = np.array([x['h'] for x in cl]); l = np.array([x['l'] for x in cl]); c = np.array([x['c'] for x in cl])
        self.T = t; self.O = o; self.H = h; self.L = l; self.C = c; self.V = np.ones(len(t)); self.cs = cs
        self.css, self.cd17, self.coff = B.session_starts(self.T)
        self.Tl = self.T.tolist(); self.Ol = o.tolist(); self.Hl = h.tolist(); self.Ll = l.tolist(); self.Cl = c.tolist()
        self.Vl = self.V.tolist(); self.HLl = ((h + l + 2 * c) / 4).tolist(); self.H2l = ((h + l) / 2).tolist()
        self.H3l = ((h + l + c) / 3).tolist(); self.O4l = ((o + h + l + c) / 4).tolist(); self.TMl = [int(x) * 1000 for x in self.Tl]


_PROG = {}


def smc_prog():
    if 'p' not in _PROG:
        text = open(SMC, encoding='utf-8').read()
        for a, b in REW:
            assert text.count(a) == 1, ('SMC rewrite not found', a[:60])
            text = text.replace(a, b)
        tmp = os.path.join(HERE, '_smc_ref_%d.txt' % os.getpid())
        open(tmp, 'w', encoding='utf-8').write(text)
        _PROG['p'] = B.Prog(tmp, 'REF')
        os.remove(tmp)
    return _PROG['p']


def structure(base, cl, k, flags, ovr):
    """per candle: pre view, post view, events [(d, kind, strong)], need"""
    chkC, chkB = flags
    cs = {0: 60, 1: 300, 2: 900, 3: 3600}.get(k, 14400)
    d = CData(base, cl, cs)
    env = B.Env(smc_prog(), d, ovr, False, True)
    safe_sec(env)
    g = env.g
    cur = {}

    def conf(dd, price, isCho):
        on = (chkC if isCho else chkB) and k < 7
        if not on: return True
        cur['need'] = True
        u = cl[cur['i']].get('up')
        return (u['c'] - price) * dd > 0

    def mark(s, o, isCho, dd, rp):
        if not B.isna(rp):
            o.sgx = (not isCho) and bool(s.idmHit)
        cur['ev'].append((dd, 2 if isCho else 1, bool(isCho and getattr(s, 'sgx', False))))

    def snap():
        cur['pre'] = (g['trendDir'], slv(g['ceilS']), slv(g['florS']), nn(g['mRunHi']), nn(g['mRunLo']))
    g['__conf'] = conf; g['__mark'] = mark; g['__snap'] = snap
    out = []
    n = len(cl)
    for i in range(n):
        cur.clear(); cur['i'] = i; cur['ev'] = []; cur['need'] = False
        env.step(i, n)
        post = (g['trendDir'], slv(g['ceilS']), slv(g['florS']), nn(g['mRunHi']), nn(g['mRunLo']))
        # events in the strategy's order: up first, then down
        ev = sorted(cur['ev'], key=lambda x: -x[0])
        out.append(dict(pre=cur['pre'], post=post, ev=ev, need=cur['need']))
    return out


# ------------------------------------------------------------------------------------------------ 3. timing
def timeline(cl, st, nbar, k):
    """per chart bar: (view, pend) after the engines ran, and the events emitted [(d, kind, strong, candle time)]"""
    acts = []
    for i, c in enumerate(cl):
        if c['at'] is not None: acts.append((c['at'][0], c['at'][1], 0, i))
    if k < 7:
        ups = {}
        for c in cl:
            u = c.get('up')
            if u is not None and u['at'] is not None: ups[u['id']] = u
        for uid, u in ups.items():
            acts.append((u['at'][0], 2 if u['at'][1] == 1 else 4, 1, uid))
    acts.sort()
    view = [None] * nbar; pend = [False] * nbar; evs = [[] for _ in range(nbar)]
    held = None; queue = []; last = None
    ai = 0
    cur_view = None
    for j in range(nbar):
        while ai < len(acts) and acts[ai][0] == j:
            bar, step, kind, ref = acts[ai]; ai += 1
            if kind == 0:
                i = ref
                if held is not None:
                    queue.append(i)
                else:
                    c = cl[i]
                    if st[i]['need'] and k < 7:
                        held = i; cur_view = st[i]['pre']
                    else:
                        cur_view = st[i]['post']
                        evs[j] += [e + (c['t'],) for e in st[i]['ev']]
            else:
                if held is not None and cl[held]['up']['id'] == ref:
                    for i in [held] + queue:
                        cur_view = st[i]['post']
                        evs[j] += [e + (cl[i]['t'],) for e in st[i]['ev']]
                    held = None; queue = []
        view[j] = cur_view; pend[j] = held is not None
    return view, pend, evs
