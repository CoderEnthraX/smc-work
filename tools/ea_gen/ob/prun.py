# prun.py - runs the strategy's OWN Pine code (translated by p2p, a copy of tools/ea/pine2py with single quotes) on real bars:
# the structure engine + the leg hooks + the order block strategy, with a TradingView-style broker emulator for strategy.*.
# Logs, every bar: the structure breaks handed to f_lgSet, the OBs waiting, the orders live, the fills / exits, the TP counters.
import sys, os, re, math as _m, datetime
from zoneinfo import ZoneInfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, '/home/user/smc-work/tools/ea')
import p2p as P
import pinerun as PR

STRAT = os.environ.get('STRAT', '/home/user/smc-work/SMC_OB_FVG_Strategy_v1.0.txt')


# ---------------------------------------------------------------- bars
def load_bars(tf, n0, n):
    z = np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz')
    t = z['t'].astype(np.int64)
    o, h, l, c = (z[k].astype(np.float64) / 100.0 for k in ('o', 'h', 'l', 'c'))
    if tf > 60:
        key = t // tf
        i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(t) - 1]])
        t, o, h, l, c = key[i0] * tf, o[i0], np.maximum.reduceat(h, i0), np.minimum.reduceat(l, i0), c[i1]
    s = slice(n0, n0 + n)
    return [int(x) for x in t[s]], o[s].round(2).tolist(), h[s].round(2).tolist(), l[s].round(2).tolist(), c[s].round(2).tolist()


TFSEC = {'1': 60, '5': 300, '15': 900, '60': 3600, '240': 14400, 'D': 86400, '1D': 86400, 'W': 604800, '1W': 604800, 'M': 2592000, '1M': 2592000}


