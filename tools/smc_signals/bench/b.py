# bench.py - runs the OLD and the NEW indicator (BOTH parts) as Python, bar by bar, on real gold candles and compares
# after every bar: every line / label / box (state, creation order per kind, deletions incl. the 500 limit), table cells,
# alert() calls, alertcondition values, plot / bgcolor values, the common globals and the tier state.
# Test only - the translator (p2p) is a small Pine subset, the builtins are stubs; both files run on the SAME stubs.
import sys, os, re, math as _m, datetime, time as _tm, hashlib
from collections import deque
from zoneinfo import ZoneInfo
import numpy as np
HERE = '/tmp/claude-0/s/626716654269/scratchpad/m3'
sys.path.insert(0, os.path.join(HERE, '..', 'ob'))
import p2p as P

P.SERIES = ('open', 'high', 'low', 'close', 'volume', 'time', 'hlcc4', 'hl2', 'hlc3', 'ohlc4')
P.TYPES = (r'(?:var\s+|varip\s+)?(?:(?:int|float|bool|string|color|line|label|table|box)(?:\[\])?|array<[\w<>]+>|map_t|'
           r'[A-Z]\w*(?:\[\])?)\s+')
NAN = float('nan')
BUILTIN_NS = {'array', 'map', 'line', 'label', 'box', 'table', 'str', 'math', 'ta', 'request', 'color', 'timeframe', 'syminfo',
              'barstate', 'input', 'alert', 'format', 'text', 'xloc', 'yloc', 'extend', 'size', 'position', 'font', 'display',
              'barmerge', 'chart', 'runtime'}


def isna(x):
    return x is None or (isinstance(x, float) and x != x)


# ------------------------------------------------------------------------------------------------ Pine text -> Python
SEGRX = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'')


