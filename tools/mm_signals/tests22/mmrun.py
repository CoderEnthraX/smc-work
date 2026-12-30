# mmrun.py - runs Major_Minor_Signals_by_EnthraX (its own Pine, translated) bar by bar on given candles. Test only.
import sys, os, re, math as _m, datetime
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('../m3', '../ob', '../of12', '../gk'): sys.path.insert(0, os.path.join(HERE, p))
import bench as B, p2p as P, ofrun as O
SRC = '/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v1.12.txt'
NAN = float('nan'); isna = B.isna; EXTRA = []
B.NEWARGS['label'] = ('x', 'y', 'text', 'xloc', 'yloc', 'color', 'style', 'textcolor', 'size', 'textalign', 'tooltip', 'text_font_family', 'force_overlay', 'text_formatting')

class Data:
    """candles given as arrays; t = open time in UTC seconds"""
    def __init__(s, cs, t, o, h, l, c, v=None):
        s.cs = cs; s.T = np.asarray(t, dtype=np.int64)
        s.Tl = s.T.tolist(); s.Ol = list(map(float, o)); s.Hl = list(map(float, h)); s.Ll = list(map(float, l)); s.Cl = list(map(float, c))
        s.Vl = [1.0] * len(s.Tl) if v is None else list(map(float, v))
        H, L, C = np.array(s.Hl), np.array(s.Ll), np.array(s.Cl)
        s.HLl = ((H + L + 2 * C) / 4).tolist(); s.H2l = ((H + L) / 2).tolist(); s.H3l = ((H + L + C) / 3).tolist(); s.O4l = ((np.array(s.Ol) + H + L + C) / 4).tolist()
        s.TMl = [int(x) * 1000 for x in s.Tl]
        s.css, s.cd17, s.coff = B.session_starts(s.T)

class Env(O.OEnv):
    def __init__(s, prog, data, ovr, gh, live, vis, tick, now, ds):
        cs0 = data.cs
        if cs0 > 14400 or cs0 not in (60, 300, 900, 3600, 14400): data.cs = 14400
        super().__init__(prog, data, ovr, gh, live)
        data.cs = cs0
        g = s.g; s.tick = tick; s.now = now; s.openlast = now is not None
        ch = B.NS(); ch.left_visible_bar_time, ch.right_visible_bar_time = vis; ch.bg_color = ('#000000', 0); ch.fg_color = ('#FFFFFF', 0)
        g['chart'] = ch; g['syminfo'].mintick = tick
        g['plotcandle'] = lambda *a, **k: s.pc.append((s.i, a, k)) if not isna(a[0]) else None; s.pc = []
        g['display'] = B.NS(); g['display'].pane = 1; g['ask'] = NAN; g['bid'] = NAN
        lb = g['label']; lb.style_arrowup, lb.style_arrowdown = 'arrowup', 'arrowdown'
        dec = max(0, int(round(-_m.log10(tick))))
        base = g['str'].tostring
        def tos(v, f=None):
            if f == 'MINTICK': return 'NaN' if isna(v) else '%.*f' % (dec, _m.floor(v / tick + 0.5) * tick)
            return base(v, f)
        g['str'].tostring = tos; g['str'].lower = lambda x: x.lower()
        g['math'].atan = _m.atan; g['math'].pi = _m.pi
        g['math'].log10 = lambda x: NAN if isna(x) or x <= 0 else _m.log10(x)
        g['math'].round_to_mintick = lambda x: x if isna(x) else round(_m.floor(x / tick + 0.5) * tick, 9)
        g['math'].pow = lambda a, b: NAN if isna(a) or isna(b) else float(a) ** b
        tf = g['timeframe']; cs = data.cs
        tf.multiplier = cs // 60 if cs < 86400 else 1; tf.isdaily = cs == 86400; tf.isweekly = cs == 604800; tf.isminutes = cs < 86400
        tf.in_seconds = lambda *_: cs
        tf.change = lambda x: s.i > 0 and data.css[s.i] != data.css[s.i - 1]
        tx = g['text']; tx.format_bold, tx.format_none, tx.format_italic = 'bold', 'none', 'italic'
        s.merges = []
        g['table'].merge_cells = lambda tb, *a: s.merges.append((tb.idx, a))
        def clr(tb, c0, r0, c1=None, r1=None):
            for q in [q for q in tb.d['cells'] if c0 <= q[0] <= (c0 if c1 is None else c1) and r0 <= q[1] <= (r0 if r1 is None else r1)]: del tb.d['cells'][q]
        g['table'].clear = clr
        g['input'].time = lambda d, *a, **k: d
    def ta_wma(s, site, x, n):
        st = s.tas(site); h = s.push(st, x)
        if len(h) < n: return NAN
        w = h[-n:]
        if any(isna(v) for v in w): return NAN
        return sum(v * (k + 1) for k, v in enumerate(w)) / (n * (n + 1) / 2)
    def ta_tr(s, site, x=False):
        g = s.g; h, l = g['S_high'], g['S_low']; pc = g['H']('close', 1)
        return (h - l if x else NAN) if isna(pc) else max(h - l, abs(h - pc), abs(l - pc))
    def setbar(s, i, n):
        super().setbar(i, n)
        g = s.g; d = s.data
        opn = s.openlast and i == n - 1
        s.bs.isconfirmed = not opn
        s.bs.isrealtime = opn or s.live
        g['timenow'] = s.now if s.openlast else d.TMl[i] + d.cs * 1000 + 5000
        if s.live:                                     # every candle is the last one: the screen follows it
            g['chart'].right_visible_bar_time = d.TMl[i]; g['chart'].left_visible_bar_time = d.TMl[max(0, i - 190)]
            g['timenow'] = d.TMl[i] + d.cs * 1000 - 1000

