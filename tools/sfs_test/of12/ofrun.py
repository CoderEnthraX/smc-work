# ofrun.py - runs OrderFlow_Signals v1.1 (its own Pine, translated by p2p + the m3 bench) bar by bar on real gold candles.
# Test only. Test rewrites below are equivalent in Pine (x[1] of a global ta call -> a helper series; f_tr's var _t[1] = its
# value at the start of the call; math.sum -> a ta site; request.security_lower_tf -> request.sltf).
import sys, os, re, math as _m, datetime
from collections import deque
from zoneinfo import ZoneInfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'm3'))
sys.path.insert(0, os.path.join(HERE, '..', 'ob'))
import bench as B
import p2p as P

NAN = float('nan')
isna = B.isna
SRC = '/home/user/smc-work/OrderFlow_Signals_by_EnthraX_v1.1.txt'

REW = [
    ('float avV = ta.sma(vv, aLen)[1]', 'float avV0 = ta.sma(vv, aLen)\nfloat avV = avV0[1]'),
    ('float avR = ta.sma(rng, aLen)[1]', 'float avR0 = ta.sma(rng, aLen)\nfloat avR = avR0[1]'),
    ('bool nLo = low < ta.lowest(low, exLook)[1]', 'float exLo0 = ta.lowest(low, exLook)\nbool nLo = low < exLo0[1]'),
    ('bool nHi = high > ta.highest(high, exLook)[1]', 'float exHi0 = ta.highest(high, exLook)\nbool nHi = high > exHi0[1]'),
    ('ta.ema(close, hbLen)[1], lookahead = barmerge.lookahead_on)', 'ta.ema(close, hbLen), lookahead = barmerge.lookahead_on, lag = 1)'),
    ('    var int _t = 0\n', '    var int _t = 0\n    int _t0 = _t\n'),
    ('    nz(_t[1])\n', '    nz(_t0)\n'),
    ('math.sum(', 'ta.msum('),
    ('request.security_lower_tf(', 'request.sltf('),
]
SERIES = set(B.P.SERIES) | {'bar_index'}


def rewrite(text, extra=()):
    for a, b in list(REW) + list(extra):
        assert text.count(a) >= 1, ('rewrite not found', a)
        text = text.replace(a, b)
    # top-level names
    top = set()
    for l in text.split('\n'):
        s = P.strip_comment(l)
        if not s or s[0] == ' ': continue
        m = re.match(r'^\[([^\]]*)\]\s*=', s)
        if m:
            top |= {x.strip() for x in m.group(1).split(',')}
            continue
        m = re.match(r'^(?:var\s+|varip\s+)?(?:[A-Za-z_][\w.]*(?:<[^>]*>)?(?:\[\])?\s+)?([A-Za-z_]\w*)\s*=(?!=)', s)
        if m: top.add(m.group(1))
    gh = set()
    out = []
    for l in text.split('\n'):
        def f(c):
            def r(m):
                nm = m.group(1)
                if nm in top and nm not in SERIES:
                    gh.add(nm)
                    return '__gh("%s", %s)' % (nm, m.group(2))
                return m.group(0)
            return re.sub(r'(?<![\w.])([A-Za-z_]\w*)\s*\[\s*([^\[\]]+?)\s*\]', r, c)
        s = P.strip_comment(l)
        out.append(B.code_sub(s, f) if s.strip() else s)
    return '\n'.join(out), gh


class PlotNS:
    style_linebr, style_circles, style_columns, style_line, style_stepline = 'linebr', 'circles', 'columns', 'line', 'step'

    def __init__(s, env): s.env = env

    def __call__(s, v, *a, **kw): s.env.plots.append(('plot', kw.get('title', a[0] if a else ''), B.norm(v)))


class DOW:
    sunday, monday, tuesday, wednesday, thursday, friday, saturday = 1, 2, 3, 4, 5, 6, 7

    def __init__(s, env): s.env = env

    def __call__(s, t, tz=None): return (s.env.loc(int(t), tz).isoweekday() % 7) + 1


def mk_timestamp():
    def ts(*a):
        if len(a) == 1 and isinstance(a[0], str):
            dt = datetime.datetime.fromisoformat(a[0]).replace(tzinfo=ZoneInfo('America/New_York'))
            return int(dt.timestamp() * 1000)
        tz, y, mo, d, h, mi = a[:6]
        sec = a[6] if len(a) > 6 else 0
        z = B.parse_tz(tz)
        dt = datetime.datetime(int(y), int(mo), 1, int(h), int(mi), int(sec), tzinfo=z) + datetime.timedelta(days=int(d) - 1)
        dt = dt.replace(tzinfo=z)
        return int(dt.timestamp() * 1000)
    return ts


JFMT = [('yyyy', '%Y'), ('MMM', '%b'), ('MM', '%m'), ('dd', '%d'), ('HH', '%H'), ('mm', '%M'), ('ss', '%S')]