def code_sub(line, fn):
    """apply fn to the code parts of a line (strings untouched)"""
    out = []; i = 0
    for m in SEGRX.finditer(line):
        out.append(fn(line[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(fn(line[i:]))
    return ''.join(out)


def top_commas(s):
    """positions of commas outside brackets / strings"""
    d = 0; q = None; res = []
    i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == '\\': i += 2; continue
            if c == q: q = None
        elif c in '"\'': q = c
        elif c in '([{': d += 1
        elif c in ')]}': d -= 1
        elif c == ',' and d == 0: res.append(i)
        i += 1
    return res


DECL_START = re.compile(r'^\s*(?:(?:var|varip)\s+)?(?:(?:int|float|bool|string|color|line|label|box|table)(?:\[\])?\s+|[A-Z]\w*\s+)?[A-Za-z_]\w*\s*=(?!=)')


def hexcol(m):
    h = m.group(1)
    if len(h) == 8:
        a = int(h[6:], 16)
        return '("#%s", %r)' % (h[:6].upper(), round((255 - a) * 100.0 / 255.0, 6))
    return '("#%s", 0)' % h.upper()


def preprocess(text):
    # Pine: x / 0 = na (Python would raise) - only the z-score divides by a value that can be 0
    text = text.replace('(src - ta.sma(src, len)) / ta.stdev(src, len)', '__sdiv(src - ta.sma(src, len), ta.stdev(src, len))')
    text = text.replace('(vSrc - ta.sma(vSrc, iLen)) / ta.stdev(vSrc, iLen)', '__sdiv(vSrc - ta.sma(vSrc, iLen), ta.stdev(vSrc, iLen))')
    L = text.split('\n')
    out = []; i = 0
    while i < len(L):
        l = L[i]
        if l.startswith('indicator(') or l.startswith('//@version'):
            i += 1
            while i < len(L) and L[i].startswith(' ') and (len(L[i]) - len(L[i].lstrip(' '))) % 4: i += 1
            continue
        out.append(l); i += 1
    J = []
    for l in out:
        s = P.strip_comment(l)
        if s.strip() and (len(s) - len(s.lstrip(' '))) % 4 and J:
            J[-1] = P.strip_comment(J[-1]) + ' ' + s.strip()
        else:
            J.append(l)
    K = []
    for l in J:
        s = P.strip_comment(l)
        if DECL_START.match(s):
            cs = top_commas(s)
            parts = []; a = 0
            for c in cs:
                rest = s[c + 1:]
                if DECL_START.match(rest):
                    parts.append(s[a:c]); a = c + 1
            if parts:
                parts.append(s[a:])
                ind = ' ' * (len(s) - len(s.lstrip(' ')))
                K.extend(ind + p.strip() for p in parts)
                continue
        K.append(l)
    R = []
    for l in K:
        def f(c):
            c = re.sub(r'(\w)\s+\[\]', r'\1[]', c)
            c = re.sub(r'(?<![\w.])bar_index\s*\[\s*([^\]]+)\]', r'(bar_index - (\1))', c)
            c = re.sub(r'map<\s*\w+\s*,\s*\w+\s*>', 'map_t', c)
            c = re.sub(r'map\.new\s*<[^>]*>', 'map.new', c)
            c = re.sub(r'array\.new\s*<[^>]*>', 'array.new', c)
            c = re.sub(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})\b', hexcol, c)
            return c
        R.append(code_sub(P.strip_comment(l), f))
    return '\n'.join(R)


def find_close(s, i):
    """s[i] == '(' -> index of its matching ')' (python source, strings respected)"""
    d = 0; q = None
    j = i
    while j < len(s):
        c = s[j]
        if q:
            if c == '\\': j += 2; continue
            if c == q: q = None
        elif c in '"\'': q = c
        elif c in '([{': d += 1
        elif c in ')]}':
            d -= 1
            if d == 0: return j
        j += 1
    raise ValueError('unbalanced')


def wrap_security(src):
    out = []; i = 0
    while True:
        k = src.find('request.security', i)
        if k < 0: out.append(src[i:]); break
        p = src.index('(', k)
        e = find_close(src, p)
        inner = src[p + 1:e]
        cs = top_commas(inner)
        a3 = inner[cs[1] + 1:(cs[2] if len(cs) > 2 else len(inner))]
        new_inner = inner[:cs[1] + 1] + ' lambda: (' + a3.strip() + ')' + (inner[cs[2]:] if len(cs) > 2 else '')
        out.append(src[i:k]); out.append('request_security(' + new_inner + ')')
        i = e + 1
    return ''.join(out)


class Prog:
    """one Pine file translated: items in file order, each = (kind, name, code)"""

    def __init__(self, path, tag):
        self.path, self.tag = path, tag
        text = preprocess(open(path, encoding='utf-8').read())
        self.text = text
        items0 = P.split_items(text, 1, len(text.split('\n')))
        items = []
        for it in items0:
            if items and (it[0][1] == 'else' or it[0][1].startswith('else if ')): items[-1].extend(it)
            else: items.append(it)
        classes = []
        methods = set(); funcs = set()
        for it in items:
            f = it[0][1]
            m = re.match(r'^(method\s+)?([A-Za-z_]\w*)\s*\(.*\)\s*=>', f)
            if m:
                (methods if m.group(1) else funcs).add(m.group(2))
            if f.startswith('type '): classes.append(f.split()[1])
        self.classes = set(classes)
        self.methods = methods
        # rewrite the var lines that are not at the top level (function / block state)
        self.vardecl = []          # (item no, name)
        vid = [0]
        tr_items = []
        SER = set(P.SERIES) | {'bar_index'}
        for n, it in enumerate(items):
            f = it[0][1]
            # user series with history refs (name[j]) declared in this item
            body = [t for _, t in it]
            decl = set()
            for t in body:
                m = re.match(r'^(?:(?:var|varip)\s+)?(?:(?:int|float|bool|string|color)\s+)?([A-Za-z_]\w*)\s*=(?!=)', t)
                if m: decl.add(m.group(1))
            hn = set()
            for t in body:
                for m in re.finditer(r'(?<![\w.])([A-Za-z_]\w*)\s*\[\s*([^\]\[,]+)\]', code_sub(t, lambda c: c)):
                    if m.group(1) in decl and m.group(1) not in SER: hn.add(m.group(1))
            if hn:
                it2 = [it[0]]
                for ind, t in it[1:]:
                    for nm in hn:
                        sid = '%s@%d' % (nm, n)
                        t = code_sub(t, lambda c, nm=nm, sid=sid: re.sub(r'(?<![\w.])%s\s*\[\s*([^\]\[,]+)\]' % nm, r'__hs("%s", \1)' % sid, c))
                        m = re.match(r'^((?:(?:int|float|bool|string|color)\s+)?%s\s*(?::=|=)(?!=)\s*)(.*)$' % nm, t)
                        if m: t = '%s__ser("%s", (%s))' % (m.group(1), sid, m.group(2))
                    it2.append((ind, t))
                it = it2
            new = [it[0]]
            vnames = {}
            for ind, t in it[1:]:
                m = re.match(r'^(?:var|varip)\s+' + P.TYPES[P.TYPES.index('(?:(?:int'):] + r'([A-Za-z_]\w*)\s*=(?!=)\s*(.*)$', t) \
                    or re.match(r'^(?:var|varip)\s+([A-Za-z_]\w*)\s*=(?!=)\s*(.*)$', t)
                if m:
                    nm, ex = m.group(1), m.group(2)
                    vid[0] += 1
                    new.append((ind, '%s = __vinit("%s|%d", lambda : (%s))' % (nm, nm, vid[0], ex)))
                    vnames[nm] = '%s|%d' % (nm, vid[0])
                else:
                    new.append((ind, t))
            tr_items.append((new, vnames))
        self.items = []
        for n, (it, vnames) in enumerate(tr_items):
            f = it[0][1]
            kind = 'run'
            if f.startswith('type '): kind = 'def'
            elif re.match(r'^(method\s+)?[A-Za-z_]\w*\s*\(.*\)\s*=>', f): kind = 'def'
            elif re.match(r'^(?:var|varip)\s', f): kind = 'var'
            elif re.match(r'^(?:\w+\s+)?\w+\s*=\s*input\.', f): kind = 'input'
            py = P.translate(it, classes)
            src = '\n'.join(py)
            src = src.replace('array.from (', 'array.from_ (')
            # method calls -> function calls (not on builtin namespaces)
            for mn in methods:
                def r0(m):
                    root = m.group(1).split('.')[0]
                    return m.group(0) if root in BUILTIN_NS else '%s(%s)' % (mn, m.group(1))
                def r1(m):
                    root = m.group(1).split('.')[0]
                    return m.group(0) if root in BUILTIN_NS else '%s(%s, ' % (mn, m.group(1))
                src = re.sub(r'([A-Za-z_][\w.]*)\.%s \(\s*\)' % mn, r0, src)
                src = re.sub(r'([A-Za-z_][\w.]*)\.%s \(' % mn, r1, src)
            # p2p binds a method to its first parameter's type: keep it only for user types
            src = '\n'.join(l for l in src.split('\n')
                            if not (re.match(r'^(\S+)\.(\w+) = \2$', l) and re.match(r'^(\S+)\.', l).group(1) not in self.classes))
            if 'request.security' in src: src = wrap_security(src)
            # vars inside functions / blocks: write back after every assignment
            if vnames:
                lines = src.split('\n'); out = []
                for l in lines:
                    out.append(l)
                    m = re.match(r'^(\s*)([A-Za-z_][\w, ]*?)\s*(=|\+=|-=|\*=|/=)(?!=)', l)
                    if m and '__vinit' not in l:
                        tg = [x.strip() for x in m.group(2).split(',')]
                        for x in tg:
                            if x in vnames:
                                out.append('%s__vset("%s", %s)' % (m.group(1), vnames[x], x))
                src = '\n'.join(out)
            name = None
            mm = re.match(r'^def (\w+)\(', src)
            if mm: name = mm.group(1)
            self.items.append([kind, name, src, f])
        # ta sites
        site = [0]
        for it in self.items:
            def rta(m):
                site[0] += 1
                return '__ta_%s(%d, ' % (m.group(1), site[0])
            it[2] = re.sub(r'(?<![\w.])ta\.(\w+) \(', rta, it[2])
        # stateful functions: contain var / ta, or call one
        defs = {it[1]: it for it in self.items if it[0] == 'def' and it[1]}
        stf = {n for n, it in defs.items() if '__vinit' in it[2] or '__ta_' in it[2]}
        while True:
            add = set()
            for n, it in defs.items():
                if n in stf: continue
                body = it[2].split('\n', 1)[1] if '\n' in it[2] else ''
                for s in stf:
                    if re.search(r'(?<![\w.])%s\s*\(' % s, body): add.add(n); break
            if not add: break
            stf |= add
        self.stateful = stf
        self.sites = {}
        k = [0]
        for it in self.items:
            def rcs(m):
                if m.group(1) in stf:
                    k[0] += 1
                    self.sites[k[0]] = m.group(1)
                    return '__cs_%d(' % k[0]
                return m.group(0)
            lines = it[2].split('\n')
            for j, l in enumerate(lines):
                if l.lstrip().startswith('def '):
                    hdr = re.match(r'^(\s*def \w+\()', l)
                    lines[j] = hdr.group(1) + re.sub(r'(?<![\w.])(\w+)\s*\(', rcs, l[hdr.end():])
                else:
                    lines[j] = re.sub(r'(?<![\w.])(\w+)\s*\(', rcs, l)
            it[2] = '\n'.join(lines)
        for it in self.items:
            it.append(compile(it[2], '%s:%s' % (tag, (it[3] or '')[:40]), 'exec'))


# ------------------------------------------------------------------------------------------------ data
def session_starts(t):
    """17:00 New York session start (UTC s) of each bar time t (UTC s)"""
    NY = ZoneInfo('America/New_York')
    hrs = t // 3600
    cache = {}
    off = np.empty(len(t), dtype=np.int64)
    for j, h in enumerate(hrs):
        v = cache.get(h)
        if v is None:
            v = int(datetime.datetime.fromtimestamp(int(h) * 3600, NY).utcoffset().total_seconds()); cache[h] = v
        off[j] = v
    loc = t + off
    d17 = ((loc - 61200) // 86400) * 86400 + 61200
    return d17 - off, d17, off


class Data:
    def __init__(self, cs, n0, n, pre_days=70):
        z = np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz')
        t = z['t'].astype(np.int64)
        o, h, l, c = (z[k].astype(np.float64) / 100.0 for k in ('o', 'h', 'l', 'c'))
        v = z['tv'].astype(np.float64)
        # chart bars
        if cs > 60:
            key = t // cs
            if cs == 14400:
                _a, _b, _c = session_starts(t); key = self.bucket('240', t, _a, _b, _c)
            i0 = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(t) - 1]])
            ct, co, ch, cl, cc, cv = key[i0] * (1 if cs == 14400 else cs), o[i0], np.maximum.reduceat(h, i0), np.minimum.reduceat(l, i0), c[i1], np.add.reduceat(v, i0)
        else:
            ct, co, ch, cl, cc, cv = t, o, h, l, c, v
        s = slice(n0, n0 + n)
        self.T = ct[s]; self.O = co[s].round(2); self.H = ch[s].round(2); self.L = cl[s].round(2); self.C = cc[s].round(2); self.V = cv[s]
        self.cs = cs
        # 1m base for the higher timeframes, from pre_days before the first chart bar
        a = np.searchsorted(t, self.T[0] - pre_days * 86400); b = np.searchsorted(t, self.T[-1] + cs)
        self.bt, self.bo, self.bh, self.bl, self.bc, self.bv = t[a:b], o[a:b], h[a:b], l[a:b], c[a:b], v[a:b]
        self.ss, self.d17, self.off = session_starts(self.bt)
        cst = session_starts(self.T)
        self.css, self.cd17, self.coff = cst
        self.htf = {}
        self.Tl = self.T.tolist(); self.Ol = self.O.tolist(); self.Hl = self.H.tolist(); self.Ll = self.L.tolist(); self.Cl = self.C.tolist()
        self.Vl = self.V.tolist(); self.HLl = ((self.H + self.L + 2 * self.C) / 4).tolist()
        self.H2l = ((self.H + self.L) / 2).tolist(); self.H3l = ((self.H + self.L + self.C) / 3).tolist()
        self.O4l = ((self.O + self.H + self.L + self.C) / 4).tolist()
        self.TMl = [int(x) * 1000 for x in self.Tl]

    @staticmethod
    def bucket(tf, t, ss, d17, off):
        if tf in ('D', '1D'): return ss
        if tf in ('W', '1W'):
            days = d17 // 86400
            wd = (days + 3) % 7
            return d17 - ((wd + 1) % 7) * 86400 - off
        if tf in ('M', '1M'):
            nd = (d17 + 86400) // 86400
            dd = np.array(nd, dtype='datetime64[D]')
            ym = dd.astype('datetime64[M]').astype(np.int64)
            return ym * 1000003
        m = int(tf) * 60
        return ss + ((t - ss) // m) * m

    def tfdata(self, tf):
        r = self.htf.get(tf)
        if r is not None: return r
        bk = self.bucket(tf, self.bt, self.ss, self.d17, self.off)
        i0 = np.flatnonzero(np.concatenate([[True], bk[1:] != bk[:-1]])); i1 = np.concatenate([i0[1:] - 1, [len(bk) - 1]])
        ho, hh, hl, hc = self.bo[i0], np.maximum.reduceat(self.bh, i0), np.minimum.reduceat(self.bl, i0), self.bc[i1]
        hv = np.add.reduceat(self.bv, i0)
        keys = bk[i0]
        cb = self.bucket(tf, self.T, self.css, self.cd17, self.coff)
        k = np.searchsorted(keys, cb)
        r = dict(o=ho.round(2).tolist(), h=hh.round(2).tolist(), l=hl.round(2).tolist(), c=hc.round(2).tolist(), v=hv.tolist(),
                 t=(keys * 1000).tolist(), k=k.tolist(), cb=(cb * 1000).tolist())
        self.htf[tf] = r
        return r


TFSEC = {'1': 60, '2': 120, '3': 180, '5': 300, '10': 600, '15': 900, '30': 1800, '45': 2700, '60': 3600, '120': 7200, '180': 10800,
         '240': 14400, '360': 21600, '480': 28800, '720': 43200, 'D': 86400, '1D': 86400, 'W': 604800, '1W': 604800, 'M': 2628000,
         '1M': 2628000}


# ------------------------------------------------------------------------------------------------ drawing objects
LIM = {'line': 500, 'label': 500, 'box': 500}
NEWARGS = {
    'line': ('x1', 'y1', 'x2', 'y2', 'xloc', 'extend', 'color', 'style', 'width', 'force_overlay'),
    'label': ('x', 'y', 'text', 'xloc', 'yloc', 'color', 'style', 'textcolor', 'size', 'textalign', 'tooltip', 'text_font_family',
              'force_overlay', 'text_formatting'),
    'box': ('left', 'top', 'right', 'bottom', 'border_color', 'border_width', 'border_style', 'extend', 'xloc', 'bgcolor', 'text',
            'text_size', 'text_color', 'text_halign', 'text_valign', 'text_wrap', 'text_font_family', 'force_overlay', 'text_formatting'),
    'table': ('position', 'columns', 'rows', 'bgcolor', 'frame_color', 'frame_width', 'border_color', 'border_width', 'force_overlay'),
}
DEFAULTS = {
    'line': dict(xloc='bi', extend='none', color=('blue', 0), style='solid', width=1, force_overlay=False),
    'label': dict(xloc='bi', yloc='price', color=('blue', 0), style='down', textcolor=('black', 0), size='normal', textalign='center',
                  tooltip='', text_font_family='default', force_overlay=False, text_formatting='none', text=''),
    'box': dict(border_color=('blue', 0), border_width=1, border_style='solid', extend='none', xloc='bi', bgcolor=('blue', 0), text='',
                text_size='auto', text_color=('black', 0), text_halign='center', text_valign='center', text_wrap='none',
                text_font_family='default', force_overlay=False, text_formatting='none'),
    'table': dict(bgcolor=None, frame_color=None, frame_width=0, border_color=None, border_width=0, force_overlay=False),
}
CELLARGS = ('text', 'width', 'height', 'text_color', 'text_halign', 'text_valign', 'text_size', 'bgcolor', 'tooltip', 'text_font_family',
            'text_formatting')
CELLDEF = dict(text='', width=0, height=0, text_color=('black', 0), text_halign='center', text_valign='center', text_size='normal',
               bgcolor=None, tooltip='', text_font_family='default', text_formatting='none')


def norm(v):
    if isinstance(v, float):
        if v != v: return 'nan'
        if v == int(v) and abs(v) < 1e15: return int(v)
        return round(v, 9)
    if isinstance(v, tuple): return tuple(norm(x) for x in v)
    if isinstance(v, dict): return tuple(sorted((k, norm(x)) for k, x in v.items()))
    return v


class Reg:
    def __init__(self):
        self.objs = {k: [] for k in ('line', 'label', 'box', 'table')}
        self.touched = {k: set() for k in self.objs}
        self.live = {k: deque() for k in self.objs}
        self.nlive = {k: 0 for k in self.objs}

    def gc(self):
        for k, lim in LIM.items():
            dq = self.live[k]
            while self.nlive[k] > lim:
                o = dq.popleft()
                if o.dead: continue
                o.dead = True; o.auto = True; self.nlive[k] -= 1; self.touched[k].add(o.idx)
            while dq and dq[0].dead: dq.popleft()


class Obj:
    __slots__ = ('reg', 'kind', 'd', 'dead', 'auto', 'idx')

    def __init__(self, reg, kind, d):
        self.reg = reg; self.kind = kind; self.d = d; self.dead = False; self.auto = False
        lst = reg.objs[kind]; self.idx = len(lst); lst.append(self)
        reg.touched[kind].add(self.idx); reg.live[kind].append(self); reg.nlive[kind] += 1

    def t(self):
        self.reg.touched[self.kind].add(self.idx)

    def kill(self):
        if not self.dead:
            self.dead = True; self.reg.nlive[self.kind] -= 1; self.t()

    def snap(self):
        return (self.dead, self.auto, norm(self.d))

    def __getattr__(self, n):
        f = NSF[self.kind].get(n)
        if f is None: raise AttributeError(n)
        return lambda *a: f(self, *a)


NSF = {'line': {}, 'label': {}, 'box': {}, 'table': {}}


def mk_new(reg, kind):
    names = NEWARGS[kind]; dflt = DEFAULTS[kind]

    def new(*a, **kw):
        d = dict(dflt)
        for k, v in zip(names, a): d[k] = v
        d.update(kw)
        if kind == 'table': d['cells'] = {}
        return Obj(reg, kind, d)
    return new


def mk_set(*keys):
    def f(o, *v):
        if o is None or isinstance(o, float): return
        for k, x in zip(keys, v): o.d[k] = x
        o.t()
    return f


def mk_get(key):
    def f(o):
        if o is None or isinstance(o, float): return None
        return o.d.get(key)
    return f


def odel(o):
    if o is None or isinstance(o, float): return
    o.kill()


def setup_drawing(ns_line, ns_label, ns_box, ns_table, reg):
    L = NSF['line']
    L.update(set_xy1=mk_set('x1', 'y1'), set_xy2=mk_set('x2', 'y2'), set_x1=mk_set('x1'), set_x2=mk_set('x2'), set_y1=mk_set('y1'),
             set_y2=mk_set('y2'), set_color=mk_set('color'), set_style=mk_set('style'), set_width=mk_set('width'),
             set_extend=mk_set('extend'), set_xloc=mk_set('x1', 'x2', 'xloc'), get_x1=mk_get('x1'), get_x2=mk_get('x2'),
             get_y1=mk_get('y1'), get_y2=mk_get('y2'), delete=odel)
    B = NSF['label']
    B.update(set_xy=mk_set('x', 'y'), set_x=mk_set('x'), set_y=mk_set('y'), set_text=mk_set('text'), set_textcolor=mk_set('textcolor'),
             set_color=mk_set('color'), set_style=mk_set('style'), set_size=mk_set('size'), set_tooltip=mk_set('tooltip'),
             set_textalign=mk_set('textalign'), set_text_font_family=mk_set('text_font_family'), set_xloc=mk_set('x', 'xloc'),
             set_yloc=mk_set('yloc'), get_x=mk_get('x'), get_y=mk_get('y'), get_text=mk_get('text'), delete=odel)
    X = NSF['box']
    X.update(set_left=mk_set('left'), set_right=mk_set('right'), set_top=mk_set('top'), set_bottom=mk_set('bottom'),
             set_lefttop=mk_set('left', 'top'), set_rightbottom=mk_set('right', 'bottom'), set_bgcolor=mk_set('bgcolor'),
             set_border_color=mk_set('border_color'), set_border_width=mk_set('border_width'),
             set_border_style=mk_set('border_style'), set_extend=mk_set('extend'), set_text=mk_set('text'),
             set_text_color=mk_set('text_color'), set_text_size=mk_set('text_size'), set_text_halign=mk_set('text_halign'),
             set_text_valign=mk_set('text_valign'), set_text_wrap=mk_set('text_wrap'),
             set_text_font_family=mk_set('text_font_family'), get_left=mk_get('left'), get_right=mk_get('right'),
             get_top=mk_get('top'), get_bottom=mk_get('bottom'), delete=odel)

    def cell(t, col, row, *a, **kw):
        if t is None: return
        c = dict(CELLDEF)
        for k, v in zip(CELLARGS, a): c[k] = v
        c.update(kw)
        t.d['cells'][(col, row)] = c
        t.t()

    def tclear(t, *a):
        if t is None: return
        t.d['cells'].clear(); t.t()
    T = NSF['table']
    T.update(cell=cell, delete=odel, clear=tclear)
    for ns, kind in ((ns_line, 'line'), (ns_label, 'label'), (ns_box, 'box'), (ns_table, 'table')):
        ns.new = mk_new(reg, kind)
        for k, f in NSF[kind].items(): setattr(ns, k, f)


# ------------------------------------------------------------------------------------------------ arrays / maps
class PArr(list):
    def push(self, v): self.append(v)
    def unshift(self, v): self.insert(0, v)
    def get(self, i): return self[i]
    def set(self, i, v): self[i] = v
    def size(self): return len(self)
    def shift(self): return self.pop(0)
    def remove(self, i): return list.pop(self, i)
    def first(self): return self[0]
    def last(self): return self[-1]
    def includes(self, v): return v in self
    def copy(self): return PArr(self)
    def indexof(self, v): return self.index(v) if v in self else -1
    def lastindexof(self, v): return len(self) - 1 - self[::-1].index(v) if v in self else -1
    def slice(self, i, j): return PArr(self[i:j])
    def sum(self): return sum(self)
    def avg(self): return sum(self) / len(self) if self else NAN
    def max(self): return max(self) if self else NAN
    def min(self): return min(self) if self else NAN
    def fill(self, v, a=0, b=None):
        for i in range(a, len(self) if b is None else b): self[i] = v
    def concat(self, o): self.extend(o); return self


class PMap(dict):
    pass


class NS:
    pass


class CallNS:
    def __call__(self, x): return x


def mk_array():
    a = NS()
    def new(n=0, v=None): return PArr([v] * n)
    a.new = new
    for k in ('new_float', 'new_int', 'new_bool', 'new_string', 'new_line', 'new_label', 'new_box', 'new_color', 'new_table'):
        setattr(a, k, new)
    a.from_ = lambda *x: PArr(x)
    a.push = lambda x, v: x.append(v)
    a.unshift = lambda x, v: x.insert(0, v)
    a.get = lambda x, i: x[i]
    def aset(x, i, v): x[i] = v
    a.set = aset
    a.size = len
    a.pop = lambda x: list.pop(x)
    a.shift = lambda x: list.pop(x, 0)
    a.remove = lambda x, i: list.pop(x, i)
    a.clear = lambda x: x.clear()
    a.insert = lambda x, i, v: x.insert(i, v)
    a.copy = lambda x: PArr(x)
    a.slice = lambda x, i, j: PArr(x[i:j])
    a.includes = lambda x, v: v in x
    import bisect
    a.binary_search_leftmost = lambda x, v: bisect.bisect_right(x, v) - 1
    a.indexof = lambda x, v: x.index(v) if v in x else -1
    a.first = lambda x: x[0]
    a.last = lambda x: x[-1]
    a.sum = lambda x: sum(x)
    a.max = lambda x: max(x)
    a.min = lambda x: min(x)
    a.avg = lambda x: sum(x) / len(x) if x else NAN
    a.lastindexof = lambda x, v: PArr.lastindexof(x, v)
    a.fill = lambda x, v, i=0, j=None: PArr.fill(x, v, i, j)
    a.concat = lambda x, y: PArr.concat(x, y)
    return a


def mk_map():
    m = NS()
    m.new = lambda: PMap()
    def put(x, k, v):
        old = x.get(k); x[k] = v; return old
    m.put = put
    m.get = lambda x, k: x.get(k)
    m.contains = lambda x, k: k in x
    m.remove = lambda x, k: x.pop(k, None)
    m.size = len
    m.keys = lambda x: PArr(x.keys())
    m.values = lambda x: PArr(x.values())
    m.clear = lambda x: x.clear()
    return m


# ------------------------------------------------------------------------------------------------ the environment
def fmtnum(v, f):
    if isna(v): return 'NaN'
    if f == 'MINTICK': return '%.2f' % v
    if '.' in f:
        dec = f.split('.', 1)[1]
        mx, mn = len(dec), dec.count('0')
    else:
        mx = mn = 0
    s = '%.*f' % (mx, v)
    if mx > mn and '.' in s:
        s = s.rstrip('0')
        if s.endswith('.'): s = s[:-1]
        if mn and '.' not in s: s += '.' + '0' * mn
    if s in ('-0', '-0.0'): s = s[1:]
    return s


def tostring(v, f=None):
    if f is not None and not isinstance(v, str) and v is not None and not isinstance(v, bool):
        return fmtnum(v, f)
    if v is None: return 'NaN'
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, int): return str(v)
    if isinstance(v, float):
        if v != v: return 'NaN'
        if v == int(v) and abs(v) < 1e15: return str(int(v))
        return repr(v)
    return str(v)


