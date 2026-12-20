# sfsrun.py - runs SMC_Fractal_Strategy_by_EnthraX_v1.0 (its OWN Pine, translated by p2p + the m3 bench) bar by bar on real
# gold candles, with a TradingView-style broker emulator for strategy.*. Test only.
# Higher timeframe times: time(tf) = the session-aligned bucket start (D from 17:00 New York, W from Sunday 17:00, M by
# trading date); time_close(tf) = that candle's end; WCONV 'fri' = a week / month ends at its last session's 17:00 close,
# 'next' = at the next week / month start (the strategy then sees the candle end one chart candle late).
import sys, os, re, math as _m, datetime
from collections import deque
from zoneinfo import ZoneInfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'of12'))
sys.path.insert(0, os.path.join(HERE, '..', 'm3'))
sys.path.insert(0, os.path.join(HERE, '..', 'ob'))
import bench as B
import ofrun as O

SRC = os.environ.get('SFS', '/home/user/smc-work/SMC_Fractal_Strategy_by_EnthraX_v1.0.txt')
NAN = float('nan')
isna = B.isna
NYZ = ZoneInfo('America/New_York')
TFS = ('1', '5', '15', '60', '240', 'D', 'W', 'M')
TFM = {'1': 60, '5': 300, '15': 900, '60': 3600, '240': 14400}


# ------------------------------------------------------------------------------------------------ broker emulator
class Trade:
    __slots__ = ('eid', 'd', 'q', 'px', 'bar', 'xid', 'xpx', 'xbar', 'pnl', 'cmt')

    def __init__(self, eid, d, q, px, bar):
        self.eid, self.d, self.q, self.px, self.bar = eid, d, q, px, bar
        self.xid = None; self.xpx = None; self.xbar = None; self.pnl = None; self.cmt = None