def make(d, ovr=None, src=SRC, live=False, vis=(0, 4e15), tick=0.001, now=None, extra=()):
    O.REW = []
    text = open(src, encoding='utf-8').read()
    for a, b in list(extra) + EXTRA:
        assert text.count(a) >= 1, a
        text = text.replace(a, b)
    text, gh = O.rewrite(text)
    tmp = os.path.join(HERE, '_run_%d.txt' % os.getpid()); open(tmp, 'w', encoding='utf-8').write(text)
    prog = B.Prog(tmp, 'MM'); os.remove(tmp)
    for it in prog.items:
        it[2] = re.sub(r'(?<![\w.])None(?![\w])', 'NAV', it[2])
        it[2] = re.sub(r'(?<![\w.])in rng \(|(?<![\w.])in rng\(', 'in __rng(', it[2])
        it[4] = compile(it[2], 'MM:%s' % (it[3] or '')[:60], 'exec')
    env = Env(prog, d, ovr or {}, gh, live, vis, tick, now, None)
    for nm in ('wma', 'tr', 'highest', 'lowest', 'rma'):
        if hasattr(env, 'ta_' + nm): env.g['__ta_' + nm] = getattr(env, 'ta_' + nm)
    return env

def run(env, n=None, each=None):
    n = n or len(env.data.Tl)
    al = []
    for i in range(n):
        env.step(i, n)
        al += [(i, a) for a in env.alerts]
        if each: each(env, i)
    return al

def user_candles():
    """the user's OANDA 15m candles + the ones read from the pictures (IST -> UTC)"""
    import io, contextlib
    cwd = os.getcwd(); os.chdir(os.path.join(HERE, '../gk'))
    with contextlib.redirect_stdout(io.StringIO()): import all as A
    os.chdir(cwd)
    l = A.l.copy(); j = A.at('2026-12-23T20:45'); l[j] = max(l[j], 3567.94)
    t = A.t.astype('datetime64[s]').astype(np.int64) - 19800
    return A, Data(900, t, A.o, np.maximum(np.maximum(A.h, A.o), A.c), np.minimum(np.minimum(l, A.o), A.c), A.c)

# ---- v1.3: daily candles for the weekly and higher charts (own calculation, not the file's f_day)
import pandas as _pd
class Days:
    def __init__(s, t, h, l):
        n = _pd.to_datetime(np.asarray(t), unit='s', utc=True).tz_convert('America/New_York').tz_localize(None)
        s.T = np.asarray(t, dtype=np.int64); s.H = np.asarray(h); s.L = np.asarray(l)
        s.C = (_pd.DatetimeIndex((n + _pd.Timedelta(hours=8)).normalize() + _pd.Timedelta(hours=17)).tz_localize('America/New_York').tz_convert('UTC').as_unit('s').asi8)
    def win(s, j):
        m = (s.C <= s.C[j]) & (s.T >= s.C[j] - 90 * 86400); return float(s.H[m].max()), float(s.L[m].min())
    def upto(s, e):                       # last daily candle that opened before e
        return int(np.searchsorted(s.T, e, 'left')) - 1
DAYS = None
def closes(d):
    if d.cs < 86400: return [t + d.cs * 1000 for t in d.TMl]
    n = (_pd.to_datetime(np.asarray(d.TMl), unit='ms', utc=True).tz_convert('America/New_York').tz_localize(None) + _pd.Timedelta(hours=8)).normalize()
    if d.cs == 604800: n = n - _pd.to_timedelta(n.dayofweek, unit='D') + _pd.Timedelta(days=4)
    elif d.cs == 2629800: n = n + _pd.offsets.MonthEnd(0)
    elif d.cs > 2629800: n = n + _pd.offsets.QuarterEnd(0)
    return (_pd.DatetimeIndex(n + _pd.Timedelta(hours=17)).tz_localize('America/New_York').tz_convert('UTC').as_unit('ms').asi8).tolist()
_make = make
def make(d, ovr=None, extra=(), **k):
    a = 'request.security(syminfo.tickerid, hiT ? "1D" : timeframe.period, f_day())'
    d.TCl = closes(d)
    env = _make(d, ovr, extra=[(a, 'dayreq()'), ('time_close[1]', 'tclp()')] + list(extra), **k)
    env.g['tclp'] = lambda: d.TCl[env.i - 1] if env.i else NAN
    def dayreq():
        if DAYS is None or d.cs < 604800: return [NAN] * 8
        i = env.i; e = d.Tl[i + 1] if i + 1 < len(d.Tl) else 1 << 60
        j = DAYS.upto(e)
        if j < 1: return [NAN] * 8
        h, l = DAYS.win(j); h1, l1 = DAYS.win(j - 1)
        return [h, l, h1, l1, float(DAYS.H[j - 1]), float(DAYS.L[j - 1]), int(DAYS.C[j]) * 1000, int(DAYS.C[j - 1]) * 1000]
    env.g['dayreq'] = dayreq
    return env