def parse_tz(z):
    if z in ('', None): z = 'America/New_York'
    if z in ('UTC', 'GMT', 'Etc/UTC'): return datetime.timezone.utc
    m = re.match(r'^(?:UTC|GMT)([+-])(\d{1,2})(?::?(\d{2}))?$', z)
    if m:
        s = 1 if m.group(1) == '+' else -1
        return datetime.timezone(s * datetime.timedelta(hours=int(m.group(2)), minutes=int(m.group(3) or 0)))
    if z == 'Exchange': z = 'America/New_York'
    return ZoneInfo(z)


class TimeVal(int):
    env = None

    def __new__(cls, v, env):
        x = int.__new__(cls, v); x.env = env; return x

    def __call__(self, tf=None, ses=None, tz=None):
        return self.env.time_fn(tf, ses, tz)


class Env:
    def __init__(self, prog, data, ovr, live, newfmt):
        self.prog, self.data, self.ovr, self.live = prog, data, ovr, live
        self.newfmt = newfmt
        self.reg = Reg()
        self.stk = []
        self.vstore = {}
        self.sstore = {}
        self.tastore = {}
        self.alerts = []
        self.aconds = []
        self.plots = []
        self.i = 0
        self.tzc = {}
        self.loc_cache = {}
        g = {}
        self.g = g
        line, label, box, table = CallNS(), CallNS(), CallNS(), CallNS()
        line.style_solid, line.style_dotted, line.style_dashed = 'solid', 'dotted', 'dashed'
        line.style_arrow_left, line.style_arrow_right, line.style_arrow_both = 'aleft', 'aright', 'aboth'
        label.style_none, label.style_label_down, label.style_label_up = 'none', 'down', 'up'
        label.style_label_left, label.style_label_right, label.style_label_center = 'left', 'right', 'center'
        label.style_text_outline = 'outline'
        setup_drawing(line, label, box, table, self.reg)

        class Color:
            def __getattr__(s, n): return (n, 0)
            def __call__(s, x): return x
            def new(s, c, t):
                if c is None: return None
                return (c[0] if isinstance(c, tuple) else c, t)
            def t(s, c): return None if c is None else c[1]
        size = NS(); size.auto, size.tiny, size.small, size.normal, size.large, size.huge = 'auto', 'tiny', 'small', 'normal', 'large', 'huge'
        yloc = NS(); yloc.price, yloc.belowbar, yloc.abovebar = 'price', 'below', 'above'
        xloc = NS(); xloc.bar_index, xloc.bar_time = 'bi', 'bt'
        extend = NS(); extend.right, extend.none, extend.left, extend.both = 'right', 'none', 'left', 'both'
        text = NS()
        text.align_left, text.align_center, text.align_right, text.align_top, text.align_bottom = 'left', 'center', 'right', 'top', 'bottom'
        text.wrap_none, text.wrap_auto = 'none', 'auto'
        font = NS(); font.family_default, font.family_monospace = 'default', 'mono'
        position = NS()
        for p in ('top_left', 'top_center', 'top_right', 'middle_left', 'middle_center', 'middle_right', 'bottom_left', 'bottom_center',
                  'bottom_right'):
            setattr(position, p, p)
        display = NS(); display.data_window, display.all, display.none = 'dw', 'all', 'none'
        envself = self

        class AlertNS:
            freq_once_per_bar, freq_once_per_bar_close, freq_all = 'opb', 'opbc', 'all'

            def __call__(s, msg, freq='opb'):
                envself.alerts.append((msg, freq))
        alert = AlertNS()
        barmerge = NS(); barmerge.lookahead_on, barmerge.lookahead_off, barmerge.gaps_on, barmerge.gaps_off = 'lon', 'loff', 'gon', 'goff'
        fmt = NS(); fmt.mintick = 'MINTICK'
        math = NS()

        def mm(f):
            def h(*a):
                if any(x is None for x in a): return None
                if any(isinstance(x, float) and x != x for x in a): return NAN
                return f(*a)
            return h
        math.max, math.min, math.abs = mm(max), mm(min), mm(abs)
        math.avg = mm(lambda *a: sum(a) / len(a))
        math.floor = lambda x: None if x is None else (NAN if x != x else int(_m.floor(x)))
        math.ceil = lambda x: None if x is None else (NAN if x != x else int(_m.ceil(x)))

        def rnd(x, p=None):
            if x is None: return None
            if x != x: return NAN
            if p is None: return int(_m.floor(abs(x) + 0.5)) * (1 if x >= 0 else -1)
            k = 10 ** p
            return _m.floor(abs(x) * k + 0.5) / k * (1 if x >= 0 else -1)
        math.round = rnd
        math.pow = lambda a, b: a ** b
        math.sqrt = lambda a: _m.sqrt(a)
        math.sign = lambda a: (a > 0) - (a < 0)
        st = NS()
        st.tostring = tostring
        st.length = len
        st.substring = lambda s, a, b=None: s[a:b]
        st.pos = lambda s, p: (s.find(p) if p in s else None)
        st.tonumber = lambda s: (float(s) if re.match(r'^\s*-?\d+(\.\d*)?\s*$', s or '') else None)
        st.contains = lambda s, p: p in s
        st.startswith = lambda s, p: s.startswith(p)
        inp = NS()
        for k in ('bool', 'int', 'float', 'string', 'session', 'color', 'timeframe', 'source', 'price', 'text_area', 'symbol'):
            setattr(inp, k, lambda d, *a, **kw: d)
        tfm = NS()
        cs = data.cs
        tfm.period = {60: '1', 300: '5', 900: '15', 1800: '30', 3600: '60', 14400: '240', 86400: '1D', 604800: '1W', 2628000: '1M'}[cs]
        tfm.multiplier = cs // 60 if cs < 3600 else cs // 60
        tfm.isminutes = True; tfm.isseconds = False; tfm.isdaily = False; tfm.isweekly = False; tfm.ismonthly = False
        tfm.isintraday = True; tfm.isdwm = False
        tfm.in_seconds = lambda tf=None: cs if tf is None else TFSEC[tf]
        sym = NS(); sym.ticker = 'XAUUSD'; sym.tickerid = 'OANDA:XAUUSD'; sym.timezone = 'America/New_York'; sym.mintick = 0.01
        sym.type = 'cfd'; sym.currency = 'USD'; sym.basecurrency = 'XAU'; sym.pointvalue = 1.0
        bs = NS(); bs.isconfirmed = True; bs.isfirst = False; bs.islast = False; bs.isrealtime = False; bs.isnew = True
        bs.ishistory = True
        self.bs = bs
        ta = NS()

        def pint(x):
            if x is None: return None
            if isinstance(x, float) and x != x: return NAN
            return int(x)

        def pfloat(x):
            return None if x is None else float(x)

        def rng(a, b):
            if a is None or b is None or a != a or b != b: raise ValueError('na loop bound')
            a, b = int(a), int(b)
            return range(a, b + 1) if a <= b else range(a, b - 1, -1)

        class UDT:
            _f = []

            def __init__(s, *a, **kw):
                for i, (n, d) in enumerate(s._f):
                    setattr(s, n, a[i] if i < len(a) else kw.get(n, d))

            def copy(s):
                c = object.__new__(type(s)); c.__dict__.update(s.__dict__); return c

        g.update(line=line, label=label, box=box, table=table, color=Color(), size=size, yloc=yloc, xloc=xloc, extend=extend,
                 text=text, font=font, position=position, display=display, alert=alert, barmerge=barmerge, format=fmt, math=math,
                 str=st, input=inp, timeframe=tfm, syminfo=sym, barstate=bs, ta=ta, array=mk_array(), map=mk_map(),
                 UDT=UDT, rng=rng, pint=pint, pfloat=pfloat, na=isna, nz=lambda x, y=0: y if isna(x) else x,
                 H=self.hist, __sdiv=lambda a, b: float('nan') if (isna(a) or isna(b) or b == 0) else a / b, request_security=self.rsec, __vinit=self.vinit, __vset=self.vset, __ser=self.ser, __hs=self.hs,
                 dayofmonth=lambda t, tz=None: self.loc(t, tz).day, month=lambda t, tz=None: self.loc(t, tz).month,
                 year=lambda t, tz=None: self.loc(t, tz).year, hour=lambda t, tz=None: self.loc(t, tz).hour,
                 minute=lambda t, tz=None: self.loc(t, tz).minute,
                 dayofweek=lambda t, tz=None: (self.loc(t, tz).isoweekday() % 7) + 1,
                 alertcondition=lambda c, title=None, message=None: self.aconds.append((title, bool(c))),
                 plot=lambda v, *a, **kw: self.plots.append(('plot', norm(v))),
                 bgcolor=lambda c, *a, **kw: self.plots.append(('bg', norm(c))),
                 )
        for nm in ('change', 'sma', 'stdev', 'pivothigh', 'pivotlow', 'crossover', 'crossunder'):
            g['__ta_' + nm] = getattr(self, 'ta_' + nm)
        for k, fn in prog.sites.items():
            g['__cs_%d' % k] = self.mk_cs(k, fn)
        g['f_tfPack_stub'] = None

    # ---- call-site state
    def mk_cs(self, site, fname):
        g = self.g; stk = self.stk

        def w(*a, **k):
            stk.append(site)
            try:
                return g[fname](*a, **k)
            finally:
                stk.pop()
        return w

    def vinit(self, vid, thunk):
        key = (tuple(self.stk), vid)
        st = self.vstore
        if key in st: return st[key]
        v = thunk(); st[key] = v
        return v

    def vset(self, vid, v):
        self.vstore[(tuple(self.stk), vid)] = v

    def ser(self, sid, v):
        key = (tuple(self.stk), sid)
        d = self.sstore.get(key)
        if d is None: d = self.sstore[key] = {}
        d[self.i] = v
        if len(d) > 600:
            for b in sorted(d)[:100]: del d[b]
        return v

    def hs(self, sid, j):
        d = self.sstore.get((tuple(self.stk), sid))
        if d is None: return NAN
        return d.get(self.i - int(j), NAN)

    # ---- ta
    def tas(self, site):
        key = (tuple(self.stk), site)
        s = self.tastore.get(key)
        if s is None:
            s = self.tastore[key] = {'bar': -1, 'h': []}
        if s['bar'] != self.i:
            s['bar'] = self.i
            s['new'] = True
        else:
            s['new'] = False
        return s

    def push(self, s, v, keep=400):
        h = s['h']
        if s['new']:
            h.append(v)
            if len(h) > keep: del h[0]
        else:
            h[-1] = v
        return h

    def ta_change(self, site, x, n=1):
        s = self.tas(site); h = self.push(s, x)
        if len(h) <= n: return 0
        p = h[-1 - n]
        if isna(x) or isna(p): return 0
        return x - p

    def ta_sma(self, site, x, n):
        s = self.tas(site); h = self.push(s, x)
        if len(h) < n: return NAN
        w = h[-n:]
        if any(isna(v) for v in w): return NAN
        return sum(w) / n

    def ta_stdev(self, site, x, n):
        s = self.tas(site); h = self.push(s, x)
        if len(h) < n: return NAN
        w = h[-n:]
        if any(isna(v) for v in w): return NAN
        mu = sum(w) / n
        return _m.sqrt(sum((v - mu) ** 2 for v in w) / n)

    def ta_pivothigh(self, site, x, l, r):
        s = self.tas(site); h = self.push(s, x)
        if len(h) < l + r + 1: return NAN
        c = h[-1 - r]
        if isna(c): return NAN
        for v in h[-1 - r - l:-1 - r] + h[-r:]:
            if isna(v) or v >= c: return NAN
        return c

    def ta_pivotlow(self, site, x, l, r):
        s = self.tas(site); h = self.push(s, x)
        if len(h) < l + r + 1: return NAN
        c = h[-1 - r]
        if isna(c): return NAN
        for v in h[-1 - r - l:-1 - r] + h[-r:]:
            if isna(v) or v <= c: return NAN
        return c

    def ta_crossover(self, site, a, b):
        s = self.tas(site); h = self.push(s, (a, b))
        if len(h) < 2: return False
        (pa, pb), (ca, cb) = h[-2], h[-1]
        if any(isna(v) for v in (pa, pb, ca, cb)): return False
        return ca > cb and pa <= pb

    def ta_crossunder(self, site, a, b):
        s = self.tas(site); h = self.push(s, (a, b))
        if len(h) < 2: return False
        (pa, pb), (ca, cb) = h[-2], h[-1]
        if any(isna(v) for v in (pa, pb, ca, cb)): return False
        return ca < cb and pa >= pb

    # ---- time
    def loc(self, t, tz):
        if tz not in self.tzc: self.tzc[tz] = parse_tz(tz)
        key = (t, tz)
        r = self.loc_cache.get(key)
        if r is None:
            r = datetime.datetime.fromtimestamp(t / 1000.0, self.tzc[tz])
            if len(self.loc_cache) > 50000: self.loc_cache.clear()
            self.loc_cache[key] = r
        return r

    def time_fn(self, tf, ses, tz):
        i = self.i; d = self.data
        t = d.TMl[i]
        if ses is None:
            if tf is None or tf == d_period(d): return t
            return d.tfdata(tf)['cb'][i]
        # session check (bar open time inside the session window, end exclusive)
        lt = self.loc(t, tz)
        m = re.match(r'^(\d\d)(\d\d)-(\d\d)(\d\d)(?::(\d+))?$', ses)
        a = int(m.group(1)) * 60 + int(m.group(2)); b = int(m.group(3)) * 60 + int(m.group(4))
        x = lt.hour * 60 + lt.minute
        if m.group(5):
            dw = (lt.isoweekday() % 7) + 1
            if str(dw) not in m.group(5): return None
        if a == b: inside = True
        elif a < b: inside = a <= x < b
        else: inside = x >= a or x < b
        return t if inside else None

    # ---- history / security
    def hist(self, s, j):
        i = self.i - int(j)
        if i < 0: return NAN
        d = self.data
        return {'open': d.Ol, 'high': d.Hl, 'low': d.Ll, 'close': d.Cl, 'volume': d.Vl, 'time': d.TMl, 'hlcc4': d.HLl, 'hl2': d.H2l,
                'hlc3': d.H3l, 'ohlc4': d.O4l}[s][i]

    def rsec(self, sym, tf, fn, lookahead=None, gaps=None, calc_bars_count=None):
        d = self.data; i = self.i
        nm = set(fn.__code__.co_names)
        nm |= {self.prog.sites[int(x[5:])] for x in list(nm) if x.startswith('__cs_')}
        if 'f_hs' in nm: return self.hsf(tf, d.tfdata(tf)['k'][i])
        if 'f_tfPack' in nm:
            r = d.tfdata(tf)
            key = r['cb'][i]
            hsh = hashlib.md5(('%s|%d' % (tf, key)).encode()).digest()
            tr, ev, inn, nn = hsh[0] % 3 - 1, hsh[1] % 5, hsh[2] % 3 - 1, hsh[3] % 3 - 1
            return (tr, inn, nn) if self.newfmt else (tr, ev, inn, nn)
        r = d.tfdata(tf)
        k = r['k'][i]
        g = self.g
        save = (g['H'], g['S_open'], g['S_high'], g['S_low'], g['S_close'])
        def hh(s, j, k=k, r=r):
            q = k - int(j)
            if q < 0: return NAN
            return {'open': r['o'], 'high': r['h'], 'low': r['l'], 'close': r['c'], 'volume': r['v'], 'time': r['t']}[s][q]
        g['H'] = hh
        g['S_open'], g['S_high'], g['S_low'], g['S_close'] = r['o'][k], r['h'][k], r['l'][k], r['c'][k]
        try:
            return fn()
        finally:
            g['H'], g['S_open'], g['S_high'], g['S_low'], g['S_close'] = save

    # ---- one bar
    def setbar(self, i, n):
        d = self.data; g = self.g
        self.i = i
        g['bar_index'] = i
        g['last_bar_index'] = i if self.live else n - 1
        g['S_time'] = TimeVal(d.TMl[i], self)
        g['S_open'], g['S_high'], g['S_low'], g['S_close'] = d.Ol[i], d.Hl[i], d.Ll[i], d.Cl[i]
        g['S_volume'] = d.Vl[i]; g['S_hlcc4'] = d.HLl[i]; g['S_hl2'] = d.H2l[i]; g['S_hlc3'] = d.H3l[i]; g['S_ohlc4'] = d.O4l[i]
        bs = self.bs
        bs.isfirst = i == 0
        bs.islast = self.live or i == n - 1
        bs.isrealtime = self.live
        bs.ishistory = not self.live
        self.alerts = []; self.aconds = []; self.plots = []

    def first(self):
        g = self.g
        for kind, name, src, f, code in self.prog.items:
            exec(code, g)
            if kind == 'input':
                nm = re.match(r'^(?:\w+\s+)?(\w+)\s*=', f).group(1)
                if nm in self.ovr: g[nm] = self.ovr[nm]
        per = [it for it in self.prog.items if it[0] == 'run']
        self.per = compile('\n'.join(it[2] for it in per), self.prog.tag, 'exec')

    def step(self, i, n):
        self.setbar(i, n)
        if i == 0:
            self.first()
        else:
            exec(self.per, self.g)
        self.reg.gc()


