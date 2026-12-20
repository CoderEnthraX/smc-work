# indep.py - the strategy's rules written again in plain Python (test only), from the agreed rules, NOT from the Pine code:
# zones per timeframe, retracement / with-trend setups, watched legs, POI scan, taps, the CHOCH chain, entries A-G, stop /
# target, one trade per setup, one direction, close and reverse, sizing, floor, loss pause, daily limit, time exits,
# TheConnector messages. Structure input = ref.py (the SMC file + the next-timeframe oracle + the timing model).
import math, datetime
from zoneinfo import ZoneInfo
import sfsrun as S
import ref as R

IST = ZoneInfo('Asia/Kolkata')
NYZ = ZoneInfo('America/New_York')
ALN = (-1, 0, 0, 1, 2, 3, 4, 5)
LVT = (0, 1, 1, 2, 2, 2, 0, 1, 2)
TYN = ('A', 'B', 'C', 'D', 'E', 'F', 'G0', 'G1', 'G2')
TFN = ('1m', '5m', '15m', '1h', '4h', '1D', '1W', '1M')
TFI = {s: i for i, s in enumerate(TFN)}


def b36(n):
    v = n % 46656
    s = ''
    for _ in range(3):
        s = '0123456789abcdefghijklmnopqrstuvwxyz'[v % 36] + s
        v //= 36
    return s


def fmt_tick(x):
    return '%.2f' % (math.floor(x / 0.01 + 0.5) * 0.01)


def fmt_vol(x):
    s = ('%.8f' % x).rstrip('0').rstrip('.')
    return s if s else '0'


# ------------------------------------------------------------------------------------------------ zones
class Zone:
    __slots__ = ('top', 'bot', 'd', 'kind', 'k', 't0', 'ref', 'ext', 'seq')

    def __init__(self, top, bot, d, kind, k, t0, ref, ext, seq):
        self.top, self.bot, self.d, self.kind, self.k, self.t0, self.ref, self.ext, self.seq = top, bot, d, kind, k, t0, ref, ext, seq

    def key(self):
        return (self.top, self.bot, self.d, self.kind, self.k, self.t0)


class Zones:
    """FVG = gap between candle 1 and 3; OB = candle 1's range (first gap of a move, or candle 1 has the opposite colour);
    closed through on its own timeframe: FVG -> inverse FVG (other side), OB -> mitigation block if its move did not take
    the swing before it (else dropped), inverse FVG / mitigation block -> dropped; the newest cap per kind and side"""

    def __init__(self, k, cap):
        self.k = k; self.cap = cap; self.z = []; self.c = []; self.n = -1; self.pB = self.pS = False
        self.sh = []; self.sl = []     # minor swings (price, candle number), newest 10
        self.seq = 0

    def _trim(self, kind, d):
        zs = [z for z in self.z if z.kind == kind and z.d == d]
        if len(zs) > self.cap:
            zs.sort(key=lambda z: (z.t0, z.seq))
            drop = set(id(z) for z in zs[:len(zs) - self.cap])
            self.z = [z for z in self.z if id(z) not in drop]

    def step(self, o, h, l, c, t):
        self.n += 1
        changed = False
        keep = []
        for z in self.z:
            if z.kind == 1:
                z.ext = max(z.ext, h) if z.d == 1 else min(z.ext, l)
            through = c < z.bot if z.d == 1 else c > z.top
            if not through:
                keep.append(z); continue
            changed = True
            if z.kind == 0:
                z.kind = 2; z.d = -z.d; z.t0 = t; keep.append(z)
            elif z.kind == 1 and (z.ref is None or (z.ext < z.ref if z.d == 1 else z.ext > z.ref)):
                z.kind = 3; z.d = -z.d; z.t0 = t; keep.append(z)
        self.z = keep
        if changed:
            for kind in (2, 3):
                for d in (1, -1): self._trim(kind, d)
        self.c.append((o, h, l, c))
        if len(self.c) > 3: self.c.pop(0)
        if len(self.c) == 3:
            (o0, h0, l0, c0), (o1, h1, l1, c1) = self.c[0], self.c[1]
            if h1 > h0 and h1 > h:
                self.sh.append((h1, self.n - 1)); self.sh = self.sh[-10:]
            if l1 < l0 and l1 < l:
                self.sl.append((l1, self.n - 1)); self.sl = self.sl[-10:]
            bu = l > h0; be = h < l0

            def last_before(lst, nb):
                for p, b in reversed(lst):
                    if b < nb: return p
                return None
            if bu:
                self.seq += 1; self.z.append(Zone(l, h0, 1, 0, self.k, t, None, None, self.seq)); self._trim(0, 1)
                if not self.pB or c0 < o0:
                    self.seq += 1
                    self.z.append(Zone(h0, l0, 1, 1, self.k, t, last_before(self.sh, self.n - 2), max(h1, h), self.seq)); self._trim(1, 1)
            if be:
                self.seq += 1; self.z.append(Zone(l0, h, -1, 0, self.k, t, None, None, self.seq)); self._trim(0, -1)
                if not self.pS or c0 > o0:
                    self.seq += 1
                    self.z.append(Zone(h0, l0, -1, 1, self.k, t, last_before(self.sl, self.n - 2), min(l1, l), self.seq)); self._trim(1, -1)
            self.pB = bu; self.pS = be