class OEnv(B.Env):
    def __init__(self, prog, data, ovr, gh, live=False, sym_type='cfd', vol_type='tick'):
        super().__init__(prog, data, ovr, live, True)
        g = self.g
        self.ghn = sorted(gh)
        self.gh = {n: deque(maxlen=700) for n in self.ghn}
        self.secst = {}
        self.secn = 0
        self.rec = []
        g['NAV'] = NAN
        g['__rng'] = g['rng']
        g['__gh'] = self.ghget
        g['plot'] = PlotNS(self)
        disp = B.NS(); disp.all, disp.none, disp.pane, disp.status_line, disp.data_window, disp.price_scale = 255, 0, 1, 4, 2, 8
        g['display'] = disp
        g['barcolor'] = lambda c, *a, **kw: self.plots.append(('bar', B.norm(c)))
        g['format'].volume = 'VOLUME'
        g['str'].upper = lambda s: s.upper()
        g['str'].format_time = self.fmt_time
        g['timestamp'] = mk_timestamp()
        g['dayofweek'] = DOW(self)
        g['input'].time = lambda d, *a, **kw: d
        g['syminfo'].volumetype = vol_type
        g['syminfo'].type = sym_type
        ses = B.NS(); ses.isfirstbar = False; ses.islastbar = False; ses.ismarket = True
        g['session'] = ses
        self.ses = ses
        req = B.NS()
        req.footprint = lambda *a, **kw: NAN
        req.sltf = self.sltf
        g['request'] = req
        for nm in ('atr', 'rsi', 'cum', 'msum', 'lowest', 'highest', 'vwap', 'ema'):
            g['__ta_' + nm] = getattr(self, 'ta_' + nm)
        # every 'None' the translator wrote for na -> NaN (Pine na arithmetic / comparisons)
        for it in prog.items:
            if not it[5:]:
                pass
        g['request_security'] = self.rsec

    # ---- global history (value at the end of each bar)
    def ghget(self, nm, j):
        j = int(j)
        if j == 0: return self.g[nm]
        h = self.gh[nm]
        if j > len(h):
            v = self.g.get(nm)
            return False if isinstance(v, bool) else NAN
        return h[-j]

    def fmt_time(self, t, f, tz=None):
        dt = self.loc(int(t), tz)
        for a, b in JFMT: f = f.replace(a, b)
        return dt.strftime(f)

    # ---- lower timeframe arrays (1m base candles inside this chart candle)
    def sltf(self, sym, tf, vals):
        d = self.data
        t0 = d.Tl[self.i]
        a = int(np.searchsorted(d.bt, t0)); b = int(np.searchsorted(d.bt, t0 + d.cs))
        P_ = B.PArr
        return (P_(np.round(d.bo[a:b], 2).tolist()), P_(np.round(d.bh[a:b], 2).tolist()), P_(np.round(d.bl[a:b], 2).tolist()),
                P_(np.round(d.bc[a:b], 2).tolist()), P_(d.bv[a:b].tolist()))

    # ---- request.security: chart tf = this candle; higher tf = the expression run candle by candle on that tf
    def rsec(self, sym, tf, fn, lookahead=None, gaps=None, lag=0):
        d = self.data
        if tf in ('', None) or tf == B.d_period(d):
            return fn()
        key = (fn.__code__, tf)
        st = self.secst.get(key)
        if st is None:
            self.secn += 1
            st = self.secst[key] = {'res': [], 'mk': 'sec%d' % self.secn}
        r = d.tfdata(tf)
        k = r['k'][self.i]
        res = st['res']
        while len(res) <= k:
            res.append(self.eval_htf(fn, r, len(res), st['mk']))
        j = k - lag
        return res[j] if j >= 0 else NAN

    def eval_htf(self, fn, r, q, mk):
        g = self.g
        save = (self.i, g['H'], g['S_open'], g['S_high'], g['S_low'], g['S_close'], g['S_volume'], g['bar_index'])
        self.i = q
        self.stk.append(mk)
        cols = {'open': r['o'], 'high': r['h'], 'low': r['l'], 'close': r['c'], 'volume': r['v'], 'time': r['t']}

        def hh(s, j):
            p = q - int(j)
            return NAN if p < 0 else cols[s][p]
        g['H'] = hh
        g['S_open'], g['S_high'], g['S_low'], g['S_close'], g['S_volume'] = r['o'][q], r['h'][q], r['l'][q], r['c'][q], r['v'][q]
        g['bar_index'] = q
        try:
            return fn()
        finally:
            self.stk.pop()
            self.i, g['H'], g['S_open'], g['S_high'], g['S_low'], g['S_close'], g['S_volume'], g['bar_index'] = save

    # ---- ta builtins missing from the bench
    def _rma(self, s, x, n, alpha=None):
        if alpha is None: alpha = 1.0 / n
        if s['new']:
            s['prev'] = s.get('cur', NAN)
            s.setdefault('xs', deque(maxlen=n)).append(x)
        else:
            s['xs'][-1] = x
        prev = s['prev']
        if isna(prev):
            xs = s['xs']
            cur = NAN if (len(xs) < n or any(isna(v) for v in xs)) else sum(xs) / n
        else:
            cur = NAN if isna(x) else alpha * x + (1 - alpha) * prev
        s['cur'] = cur
        return cur

    def ta_atr(self, site, n):
        s = self.tas(site)
        g = self.g
        h, l = g['S_high'], g['S_low']
        pc = g['H']('close', 1)
        tr = h - l if isna(pc) else max(h - l, abs(h - pc), abs(l - pc))
        return self._rma(s, tr, n)

    def ta_ema(self, site, x, n):
        return self._rma(self.tas(site), x, n, 2.0 / (n + 1))

    def ta_rsi(self, site, x, n):
        s = self.tas(site)
        if s['new']: s['px'] = s.get('cx', NAN)
        s['cx'] = x
        ch = NAN if (isna(s['px']) or isna(x)) else x - s['px']
        up = NAN if isna(ch) else max(ch, 0.0)
        dn = NAN if isna(ch) else -min(ch, 0.0)
        su = s.setdefault('su', {}); sd = s.setdefault('sd', {})
        su['new'] = sd['new'] = s['new']
        ru = self._rma(su, up, n); rd = self._rma(sd, dn, n)
        if isna(ru) or isna(rd): return NAN
        return 100.0 if rd == 0 else (0.0 if ru == 0 else 100.0 - 100.0 / (1.0 + ru / rd))

    def ta_cum(self, site, x):
        s = self.tas(site)
        if s['new']: s['base'] = s.get('tot', 0.0)
        s['tot'] = s['base'] + (0.0 if isna(x) else x)
        return s['tot']

    def ta_msum(self, site, x, n):
        s = self.tas(site); h = self.push(s, x, 700)
        if len(h) < n: return NAN
        w = h[-n:]
        return NAN if any(isna(v) for v in w) else sum(w)

    def ta_lowest(self, site, x, n):
        s = self.tas(site); h = self.push(s, x, 700)
        if len(h) < n: return NAN
        w = h[-n:]
        return NAN if any(isna(v) for v in w) else min(w)

    def ta_highest(self, site, x, n):
        s = self.tas(site); h = self.push(s, x, 700)
        if len(h) < n: return NAN
        w = h[-n:]
        return NAN if any(isna(v) for v in w) else max(w)

    def ta_vwap(self, site, src, anchor, mult=None):
        s = self.tas(site)
        v = self.g['S_volume']
        if s['new']: s['b'] = s.get('c')
        base = s['b']
        if anchor or base is None: base = (0.0, 0.0, 0.0)
        sv, spv, spv2 = base
        if not isna(v) and not isna(src):
            sv += v; spv += src * v; spv2 += src * src * v
        s['c'] = (sv, spv, spv2)
        vw = spv / sv if sv > 0 else NAN
        if mult is None: return vw
        if sv <= 0: return (NAN, NAN, NAN)
        sd = _m.sqrt(max(spv2 / sv - vw * vw, 0.0))
        return (vw, vw + mult * sd, vw - mult * sd)

    # ---- one bar
    def setbar(self, i, n):
        super().setbar(i, n)
        d = self.data
        self.g['time_close'] = d.TMl[i] + d.cs * 1000
        self.ses.isfirstbar = i == 0 or d.css[i] != d.css[i - 1]

    def step(self, i, n):
        super().step(i, n)
        g = self.g
        for nm in self.ghn:
            self.gh[nm].append(g.get(nm))