def d_period(d):
    return {60: '1', 300: '5', 900: '15', 1800: '30', 3600: '60', 14400: '240', 86400: '1D', 604800: '1W', 2628000: '1M'}[d.cs]


# ------------------------------------------------------------------------------------------------ comparing
SIMPLE = (int, float, str, bool, type(None))


def simple_globals(g):
    out = {}
    for k, v in g.items():
        if k.startswith('__') or k in ('S_time',): continue
        if isinstance(v, SIMPLE): out[k] = norm(v)
    return out


def udt_state(o, depth=0):
    if o is None: return None
    if depth > 2: return '...'
    if isinstance(o, SIMPLE): return norm(o)
    if hasattr(o, '_f'):
        return tuple((n, udt_state(getattr(o, n), depth + 1)) for n, _ in o._f
                     if not isinstance(getattr(o, n), (Obj, list)))
    return type(o).__name__


TIER_OLD = ('Trend', 'AncB')
LV = ('P', 'B', 'Born', 'Swp', 'SwpB', 'SwpT', 'Ref', 'IdmP', 'IdmHit')
LVN = ('p', 'b', 'born', 'swp', 'swpB', 'swpT', 'ref', 'idmP', 'idmHit')


def tiers(g, new):
    out = []
    if new:
        for t in (g['tI'], g['tN']):
            out.append((t.tr, t.anc) + tuple(tuple(norm(getattr(x, f)) for f in LVN) for x in (t.c, t.f)) + (norm(t.hi), norm(t.lo)))
    else:
        for k in ('i', 'n'):
            out.append((g[k + 'Trend'], g[k + 'AncB']) + tuple(tuple(norm(g[k + s + f]) for f in LV) for s in ('Ceil', 'Flor'))
                       + (norm(g[k + 'RunHi']), norm(g[k + 'RunLo'])))
    return tuple(out)