# ------------------------------------------------------------------------------------------------ setups
class Watch:
    def __init__(self, lv):
        self.lv = lv; self.on = False; self.k = -1; self.d = 0; self.t0 = None
        self.S = self.X = self.ln = self.T = None; self.Tf = False
        self.tap = [None] * 8; self.nA = [None] * 8
        self.lp = None    # (near edge, top, bot, tf, t0, kind)

    def start(self, k, d, t):
        self.on = True; self.k = k; self.d = d; self.t0 = t
        self.tap = [None] * 8; self.nA = [None] * 8; self.lp = None

    def stop(self):
        self.on = False; self.nA = [None] * 8; self.lp = None


class Setup:
    def __init__(self, kind):
        self.kind = kind; self.on = False; self.d = 0; self.uid = 0; self.armed = False; self.trades = 0
        self.done = [False] * 9; self.spent = [False] * 9
        self.w = [Watch(0), Watch(1), Watch(2)]; self.dNow = False; self.t0 = None


class Model:
    def __init__(self, P, d, kS, views, pends, events, cand):
        """P = settings; views[k][j] = (tr, ceiling, floor, hi, lo) of engine k after chart bar j; pends[k][j]; events[j] =
        [(k, d, kind, strong, t)]; cand[p] = candles of timeframe p with their completion (bar, step)"""
        self.P = P; self.d = d; self.kS = kS; self.views = views; self.pends = pends; self.events = events
        self.hI = TFI[P['iHtf']]; self.mI = TFI[P['iMtf']]
        self.zs = {p: Zones(p, P['iZCap']) for p in range(kS, 8)}
        self.done_at = {}
        for p in range(kS, 8):
            for c in cand[p]:
                if c['at'] is not None: self.done_at.setdefault(c['at'][0], []).append((c['at'][1], p, c))
        self.R = Setup(0); self.W = Setup(1); self.uidc = 0
        self.htr = 0
        self.br = S.Broker(P.get('comm', 0.13))
        self.lo = []       # waiting orders: dict(id, su, uid, ty, d, sl, tp, fx)
        self.tags = {}; self.ser = 0; self.ncF = 0; self.fills = 0
        # money
        self.eqHi = 10000.0; self.nc = 0; self.run = 0; self.pause = 0; self.pToday = False; self.psDay = False
        self.day0 = 10000.0; self.dkL = None; self.pc = None
        self.labels = []
        self.ENT = [P['iEA'], P['iEB'], P['iEC'], P['iED'], P['iEE'], P['iEF'], P['iEG0'], P['iEG1'], P['iEG2']]
        tk = 'XAUUSD'
        self.PIP = P['iPip'] if P['iPip'] > 0 else 0.1
        self.TGL = {'Lower leg': 2, 'Middle leg': 1}.get(P['iTgL'], 0)
        self.TGM = {'Structure': 0, 'R multiple': 1}.get(P['iTgM'], 2)

    # --- the structure of engine k now (after this bar)
    def view(self, k, j):
        v = self.views[k][j]
        return v if v is not None else R.INIT_VIEW

    # --- one setup event
    def label(self, j, tx):
        self.labels.append((j, tx))

    def su_new(self, s, d, k, t, armed):
        self.uidc += 1
        s.on = True; s.d = d; s.uid = self.uidc; s.armed = armed; s.trades = 0; s.t0 = t
        s.done = [False] * 9; s.spent = [False] * 9
        s.w[0].start(k, d, t); s.w[1].stop(); s.w[2].stop()

    def su_end(self, s):
        s.on = False
        for w in s.w: w.stop()

    def unspend(self, s, lv):
        for i in range(9):
            if LVT[i] == lv: s.spent[i] = False

    def child(self, s, k, d, kind, sg, t, j):
        P = self.P
        w1, w2 = s.w[1], s.w[2]
        nm = 'R' if s.kind == 0 else 'W'
        if w2.on and k == w2.k:
            if kind == 2 and d == -s.d:
                w2.stop(); self.unspend(s, 2)
            elif kind == 1 and d == s.d:
                w2.start(k, s.d, t); self.unspend(s, 2)
        if w1.on and k == w1.k:
            if kind == 2 and d == -s.d:
                w1.stop(); w2.stop(); self.unspend(s, 1); self.unspend(s, 2)
            elif kind == 1 and d == s.d:
                w1.start(k, s.d, t); w2.stop(); self.unspend(s, 1); self.unspend(s, 2)
        if kind == 2 and d == s.d:
            if w1.on and not w2.on:
                tp = w1.tap[k]
                if (sg or not P['iSg2']) and tp is not None and t >= tp:
                    w2.start(k, s.d, t); self.unspend(s, 2); s.dNow = True
                    self.label(j, nm + ' 2nd: ' + TFN[k] + ' CHOCH' + (' (strong)' if sg else ''))
            elif not w1.on:
                tp = s.w[0].tap[k]
                if (sg or not P['iSg1']) and tp is not None and t >= tp:
                    w1.start(k, s.d, t); self.unspend(s, 1)
                    self.label(j, nm + ' 1st: ' + TFN[k] + ' CHOCH' + (' (strong)' if sg else ''))

    def ev_main(self, k, d, kind, sg, t, j):
        P = self.P; Rr, W = self.R, self.W
        if k == self.hI:
            self.htr = d
            if Rr.on: self.su_end(Rr)
            if P['iWit']:
                self.su_new(W, d, self.hI, t, not P['iWNeed'])
                if not P['iWNeed']:
                    self.label(j, 'W ' + ('BUY' if d == 1 else 'SELL') + ': ' + TFN[self.hI] + (' CHOCH' if kind == 2 else ' BOS'))
            else:
                self.su_end(W)
        if k == self.mI:
            hd = self.htr
            if kind == 2 and hd != 0 and d == -hd and (sg or not P['iSgM']):
                if P['iRet']:
                    self.su_new(Rr, d, self.mI, t, True)
                    self.label(j, 'R ' + ('BUY' if d == 1 else 'SELL') + ': ' + TFN[self.mI] + ' CHOCH' + (' (strong)' if sg else ''))
                if W.on and not W.armed and W.d == hd:
                    W.armed = True
                    self.label(j, 'W ' + ('BUY' if hd == 1 else 'SELL') + ' armed: ' + TFN[self.mI] + ' CHOCH')
            elif Rr.on and kind == 1 and d == Rr.d:
                self.su_new(Rr, d, self.mI, t, True)
            elif Rr.on and kind == 2 and d == -Rr.d:
                self.su_end(Rr)
        if Rr.on: self.child(Rr, k, d, kind, sg, t, j)
        if W.on and W.armed: self.child(W, k, d, kind, sg, t, j)

    # --- the live leg of a watch + its POIs
    def kind_on(self, kind):
        return (self.P['iFvg'], self.P['iOb'], self.P['iIfvg'], self.P['iMb'])[kind]

    def mb_ok(self, m, k0):
        for p in range(k0, 8):
            for f in self.zs[p].z:
                if f.kind == 0 and f.d == m.d and f.top >= m.bot and f.bot <= m.top: return True
        return False

    def leg(self, w, j, scan):
        if not w.on: return
        tr, ce, fl, hi, lo = self.view(w.k, j)
        if tr != w.d:
            w.stop(); return
        cs = fl if w.d == 1 else ce
        bs = ce if w.d == 1 else fl
        hi = None if hi == 'nan' else hi; lo = None if lo == 'nan' else lo
        S0 = (lo if w.d == 1 else hi) if cs is None else cs[1]
        X = hi if w.d == 1 else lo
        w.S = S0; w.X = X
        w.ln = X - (X - S0) * self.P['iPct'] / 100
        w.Tf = bs is not None
        w.T = X if bs is None else bs[1]
        if not scan: return
        w.nA = [None] * 8; w.lp = None
        lo_, hi_ = min(w.ln, w.S), max(w.ln, w.S)
        for p in range(w.k, 8):
            al = ALN[p]
            arm = w.lv < 2 and al >= self.kS and al < w.k
            for z in self.zs[p].z:
                if z.d != w.d or not (z.top >= lo_ and z.bot <= hi_) or not self.kind_on(z.kind): continue
                if z.kind == 3 and not self.mb_ok(z, w.k): continue
                ne = z.bot if w.d == -1 else z.top
                if arm:
                    cur = w.nA[al]
                    w.nA[al] = ne if cur is None else (min(cur, ne) if w.d == -1 else max(cur, ne))
                # the last POI: deepest near edge; ties: higher timeframe, then newer
                if w.lp is None:
                    better = True
                else:
                    lne, _, _, lk, lt0, _ = w.lp
                    deeper = ne > lne if w.d == -1 else ne < lne
                    better = deeper or (ne == lne and (p > lk or (p == lk and z.t0 > lt0)))
                if better: w.lp = (ne, z.top, z.bot, p, z.t0, z.kind)

    def su_legs(self, s, j):
        if not s.on: return
        act = s.kind == 0 or s.armed
        self.leg(s.w[0], j, act)
        if not s.w[0].on:
            self.su_end(s); return
        self.leg(s.w[1], j, act)
        if not s.w[1].on: s.w[2].stop()
        self.leg(s.w[2], j, act and self.P['iEF'])

    # --- money
    def money(self, j):
        P = self.P; br = self.br; d = self.d
        t = d.Tl[j] * 1000; tc = self.cbar_close(j) * 1000
        eq = 10000.0 + sum(x.pnl for x in br.closed)
        dk = datetime.datetime.fromtimestamp(t / 1000, IST).strftime('%Y%m%d')
        if dk != self.dkL:
            self.day0 = eq; self.pToday = False
            wd = datetime.datetime.fromtimestamp(t / 1000, IST).weekday() < 5
            self.psDay = self.pause > 0
            if self.pause > 0 and wd: self.pause -= 1
        self.dkL = dk
        for x in br.closed[self.nc:]:
            if not self.pToday and not self.psDay:
                if x.pnl < 0:
                    self.run += 1
                    if P['xPsOn'] and self.run >= P['xPsN']:
                        self.pToday = True; self.pause = P['xPsD']; self.run = 0
                elif x.pnl > 0:
                    self.run = 0
        self.nc = len(br.closed)
        self.eqHi = max(self.eqHi, eq)
        risk = P['xRkA'] if P['xRkM'] == 'Fixed amount' else eq * P['xRkP'] / 100
        floor = 10000.0 - P['xFlMost'] + P['xFlLock'] / 100 * max(0.0, self.eqHi - 10000.0)
        flb = False
        if P['xFlOn']:
            cu = eq - floor
            flb = cu <= 0
            risk = min(risk, max(0.0, cu) * P['xFlPct'] / 100)
        dlb = P['xDlOn'] and eq - self.day0 <= -P['xDlA']
        # force close: an IST force moment after the previous close and at or before this close
        fc = False
        hm = P['xFcT'].strip().split(':')
        fcm = -1
        if len(hm) == 2 and hm[0].strip().lstrip('-').isdigit() and hm[1].strip().isdigit():
            h_, m_ = int(hm[0]), int(hm[1])
            if 0 <= h_ <= 23 and 0 <= m_ <= 59: fcm = h_ * 60 + m_
        if P['xFcOn'] and fcm >= 0:
            lc = datetime.datetime.fromtimestamp(tc / 1000, IST)
            f1 = datetime.datetime(lc.year, lc.month, lc.day, fcm // 60, fcm % 60, tzinfo=IST).timestamp() * 1000
            f0 = f1 - 86400000 if f1 > tc else f1
            fc = f0 > (t if self.pc is None else self.pc)
        self.pc = tc
        fri = False
        hm2 = P['xFriT'].strip().split(':')
        if P['xFriOn'] and len(hm2) == 2:
            frm = int(hm2[0]) * 60 + int(hm2[1])
            ny = datetime.datetime.fromtimestamp(tc / 1000, NYZ)
            fri = ny.weekday() == 4 and ny.hour * 60 + ny.minute >= frm
        ps = self.pToday or self.psDay
        return dict(eq=eq, risk=risk, blk=flb or dlb or ps or fc or fri, fc=fc, fri=fri, flb=flb, dlb=dlb, ps=ps)

    def cbar_close(self, j):
        d = self.d
        tcl = getattr(d, 'TCl', None)
        return tcl[j] if tcl is not None else d.Tl[j] + d.cs

    # --- orders
    def buf(self, ref):
        P = self.P
        return P['iBfV'] * self.PIP if P['iBfU'] == 'Pips' else ref * P['iBfV'] / 100 if P['iBfU'] == '% of price' else P['iBfV']

    def order(self, s, ty, close):
        P = self.P
        lv = LVT[ty]; w = s.w[lv]
        if not (self.ENT[ty] and w.on and not s.spent[ty] and (not s.done[ty] if P['iSep'] else s.trades == 0)): return None
        d = s.d
        sl = w.S - d * self.buf(w.S)
        wt = s.w[min(self.TGL, lv)]
        ts = wt.T
        if ty in (0, 2, 5): en = None if w.lp is None else w.lp[0]
        elif ty in (1, 4): en = w.ln
        elif ty == 3: en = close if s.dNow else None
        else: en = None if ts is None else (P['iRR'] * sl + ts) / (P['iRR'] + 1)
        if en is None or sl is None or ts is None: return None
        # prices on the tick (0.01): nearest tick, ties up
        rt = lambda x: math.floor(x / 0.01 + 0.5) * 0.01
        en = rt(en); sl = rt(sl)
        rk = (en - sl) * d
        trr = rt(en + d * P['iRR'] * rk)
        tsr = rt(ts)
        tp = tsr if self.TGM == 0 else trr if self.TGM == 1 else (min(tsr, trr) if d == 1 else max(tsr, trr))
        fx = wt.Tf if self.TGM == 0 else True if self.TGM == 1 else (tp == trr or wt.Tf)
        if not (rk > 0 and (tp - en) * d > 0 and (tp - close) * d > 0 and (close - sl) * d > 0): return None
        if P['iMinR'] > 0 and (tp - en) * d < P['iMinR'] * rk - 1e-9: return None
        return (en, sl, tp, fx)

    def msg(self, d, op, q, sl, tp, tg):
        P = self.P
        if not P['xWhOn']: return ''
        sy = P['xWhSym'] if P['xWhSym'] != '' else 'XAUUSD'
        tt = ',"tag":"' + tg + '"' if tg != '' else ''
        if op:
            return '{"action":"' + ('buy' if d == 1 else 'sell') + '","symbol":"' + sy + '","volume":' + fmt_vol(q / P['xCs']) + ',"sl_price":' + fmt_tick(sl) + ',"tp_price":' + fmt_tick(tp) + tt + '}'
        return '{"action":"' + ('closelong' if d == 1 else 'closeshort') + '","symbol":"' + sy + '"' + tt + '}'

    def orders(self, j, M):
        P = self.P; br = self.br; d = self.d
        high, low, close = d.Hl[j], d.Ll[j], d.Cl[j]
        tagB = P['xWhTag'][:7]
        calls = []
        # 1. fills since the last candle
        filled = set(t.eid for t in br.open)
        for x in br.closed[self.ncF:]:
            filled.add(x.eid); self.tags.pop(x.eid, None)
        self.ncF = len(br.closed)
        keep = []
        for o in self.lo:
            if o['id'] in filled:
                s = self.R if o['su'] == 0 else self.W
                if s.uid == o['uid']:
                    s.trades += 1; s.done[o['ty']] = True
                self.fills += 1
            else:
                keep.append(o)
        self.lo = keep
        # 2. fixed target reached first or a close beyond the stop = spent for this leg
        for o in self.lo:
            dd = o['d']
            if (o['fx'] and (high >= o['tp'] if dd == 1 else low <= o['tp'])) or (close - o['sl']) * dd <= 0:
                s = self.R if o['su'] == 0 else self.W
                if s.uid == o['uid']: s.spent[o['ty']] = True
        # 3. candidates
        cands = []
        for su, s in ((0, self.R), (1, self.W)):
            dep = s.on and (self.pends[self.hI][j] or self.pends[self.mI][j] or (s.w[1].on and self.pends[s.w[1].k][j]) or (s.w[2].on and self.pends[s.w[2].k][j]))
            if not (s.on and (su == 0 or s.armed) and not dep and not M['blk']): continue
            best = None
            for ty in range(9):
                r = self.order(s, ty, close)
                if r is None: continue
                en, sl, tp, fx = r
                ds = 0.0 if ty == 3 else abs(en - close)
                if P['iSep']:
                    cands.append((su, ty, s.d, en, sl, tp, fx))
                elif best is None or ds < best[0]:
                    best = (ds, (su, ty, s.d, en, sl, tp, fx))
            if not P['iSep'] and best is not None: cands.append(best[1])
        # 4. one direction
        pos = br.pos()
        keepD = 0; rev = False
        if cands:
            if pos == 0:
                bd = None
                for c in cands:
                    ds = 0.0 if c[1] == 3 else abs(c[3] - close)
                    if bd is None or ds < bd: bd = ds; keepD = c[2]
            else:
                pd = 1 if pos > 0 else -1
                keepD = pd
                if P['xRev'] and any(c[2] == -pd for c in cands): keepD = -pd; rev = True
        # 5. time exits / reverse: each open trade by its own id
        if br.open and (M['fc'] or M['fri'] or rev):
            seen = []
            for t_ in br.open:
                if t_.eid not in [x[0] for x in seen]: seen.append((t_.eid, t_.d))
            for eid, dd in seen:
                calls.append(('Q', eid, 'Time flat' if M['fc'] else 'Weekend' if M['fri'] else 'Reverse',
                              self.msg(dd, False, 0, 0, 0, self.tags.get(eid, tagB))))
        # 6. cancel the waiting orders not wanted now
        want = {}
        for c in cands:
            if c[2] == keepD:
                s = self.R if c[0] == 0 else self.W
                want[('R' if c[0] == 0 else 'W') + TYN[c[1]] + '-' + str(s.uid)] = c
        keep = []
        for o in reversed(self.lo):
            if o['id'] not in want:
                calls.append(('C', o['id'])); calls.append(('C', o['id'] + 'x')); self.tags.pop(o['id'], None)
            else:
                keep.append(o)
        self.lo = list(reversed(keep))
        # 7. place / move
        qs = P['xStep'] * P['xCs']
        for c in cands:
            if c[2] != keepD: continue
            su, ty, dd, en, sl, tp, fx = c
            s = self.R if su == 0 else self.W
            oid = ('R' if su == 0 else 'W') + TYN[ty] + '-' + str(s.uid)
            rk = abs(en - sl)
            q = math.floor(M['risk'] / rk / qs) * qs
            if P['xLev'] > 0: q = min(q, math.floor(M['eq'] * P['xLev'] / en / qs) * qs)
            li = next((i for i, o in enumerate(self.lo) if o['id'] == oid), -1)
            if q >= qs:
                if oid not in self.tags:
                    self.ser += 1; self.tags[oid] = tagB + '-' + b36(self.ser)
                tg = self.tags[oid]
                calls.append(('E', oid, dd, q, None if ty == 3 else en, self.msg(dd, True, q, sl, tp, tg)))
                calls.append(('X', oid + 'x', oid, sl, tp, self.msg(dd, False, 0, 0, 0, tg)))
                if li < 0:
                    self.lo.append(dict(id=oid, su=su, uid=s.uid, ty=ty, d=dd, sl=sl, tp=tp, fx=fx))
                else:
                    self.lo[li].update(sl=sl, tp=tp, fx=fx)
            elif li >= 0:
                calls.append(('C', oid)); calls.append(('C', oid + 'x')); self.tags.pop(oid, None)
                self.lo.pop(li)
        return calls

    # --- one chart bar (after the broker filled the previous bar's orders)
    def bar(self, j):
        d = self.d
        M = self.money(j)
        self.R.dNow = False; self.W.dNow = False
        self.htr = self.view(self.hI, j - 1)[0] if j > 0 else 0
        high, low = d.Hl[j], d.Ll[j]
        tc = self.cbar_close(j) * 1000
        for s in (self.R, self.W):
            for w in s.w[:2]:
                if not w.on: continue
                for a in range(8):
                    ne = w.nA[a]
                    if ne is not None and w.tap[a] is None and (high >= ne if w.d == -1 else low <= ne):
                        w.tap[a] = tc
        for step, p, c in sorted(self.done_at.get(j, []), key=lambda x: (x[0], x[1])):
            self.zs[p].step(c['o'], c['h'], c['l'], c['c'], c['t'])
        evs = sorted(self.events[j], key=lambda e: ((e[4] * 8 + 7 - e[0]) * 2 + (0 if e[1] == 1 else 1)))
        for k, dd, kind, sg, t in evs:
            self.ev_main(k, dd, kind, sg, t, j)
        self.su_legs(self.R, j)
        self.su_legs(self.W, j)
        return self.orders(j, M), M