def make(cs, n0, n, ovr=None, extra=(), src=SRC, live=False, **kw):
    text, gh = rewrite(open(src, encoding='utf-8').read(), extra)
    tmp = os.path.join(HERE, '_run_src.txt')
    open(tmp, 'w', encoding='utf-8').write(text)
    prog = B.Prog(tmp, 'OF')
    for it in prog.items:
        it[2] = re.sub(r'(?<![\w.])None(?![\w])', 'NAV', it[2])
        it[2] = re.sub(r'(?<![\w.])in rng \(|(?<![\w.])in rng\(', 'in __rng(', it[2])
        it[4] = compile(it[2], 'OF:%s' % (it[3] or '')[:40], 'exec')
    d = B.Data(cs, n0, n)
    env = OEnv(prog, d, ovr or {}, gh, live, **kw)
    return env, d


def find_index(cs, date):
    z = np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz')
    t = z['t'].astype(np.int64)
    ts = int(datetime.datetime.fromisoformat(date).replace(tzinfo=datetime.timezone.utc).timestamp())
    if cs > 60:
        key = t // cs
        i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]]))
        return int(np.searchsorted(key[i0] * cs, ts))
    return int(np.searchsorted(t, ts))


if __name__ == '__main__':
    import time as _tm
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    n0 = find_index(cs, date)
    env, d = make(cs, n0, n)
    t0 = _tm.time()
    for i in range(n):
        env.step(i, n)
    g = env.g
    print('bars', n, 'secs %.1f' % (_tm.time() - t0))
    print({k: env.reg.nlive[k] for k in ('line', 'label', 'box')}, {k: len(env.reg.objs[k]) for k in ('line', 'label', 'box', 'table')})