def htf_end(t, tf):
    """close time (s) of the higher-timeframe candle containing a candle that opens at t (UTC-aligned intraday candles)"""
    s = TFSEC[tf]
    if s >= 86400:   # daily+ candles: New York 17:00 session (not used by the tests below)
        raise ValueError('daily candles not emulated')
    return (t // s + 1) * s


# ---------------------------------------------------------------- broker emulator (TradingView rules: limit / stop fill at the level,
# at the open when the open is already beyond it; inside a candle: open, the nearer of high / low, the other, close)
class Trade:
    def __init__(self, eid, d, q, px, bar):
        self.eid, self.d, self.q, self.px, self.bar = eid, d, q, px, bar
        self.xid = None; self.xpx = None; self.xbar = None


class Broker:
    def __init__(self, comm):
        self.entries = {}     # id -> [d, q, limit, msg]
        self.exits = {}       # id -> [from, stop, limit, msg]
        self.open = []        # Trade
        self.closed = []
        self.comm = comm
        self.events = []
        self.cap = 10000.0

    # strategy.* calls
    def entry(self, id, d, qty=None, limit=None, alert_message=None, comment=None):
        assert limit is not None and qty is not None and qty > 0, (id, qty, limit)
        self.entries[id] = [d, qty, limit, alert_message]
        self.events.append(('E', id, d, round(qty, 6), limit))

    def exit(self, id, from_entry, stop=None, limit=None, alert_message=None):
        self.exits[id] = [from_entry, stop, limit, alert_message]
        self.events.append(('X', id, from_entry, stop, limit))

    def cancel(self, id):
        if id in self.entries:
            del self.entries[id]; self.events.append(('C', id))
        if id in self.exits:
            del self.exits[id]; self.events.append(('CX', id))

    def pos(self):
        return sum(t.d * t.q for t in self.open)

    def equity(self, close):
        return self.cap + sum(t.pnl for t in self.closed) + sum(t.d * (close - t.px) * t.q for t in self.open)

    # one candle
    def bar(self, i, o, h, l, c):
        fills = []
        hf = (h - o) < (o - l)
        pts = [o, h if hf else l, l if hf else h, c]

        def try_exits(price_from, price_to, at_open):
            """exits of the open trades crossed between price_from and price_to (in order of encounter)"""
            ev = []
            for t in list(self.open):
                for xid, (fe, st, lm, msg) in self.exits.items():
                    if fe != t.eid: continue
                    for lvl, kind in ((st, 'stop'), (lm, 'limit')):
                        if lvl is None: continue
                        # long: stop below (hit when price falls to it), limit above; short mirrored
                        down = (t.d == 1 and kind == 'stop') or (t.d == -1 and kind == 'limit')
                        if at_open:
                            hit = (price_to <= lvl) if down else (price_to >= lvl)
                            px = price_to
                        else:
                            hit = (price_to <= lvl <= price_from) if down else (price_from <= lvl <= price_to)
                            px = lvl
                        if hit:
                            ev.append((abs(lvl - price_from) if not at_open else 0.0, t, xid, px))
            return ev

        def seg(a, b, at_open=False):
            # collect entry fills and exits on the move a -> b; process in order of encounter
            while True:
                cands = []
                for eid, (d, q, lm, msg) in self.entries.items():
                    if at_open:
                        hit = (b <= lm) if d == 1 else (b >= lm)
                        px = b
                    else:
                        hit = (b <= lm <= a) if d == 1 else (a <= lm <= b)
                        px = lm
                    if hit:
                        cands.append((0.0 if at_open else abs(lm - a), 0, eid, px))
                for dist, t, xid, px in try_exits(a, b, at_open):
                    cands.append((dist, 1, (t, xid), px))
                if not cands:
                    return
                cands.sort(key=lambda x: (x[0], x[1]))
                dist, kind, ref, px = cands[0]
                if kind == 0:
                    d, q, lm, msg = self.entries.pop(ref)
                    t = Trade(ref, d, q, px, i)
                    self.open.append(t)
                    fills.append(('F', ref, px))
                else:
                    t, xid = ref
                    self.open.remove(t)
                    t.xid, t.xpx, t.xbar = xid, px, i
                    t.pnl = t.d * (px - t.px) * t.q - 2 * self.comm * t.q
                    self.closed.append(t)
                    self.exits.pop(xid, None)
                    fills.append(('Q', t.eid, xid, px))
                # an exit / fill can make a new event at the same spot (a fill whose stop is on the rest of the move)
                if not at_open:
                    a = px
        # the open first (gaps), then the three moves
        prev = getattr(self, 'lastc', o)
        seg(prev, o, at_open=True)
        for k in range(3):
            seg(pts[k], pts[k + 1])
        self.lastc = c
        return fills


class IntM(int):
    """an int (strategy.opentrades / closedtrades count) with the Pine accessor functions"""
    def __new__(cls, n, lst):
        x = int.__new__(cls, n); x.lst = lst; return x
    def entry_id(self, i): return self.lst[i].eid
    def exit_id(self, i): return self.lst[i].xid
    def size(self, i): return self.lst[i].d * self.lst[i].q
    def entry_price(self, i): return self.lst[i].px
    def entry_bar_index(self, i): return self.lst[i].bar


class IntC(int):
    """time_close: a value and a function time_close(tf)"""
    def __new__(cls, v, t0):
        x = int.__new__(cls, v); x.t0 = t0; return x
    def __call__(self, tf):
        return htf_end(self.t0, tf) * 1000


class NS: pass


def make_env(cs, overrides, broker):
    g = PR.mk_env({})

    class Color:
        def __getattr__(self, n): return (n, 0)
        def __call__(self, x): return x
        def new(self, c, t): return (c[0] if isinstance(c, tuple) else c, t)
    g['color'] = Color()
    inp = NS()
    for k in ('bool', 'int', 'float', 'string', 'color', 'session', 'timeframe'):
        setattr(inp, k, lambda d, *a, **kw: d)
    inp.source = lambda d, *a, **kw: d
    g['input'] = inp
    m = g['math']
    m.floor = lambda x: None if x is None else int(_m.floor(x))
    m.ceil = lambda x: None if x is None else int(_m.ceil(x))
    m.round = lambda x: None if x is None else int(_m.floor(x + 0.5))
    m.round_to_mintick = lambda x: None if x is None else round(round(x / 0.01) * 0.01, 2)
    m.pow = lambda a, b: a ** b
    st = g['str']
    def tostring(v, fmt=None):
        if fmt == 'MINTICK': return '%.2f' % v
        if fmt == '#.##': return ('%.2f' % v).rstrip('0').rstrip('.')
        if fmt == '#.#': return ('%.1f' % v).rstrip('0').rstrip('.')
        if fmt == '#.########': return ('%.8f' % v).rstrip('0').rstrip('.')
        if isinstance(v, bool): return 'true' if v else 'false'
        if isinstance(v, int): return str(v)
        return repr(v)
    st.tostring = tostring
    st.substring = lambda s, a, b=None: s[a:b]
    st.length = len
    st.startswith = lambda s, p: s.startswith(p)
    st.contains = lambda s, p: p in s
    st.tonumber = lambda s: (float(s) if re.match(r'^\s*-?\d+(\.\d*)?\s*$', s) else None)
    st.pos = lambda s, p: (s.find(p) if p in s else None)
    fmt = NS(); fmt.mintick = 'MINTICK'
    g['format'] = fmt
    g['nz'] = lambda x, y=0: y if (x is None or x != x) else x
    g['na'] = lambda x: x is None or (isinstance(x, float) and x != x)
    g['array'].from_ = lambda *a: list(a)
    g['array'].remove = lambda a, i: a.pop(i)
    g['array'].new_int = lambda n=0, v=None: [v] * n
    g['array'].new_float = lambda n=0, v=None: [v] * n
    sym = NS(); sym.ticker = 'XAUUSD'; sym.tickerid = 'OANDA:XAUUSD'; sym.pointvalue = 1.0; sym.mintick = 0.01; sym.type = 'cfd'
    sym.currency = 'USD'; sym.basecurrency = 'XAU'; sym.timezone = 'America/New_York'
    g['syminfo'] = sym
    tfm = NS(); tfm.period = {60: '1', 300: '5', 900: '15'}[cs]; tfm.in_seconds = lambda tf=None: TFSEC[tf] if tf else cs
    g['timeframe'] = tfm
    tz = {}
    def loc(t, z):
        if z not in tz: tz[z] = ZoneInfo(z)
        return datetime.datetime.fromtimestamp(t / 1000.0, tz[z])
    g['hour'] = lambda t, z: loc(t, z).hour
    g['minute'] = lambda t, z: loc(t, z).minute
    box = NS()
    class Box:
        def __init__(self, *a, **kw): self.a = a; self.kw = kw; self.dead = False
    box.new = lambda *a, **kw: Box(*a, **kw)
    def bdel(b):
        if b is not None: b.dead = True
    box.delete = bdel
    box.set_right = lambda b, x: None
    box.set_extend = lambda b, e: None
    g['box'] = box
    g['extend'].right, g['extend'].none = 'right', 'none'
    S = NS()
    S.long, S.short = 1, -1
    S.entry, S.exit, S.cancel = broker.entry, broker.exit, broker.cancel
    g['strategy'] = S
    g['broker'] = broker
    return g


def prep(text):
    # translator gaps: hex colours -> strings
    return re.sub(r'#([0-9a-fA-F]{6,8})\b', r'"#\1"', text)


def fix(src):
    # 'from' is a Python keyword
    return src.replace('array.from (', 'array.from_ (')


def build(g, overrides):
    text = prep(open(STRAT).read())
    L = text.split('\n')
    items = P.split_items(text, 1, len(L))
    # inputs first (their defaults), then the overrides
    defs, init, per = [], [], []
    classes = []
    methods = set()
    for it in items:
        mm = re.match(r'^method\s+(\w+)\s*\(', it[0][1])
        if mm: methods.add(mm.group(1))
    # which per-candle statements run: everything up to the end of the structure engine, the session strings, the strategy part
    eng_end = [n for n, it in enumerate(items) if it[0][1].startswith('float _cs = timeframe.in_seconds')][0]
    tail0 = [n for n, it in enumerate(items) if it[0][1] == 'type OB'][0]
    keep_mid = ('string _tzA', 'string _tzL', 'string _tzN', 'string _tzC', 'string _sesA', 'string _sesL', 'string _sesN', 'string _sesC')
    skip_tail = ('var table obTbl', 'if taOn and bar_index == last_bar_index')
    for n, it in enumerate(items):
        f = it[0][1]
        if f.startswith(('strategy(', '//')): continue
        is_def = f.startswith('type ') or re.match(r'^(method\s+)?[A-Za-z_]\w*\s*\(.*\)\s*=>', f)
        if not is_def:
            if eng_end <= n < tail0 and not f.startswith(keep_mid) and 'input.' not in f and not re.match(r'^g\w*\s*=\s*"', f): continue
            if n >= tail0 and f.startswith(skip_tail): continue
        if f.startswith('f_tfPack('): continue
        try:
            py = P.translate(it, classes)
        except Exception as e:
            if is_def: continue
            raise
        src = fix('\n'.join(py))
        for mn in methods:
            src = re.sub(r'([A-Za-z_][\w.]*)\.%s \(\s*\)' % mn, r'%s(\1)' % mn, src)
            src = re.sub(r'([A-Za-z_][\w.]*)\.%s \(' % mn, r'%s(\1, ' % mn, src)
        if is_def: defs.append(src)
        elif f.startswith('var ') or 'input.' in f or re.match(r'^g\w*\s*=\s*"', f): init.append((f, src))
        else: per.append(src)
    for d in defs:
        exec(compile(d, STRAT, 'exec'), g)
    return init, compile('\n'.join(per), STRAT, 'exec')


def run(cs, n0, n, overrides, comm=0.13, log_every=False):
    T, O, H, Lw, C = load_bars(cs, n0, n)
    broker = Broker(comm)
    g = make_env(cs, overrides, broker)
    init, code = build(g, overrides)
    PR.Obj.reg = []
    # the first candle's values for the 'var' initialisers
    def setbar(i):
        g['bar_index'] = i
        g['last_bar_index'] = n - 1
        g['time'] = T[i] * 1000
        g['time_close'] = IntC((T[i] + cs) * 1000, T[i])
        g['S_open'], g['S_high'], g['S_low'], g['S_close'] = O[i], H[i], Lw[i], C[i]
        g['H'] = lambda s, j, i=i: float('nan') if i - j < 0 else {'open': O, 'high': H, 'low': Lw, 'close': C}[s][i - j]
    setbar(0)
    sA = g['strategy']
    sA.opentrades = IntM(0, []); sA.closedtrades = IntM(0, []); sA.position_size = 0; sA.equity = 10000.0
    for f, src in init:
        name = re.sub(r'^(var\s+)?(\S+\s+)?', '', f).split('=')[0].strip() if not f.startswith('var ') else None
        exec(compile(src, STRAT, 'exec'), g)
        # overrides go in right after the input they replace
        for k, v in overrides.items():
            if k in g and re.match(r'^%s\s*=\s*input\.' % re.escape(k), f): g[k] = v
    calls = []
    orig = g['f_lgSet']
    def logged(k, d, sb, sp, lvl, strong):
        calls.append((g['bar_index'], k, d, sb, sp, lvl, strong))
        return orig(k, d, sb, sp, lvl, strong)
    g['f_lgSet'] = logged
    log = []
    for i in range(n):
        fills = broker.bar(i, O[i], H[i], Lw[i], C[i])
        sA.opentrades = IntM(len(broker.open), broker.open)
        sA.closedtrades = IntM(len(broker.closed), broker.closed)
        sA.position_size = broker.pos()
        sA.equity = broker.equity(C[i])
        setbar(i)
        broker.events = []
        exec(code, g)
        ev = broker.events
        obA = [(o.uid, o.d, o.b1, o.top, o.bot, o.ent, o.sl, o.plc, o.small) for o in g['obA']]
        obT = [(o.uid, o.fb, o.live, o.be, round(o.vMax, 6), o.vEnd) for o in g['obT']]
        lg = [(x.d, x.s, x.k, x.o, x.p, round(x.x, 6), x.l) for x in g['lgC']] + [(x.d, x.s, x.k, x.t, x.p, round(x.x, 6), x.l) for x in g['lgN']]
        log.append(dict(fills=fills, ev=ev, obA=obA, obT=obT, lg=lg, taR=list(g['taR']), taF=list(g['taF']), obG=list(g['obG'])))
    return dict(T=T, O=O, H=H, L=Lw, C=C, calls=calls, log=log, closed=[(t.eid, t.bar, t.px, t.xid, t.xbar, t.xpx, t.q) for t in broker.closed],
                open=[(t.eid, t.bar, t.px, t.q) for t in broker.open], g=g)


if __name__ == '__main__':
    import time
    t0 = time.time()
    r = run(300, 0, int(sys.argv[1]) if len(sys.argv) > 1 else 3000, {})
    last = r['log'][-1]
    print('bars', len(r['log']), 'breaks', len(r['calls']), 'closed trades', len(r['closed']), 'open', len(r['open']), 'taR', last['taR'], 'taF', last['taF'], 'obG', last['obG'], '%.0fs' % (time.time() - t0))