class Broker:
    """TradingView rules: market orders fill at the next open; limit / stop at the level, at the open when the open is already
    beyond it; inside a candle the path is open -> the nearer of high / low -> the other -> close (a tie = low first)"""

    def __init__(self, comm=0.13, cap=10000.0, pyramiding=20):
        self.entries = {}     # id -> [d, q, limit or None, msg, seq]
        self.exits = {}       # id -> [from, stop, limit, msg, cl, cp]
        self.closes = []      # [(entry id, comment, msg)]
        self.open = []
        self.closed = []
        self.comm = comm; self.cap = cap; self.pyr = pyramiding
        self.calls = []       # the strategy.* calls of the current script run
        self.anom = []
        self.seq = 0
        self.lastc = None

    # ---- strategy.* calls
    def entry(self, id, direction, qty=None, limit=None, stop=None, comment=None, alert_message=None, **kw):
        assert qty is not None and qty > 0 and not isna(qty), ('entry qty', id, qty)
        lim = None if isna(limit) else limit
        self.seq += 1
        self.entries[id] = [direction, qty, lim, alert_message, self.seq]
        self.calls.append(('E', id, direction, round(qty, 8), None if lim is None else round(lim, 8), alert_message))

    def exit(self, id, from_entry=None, stop=None, limit=None, comment_loss=None, comment_profit=None, alert_message=None, **kw):
        st = None if isna(stop) else stop
        lm = None if isna(limit) else limit
        self.exits[id] = [from_entry, st, lm, alert_message, comment_loss, comment_profit]
        self.calls.append(('X', id, from_entry, None if st is None else round(st, 8), None if lm is None else round(lm, 8), alert_message))

    def close(self, id, comment=None, alert_message=None, **kw):
        self.closes.append((id, comment, alert_message))
        self.calls.append(('Q', id, comment, alert_message))

    def cancel(self, id):
        self.calls.append(('C', id))
        self.entries.pop(id, None)
        self.exits.pop(id, None)

    def close_all(self, *a, **kw):
        raise AssertionError('strategy.close_all must never be called')

    # ---- state
    def pos(self):
        return sum(t.d * t.q for t in self.open)

    def _close_trade(self, t, px, i, xid, cmt):
        self.open.remove(t)
        t.xid, t.xpx, t.xbar, t.cmt = xid, px, i, cmt
        t.pnl = t.d * (px - t.px) * t.q - 2 * self.comm * t.q
        self.closed.append(t)

    def _fill_entry(self, eid, px, i, fills):
        d, q, lm, msg, _ = self.entries.pop(eid)
        p = self.pos()
        if p != 0 and (p > 0) != (d == 1):
            # an opposite entry reverses the position (TradingView): every open trade closes at the fill price
            self.anom.append(('reverse-by-entry', i, eid))
            for t in list(self.open):
                self._close_trade(t, px, i, 'reverse', 'reverse')
        same = sum(1 for t in self.open if t.d == d)
        if same >= self.pyr:
            self.anom.append(('pyramiding', i, eid))
            return
        self.open.append(Trade(eid, d, q, px, i))
        fills.append(('F', eid, px))

    # ---- one candle (orders made at the previous candle's close)
    def bar(self, i, o, h, l, c):
        fills = []
        # 1. market closes, then market entries, at the open (in the order they were sent)
        for eid, cmt, msg in self.closes:
            for t in [t for t in self.open if t.eid == eid]:
                self._close_trade(t, o, i, 'close', cmt)
                fills.append(('Q', eid, 'close', o))
        self.closes = []
        for eid in sorted([k for k, v in self.entries.items() if v[2] is None], key=lambda k: self.entries[k][4]):
            self._fill_entry(eid, o, i, fills)
        hf = (h - o) < (o - l)
        pts = [o, h if hf else l, l if hf else h, c]

        def exits_hit(a, b, at_open):
            ev = []
            for t in list(self.open):
                for xid, (fe, st, lm, msg, cl, cp) in self.exits.items():
                    if fe != t.eid: continue
                    for lvl, kind in ((st, 'stop'), (lm, 'limit')):
                        if lvl is None: continue
                        down = (t.d == 1 and kind == 'stop') or (t.d == -1 and kind == 'limit')
                        if at_open:
                            hit = (b <= lvl) if down else (b >= lvl); px = b; dist = 0.0
                        else:
                            hit = (b <= lvl <= a) if down else (a <= lvl <= b); px = lvl; dist = abs(lvl - a)
                        if hit: ev.append((dist, 1, (t, xid, kind), px))
            return ev

        def seg(a, b, at_open=False):
            while True:
                cands = []
                for eid, (d, q, lm, msg, sq) in self.entries.items():
                    if lm is None: continue
                    if at_open:
                        hit = (b <= lm) if d == 1 else (b >= lm); px = b; dist = 0.0
                    else:
                        hit = (b <= lm <= a) if d == 1 else (a <= lm <= b); px = lm; dist = abs(lm - a)
                    if hit: cands.append((dist, 0, eid, px))
                cands += exits_hit(a, b, at_open)
                if not cands: return
                cands.sort(key=lambda x: (x[0], x[1]))
                dist, kind, ref, px = cands[0]
                if kind == 0:
                    self._fill_entry(ref, px, i, fills)
                else:
                    t, xid, k2 = ref
                    fe, st, lm, msg, cl, cp = self.exits[xid]
                    self._close_trade(t, px, i, xid, cl if k2 == 'stop' else cp)
                    del self.exits[xid]
                    fills.append(('X', t.eid, xid, k2, px))
                if not at_open: a = px
        prev = self.lastc if self.lastc is not None else o
        seg(prev, o, at_open=True)
        for k in range(3):
            seg(pts[k], pts[k + 1])
        self.lastc = c
        return fills


class IntM(int):
    def __new__(cls, n, lst):
        x = int.__new__(cls, n); x.lst = lst; return x

    def entry_id(self, i): return self.lst[i].eid
    def exit_id(self, i): return self.lst[i].xid
    def size(self, i): return self.lst[i].d * self.lst[i].q
    def entry_price(self, i): return self.lst[i].px
    def exit_price(self, i): return self.lst[i].xpx
    def profit(self, i): return self.lst[i].pnl
    def entry_bar_index(self, i): return self.lst[i].bar


# ------------------------------------------------------------------------------------------------ times
def ny_dt(t):
    return datetime.datetime.fromtimestamp(t, NYZ)


def next_17(t):
    """first 17:00 New York strictly after t (UTC seconds)"""
    d = ny_dt(t)
    c = d.replace(hour=17, minute=0, second=0, microsecond=0)
    if c <= d: c = (d + datetime.timedelta(days=1)).replace(hour=17, minute=0, second=0, microsecond=0)
    # DST-safe: rebuild from the local date
    c = datetime.datetime(c.year, c.month, c.day, 17, 0, tzinfo=NYZ)
    return int(c.timestamp())


def trade_date(t):
    """trading date of a bar opening at t: the session from 17:00 New York belongs to the next day"""
    d = ny_dt(t)
    if d.hour >= 17: d = d + datetime.timedelta(days=1)
    return d.date()


class TC(int):
    """time_close: a value and a function time_close(tf)"""
    def __new__(cls, v, env):
        x = int.__new__(cls, v); x.env = env; return x

    def __call__(self, tf=None, *a):
        return self.env.tclose(tf)