def run(cs, n0, n, ovr, live, old_path, new_path, quiet=False, maxrep=4, ignore=(), ovr2=None):
    d = Data(cs, n0, n)
    progs = [Prog(old_path, 'OLD'), Prog(new_path, 'NEW')]
    envs = [Env(progs[0], d, ovr, live, True), Env(progs[1], d, ovr if ovr2 is None else ovr2, live, True)]
    nrep = 0
    bad = 0
    common = None
    tstart = _tm.time()
    first_diff = {}
    nal = 0; nac = 0
    for i in range(n):
        for k, e in enumerate(envs):
            try:
                e.step(i, n)
            except Exception as ex:
                print('bar', i, e.prog.tag, 'ERROR', repr(ex))
                import traceback; traceback.print_exc()
                return dict(error=True, bar=i)
        A, B = envs
        nal += len(A.alerts); nac += sum(1 for _, c in A.aconds if c)
        diffs = []
        # drawings
        for kind in ('line', 'label', 'box', 'table'):
            oa, ob = A.reg.objs[kind], B.reg.objs[kind]
            if len(oa) != len(ob): diffs.append(('count', kind, len(oa), len(ob)))
            idx = A.reg.touched[kind] | B.reg.touched[kind]
            for j in sorted(idx):
                sa = oa[j].snap() if j < len(oa) else None
                sb = ob[j].snap() if j < len(ob) else None
                if sa != sb:
                    if kind == 'table' and os.environ.get('CELLS'):
                        def _c(s):
                            for k, v in s[2]:
                                if k == 'cells': return dict(v)
                            return {}
                        ca, cb2 = _c(sa), _c(sb)
                        for pos in sorted(set(ca) | set(cb2)):
                            if ca.get(pos) != cb2.get(pos):
                                ta = dict(ca.get(pos, ())).get('text'); tb = dict(cb2.get(pos, ())).get('text')
                                print('CELL', i, pos, ta, '->', tb, flush=True)
                    diffs.append(('obj', kind, j, sa, sb)); break
            A.reg.touched[kind].clear(); B.reg.touched[kind].clear()
        if sorted(A.alerts) != sorted(B.alerts): diffs.append(('alerts', A.alerts, B.alerts))
        if A.plots != B.plots: diffs.append(('plots', A.plots, B.plots))
        ga, gb = simple_globals(A.g), simple_globals(B.g)
        if common is None:
            common = sorted((set(ga) & set(gb)) - set(ignore))
        cd = [k for k in common if ga.get(k) != gb.get(k)]
        if cd: diffs.append(('globals', [(k, ga.get(k), gb.get(k)) for k in cd[:6]]))
        ta_, tb_ = tiers(A.g, True), tiers(B.g, True)
        if ta_ != tb_: diffs.append(('tiers', ta_, tb_))
        if diffs:
            bad += 1
            for x in diffs:
                first_diff.setdefault(x[0], i)
            if nrep < maxrep and not quiet:
                nrep += 1
                print('DIFF bar %d (t %d):' % (i, d.Tl[i]))
                for x in diffs[:4]: print('   ', str(x)[:1500])
    nobj = {k: len(envs[0].reg.objs[k]) for k in ('line', 'label', 'box', 'table')}
    live_n = {k: envs[0].reg.nlive[k] for k in ('line', 'label', 'box')}
    # final full check of every object
    fin = 0
    for kind in ('line', 'label', 'box', 'table'):
        for x, y in zip(envs[0].reg.objs[kind], envs[1].reg.objs[kind]):
            if x.snap() != y.snap(): fin += 1
    from collections import Counter
    lab = Counter()
    for o in envs[0].reg.objs['label']:
        tx = o.d.get('text') or ''
        lab[re.sub(r'[\d.,%()]+', '#', tx)[:14]] += 1
    bx = Counter()
    for o in envs[0].reg.objs['box']:
        tx = o.d.get('text') or ''
        bx[re.sub(r'[\d.,%()]+', '#', tx)[:14]] += 1
    return dict(error=False, bad=bad, first=first_diff, labels=dict(lab.most_common(25)), boxes=dict(bx.most_common(12)), nobj=nobj, live=live_n, final_diff=fin, secs=_tm.time() - tstart,
                nglob=len(common or []), alerts=nal, aconds=nac)


if __name__ == '__main__':
    import json
    cs = int(sys.argv[1]); n0 = int(sys.argv[2]); n = int(sys.argv[3]); live = sys.argv[4] == 'live'
    ovr = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    old = os.environ.get('OLD', os.path.join(HERE, '..', 'merge', 'final.txt'))
    new = os.environ.get('NEW', os.path.join(HERE, 'f3b.txt'))
    r = run(cs, n0, n, ovr, live, old, new, ignore=tuple(x for x in os.environ.get("IGN", "").split(",") if x))
    print(json.dumps(r))