# ------------------------------------------------------------------------------------------------ the environment
class SEnv(O.OEnv):
    def __init__(self, prog, data, ovr, broker, wconv='fri'):
        super().__init__(prog, data, ovr, set(), False)
        g = self.g
        self.broker = broker
        self.wconv = wconv
        S = B.NS()
        S.long, S.short = 1, -1
        S.entry, S.exit, S.close, S.cancel, S.close_all = broker.entry, broker.exit, broker.close, broker.cancel, broker.close_all
        S.initial_capital = broker.cap
        S.netprofit = 0.0
        S.position_size = 0
        S.opentrades = IntM(0, []); S.closedtrades = IntM(0, [])
        S.fixed, S.cash = 'fixed', 'cash'
        g['strategy'] = S
        self.S = S
        orr = B.NS(); orr.ascending, orr.descending = 'asc', 'desc'
        g['order'] = orr
        rt = B.NS()

        def rterr(msg): raise RuntimeError('runtime.error: ' + msg)
        rt.error = rterr
        g['runtime'] = rt
        st = g['str']
        st.split = lambda s, sep: B.PArr(s.split(sep))
        st.trim = lambda s: s.strip()
        st.upper = lambda s: s.upper()
        # maps with the Pine method names
        B.PMap.put = lambda self_, k, v: (self_.__setitem__(k, v))
        B.PMap.contains = lambda self_, k: k in self_
        B.PMap.remove = lambda self_, k: self_.pop(k, None)
        B.PMap.size = lambda self_: len(self_)
        B.PArr.sort_indices = lambda self_, order='asc': B.PArr(sorted(range(len(self_)), key=lambda j: self_[j], reverse=(order == 'desc')))
        g['array'].sort_indices = lambda a, order='asc': B.PArr.sort_indices(a, order)
        B.NSF['table']['merge_cells'] = lambda t, *a: (t.d.setdefault('merges', []).append(a), t.t())

        def oga(self_, nm):
            f = B.NSF[self_.kind].get(nm)
            if f is None: raise AttributeError(nm)
            return lambda *a, **kw: f(self_, *a, **kw)
        B.Obj.__getattr__ = oga
        g['math'].round_to_mintick = lambda x: NAN if isna(x) else _m.floor(x / 0.01 + 0.5) * 0.01
        # per-bar caches of the bucket keys
        self._tcache = {}
        self.ev = []       # engine event log (bar, tf, dir, kind, strong, candle time)
        self.cand = []     # engine candles (bar, tf, n, o, h, l, c, t)

    # bucket start / end of the candle of timeframe tf that holds chart bar i (UTC seconds)
    def bucket(self, tf, i):
        key = (tf, i)
        r = self._tcache.get(key)
        if r is not None: return r
        d = self.data
        t = d.Tl[i]
        if tf in TFM:
            m = TFM[tf]
            if m <= d.cs:
                r = (t, self.cbar_close(i))
            else:
                ss = int(d.css[i])
                st = ss + ((t - ss) // m) * m
                r = (st, min(st + m, next_17(t)))
        elif tf == 'D':
            r = (int(d.css[i]), next_17(t))
        elif tf == 'W':
            td = trade_date(t)
            mon = td - datetime.timedelta(days=td.weekday())
            sun = mon - datetime.timedelta(days=1)
            st = int(datetime.datetime(sun.year, sun.month, sun.day, 17, 0, tzinfo=NYZ).timestamp())
            fri = mon + datetime.timedelta(days=4)
            nxt = mon + datetime.timedelta(days=6)
            if self.wconv == 'fri':
                en = int(datetime.datetime(fri.year, fri.month, fri.day, 17, 0, tzinfo=NYZ).timestamp())
            else:
                en = int(datetime.datetime(nxt.year, nxt.month, nxt.day, 17, 0, tzinfo=NYZ).timestamp())
            r = (st, en)
        elif tf == 'M':
            td = trade_date(t)
            first = td.replace(day=1)
            prev = first - datetime.timedelta(days=1)
            st = int(datetime.datetime(prev.year, prev.month, prev.day, 17, 0, tzinfo=NYZ).timestamp())
            nm = (first + datetime.timedelta(days=32)).replace(day=1)
            last = nm - datetime.timedelta(days=1)
            while last.weekday() >= 5: last -= datetime.timedelta(days=1)
            if self.wconv == 'fri':
                en = int(datetime.datetime(last.year, last.month, last.day, 17, 0, tzinfo=NYZ).timestamp())
            else:
                p2 = nm - datetime.timedelta(days=1)
                en = int(datetime.datetime(p2.year, p2.month, p2.day, 17, 0, tzinfo=NYZ).timestamp())
            r = (st, en)
        else:
            raise KeyError(tf)
        if len(self._tcache) > 200000: self._tcache.clear()
        self._tcache[key] = r
        return r

    # first bar: run the items in order; hook(env) runs once, before the first item that is not a definition, as soon as
    # every name in hook_names is defined (so test wrappers see every call, also on the first bar)
    hook = None
    hook_names = ()

    def first(self):
        g = self.g
        done = self.hook is None
        for kind, name, src, f, code in self.prog.items:
            if not done and kind != 'def' and all(nm in g for nm in self.hook_names):
                self.hook(self); done = True
            exec(code, g)
            if kind == 'input':
                nm = re.match(r'^(?:\w+\s+)?(\w+)\s*=', f).group(1)
                if nm in self.ovr: g[nm] = self.ovr[nm]
        assert done, 'hook names never defined'
        per = [it for it in self.prog.items if it[0] == 'run']
        self.per = compile('\n'.join(it[2] for it in per), self.prog.tag, 'exec')

    def time_fn(self, tf, ses, tz):
        if ses is None and tf is not None:
            return self.bucket(tf, self.i)[0] * 1000
        return super().time_fn(tf, ses, tz)

    def tclose(self, tf):
        if tf is None: return self.cbar_close(self.i) * 1000
        return self.bucket(tf, self.i)[1] * 1000

    def cbar_close(self, i):
        d = self.data
        tc = getattr(d, 'TCl', None)
        return tc[i] if tc is not None else d.Tl[i] + d.cs

    def setbar(self, i, n):
        super().setbar(i, n)
        d = self.data
        tcl = self.cbar_close(i)
        self.g['time_close'] = TC(tcl * 1000, self)
        self.ses.islastbar = tcl == next_17(d.Tl[i])
        S = self.S; br = self.broker
        S.opentrades = IntM(len(br.open), br.open)
        S.closedtrades = IntM(len(br.closed), br.closed)
        S.position_size = br.pos()
        S.netprofit = sum(t.pnl for t in br.closed)


def rewrite(text):
    L = text.split('\n')
    out = [l for l in L if not l.startswith('strategy(')]
    return '\n'.join(out)


def make(cs, n0, n, ovr=None, src=SRC, wconv='fri', data=None, comm=0.13, extra=()):
    text = rewrite(open(src, encoding='utf-8').read())
    for a, b in extra:
        assert text.count(a) >= 1, ('extra rewrite not found', a[:80])
        text = text.replace(a, b)
    tmp = os.path.join(HERE, '_run_sfs_%d.txt' % os.getpid())
    open(tmp, 'w', encoding='utf-8').write(text)
    prog = B.Prog(tmp, 'SFS')
    for it in prog.items:
        it[2] = re.sub(r'(?<![\w.])None(?![\w])', 'NAV', it[2])
        it[2] = re.sub(r'(?<![\w.])in rng \(|(?<![\w.])in rng\(', 'in __rng(', it[2])
        it[4] = compile(it[2], 'SFS:%s' % (it[3] or '')[:40], 'exec')
    os.remove(tmp)
    d = data or B.Data(cs, n0, n)
    br = Broker(comm)
    env = SEnv(prog, d, ovr or {}, br, wconv)
    return env, d, br


def run(env, d, br, n, hook=None):
    """the bar loop: the broker fills the orders of the previous bar, then the script runs at this bar's close"""
    log = []
    for i in range(n):
        fills = br.bar(i, d.Ol[i], d.Hl[i], d.Ll[i], d.Cl[i]) if i > 0 else []
        br.calls = []
        env.step(i, n)
        if hook: hook(env, i, fills)
        log.append((fills, list(br.calls)))
    return log


if __name__ == '__main__':
    import time as _tm, json
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    n0 = O.find_index(cs, date)
    env, d, br = make(cs, n0, n, ovr)
    t0 = _tm.time()
    log = run(env, d, br, n)
    g = env.g
    print('bars', n, 'secs %.1f' % (_tm.time() - t0))
    print('closed', len(br.closed), 'open', len(br.open), 'net %.2f' % sum(t.pnl for t in br.closed), 'anom', br.anom[:5])
    print({k: env.reg.nlive[k] for k in ('line', 'label', 'box')}, {k: len(env.reg.objs[k]) for k in ('line', 'label', 'box', 'table')})
    print('candles seen', [g['EN'][k].n + 1 for k in range(8)])
