# indep.py - the order block strategy written AGAIN, straight from the agreed rules (not from the Pine code), fed the same candles
# and the same structure breaks (the engine's own BOS / CHOCH facts: tier, direction, leg start bar / price, broken level, strong).
# It keeps its own legs, OBs, orders, fills (TradingView's candle path), exits, break-even and TP accuracy counters.
import math, datetime
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')


class Cfg(dict):
    __getattr__ = dict.get


DEF = Cfg(obSwing=True, obEq=True, obMinF=0.0, obExp=0, msMain=True, msInt=False, msInn=False, msNone=False, msAft=True, msDisc=False,
          msPct=50.0, msOld=False, msStr=False, msSwp=True, msSwTf='Auto - next timeframe up', obEnt='OB near edge', obStp='OB far edge',
          obUnit='Price', obPip=0.0, obBuf=0.0, tpR1=0.5, tpR2=1.0, tpR3=1.5, tpR4=2.0, tpFin='TP4', tpP1=0.0, tpP2=0.0, tpP3=0.0,
          tpBe='Off', rkMode='Fixed amount', rkAmt=50.0, rkCs=100.0, rkStep=0.01, rkMax=1, kzTA=False, kzTL=False, kzTN=False, kzTC=False,
          kzShift=0)
SES = {'A': (20 * 60, 24 * 60), 'L': (2 * 60, 5 * 60), 'N': (7 * 60, 10 * 60), 'C': (10 * 60, 12 * 60)}   # New York clock


def r2(x):
    return round(round(x / 0.01) * 0.01, 2)


class Ob:
    def __init__(self, uid, d, b1, top, bot, ent, sl):
        self.uid, self.d, self.b1, self.top, self.bot, self.ent, self.sl = uid, d, b1, top, bot, ent, sl
        self.placed = False; self.parts = {}; self.small = False


class Part:
    def __init__(self, pid, d, q, ent, sl, tp):
        self.pid, self.d, self.q, self.ent, self.sl, self.tp = pid, d, q, ent, sl, tp
        self.open = False; self.done = False; self.px = None


def run(T, O, H, L, C, cs, calls, cfg):
    c = Cfg(DEF); c.update(cfg)
    n = len(T)
    byBar = {}
    for (b, k, d, sb, sp, lvl, strong) in calls:
        byBar.setdefault(b, []).append((k, d, sb, sp, lvl, strong))
    R = [c.tpR1, c.tpR2, c.tpR3, c.tpR4]
    fin = int(c.tpFin[2])
    beK = {'Off': 0, 'After TP1': 1, 'After TP2': 2, 'After TP3': 3}[c.tpBe]
    step = c.rkStep * c.rkCs
    pip = c.obPip if c.obPip > 0 else 0.1
    dist = lambda v, ref: v * pip if c.obUnit == 'Pips' else ref * v / 100.0 if c.obUnit == '% of price' else v
    htf = {'5 minutes': 300, '15 minutes': 900, '1 hour': 3600, '4 hours': 14400}.get(c.msSwTf) or \
        (300 if cs < 300 else 900 if cs < 900 else 3600 if cs < 3600 else 14400)
    swOn = c.msSwp and htf > cs
    tiers = [c.msMain, c.msInt, c.msInn]
    leg = [None, None, None]      # confirmed: dict(d, s, k, p, x, pick)
    pend = [None, None, None]
    obs = []                      # waiting OBs, oldest first
    trades = []                   # filled OBs: dict(ob, fb, parts, live, be, vmax, vend)
    uid = 0; nfill = 0; nsmall = 0
    taR = [0] * 4; taF = [0] * 4
    log = []

    def tp(ob, k):
        return r2(ob.ent + ob.d * abs(ob.ent - ob.sl) * R[k - 1])

    def path(i):
        o, h, l, cl = O[i], H[i], L[i], C[i]
        x1, x2 = (h, l) if (h - o) < (o - l) else (l, h)
        return [o, x1, x2, cl]

    def walk_fill(ob, i):
        """price where the limit order fills on candle i (TradingView path), and the path position after it; None = no fill"""
        p = path(i)
        e = ob.ent
        if (ob.d == 1 and p[0] <= e) or (ob.d == -1 and p[0] >= e):
            return p[0], 0, True
        for s in range(3):
            a, b = p[s], p[s + 1]
            if (ob.d == 1 and b <= e <= a) or (ob.d == -1 and a <= e <= b):
                return e, s, False
        return None

    def part_exit(pt, i, start_seg, start_px, at_open_ok):
        """first exit of an open part on candle i from (start_seg, start_px); returns (price, kind) or None"""
        p = path(i)
        d = pt.d
        if at_open_ok:
            o = p[0]
            if d * (o - pt.sl) <= 0: return o, 'sl'
            if d * (o - pt.tp) >= 0: return o, 'tp'
        a = start_px
        for s in range(start_seg, 3):
            b = p[s + 1]
            # within a move from a to b: the stop is crossed going against the trade, the target going with it
            if d * (b - a) < 0 and d * (b - pt.sl) <= 0 and d * (a - pt.sl) >= 0: return pt.sl, 'sl'
            if d * (b - a) > 0 and d * (b - pt.tp) >= 0 and d * (a - pt.tp) <= 0: return pt.tp, 'tp'
            a = b
        return None

    def vwalk(tr, i, start_seg, start_px, fill_bar, at_open=False):
        """TP accuracy: best price reached before the ORIGINAL stop; candle i from the fill (or from the open)"""
        ob = tr['ob']; d = ob.d
        p = path(i)
        if fill_bar and at_open and d * (start_px - ob.sl) <= 0:
            return True
        if not fill_bar:
            if d * (p[0] - ob.sl) <= 0:
                return True
            tr['vmax'] = max(tr['vmax'], d * p[0])
        a = start_px
        for s in range(start_seg, 3):
            b = p[s + 1]
            if d * (b - a) < 0 and d * (b - ob.sl) <= 0:
                return True
            if d * (b - a) > 0:
                tr['vmax'] = max(tr['vmax'], d * b)
            a = b
        return False

    def resolve(tr, stopped):
        ob = tr['ob']
        if stopped or tr['vmax'] >= max(ob.d * tp(ob, k) for k in range(1, 5)):
            tr['vend'] = True
            for k in range(1, 5):
                if tr['vmax'] >= ob.d * tp(ob, k): taR[k - 1] += 1
                else: taF[k - 1] += 1

    def in_leg(ob, k):
        g = leg[k]
        return g is not None and g['d'] == ob.d and ob.b1 >= g['s'] and (c.msAft or ob.b1 <= g['k'])

    def supported(ob):
        if ob.small: return False
        if c.msNone: return True
        for k in range(3):
            if not tiers[k] or pend[k] is not None or not in_leg(ob, k): continue
            g = leg[k]
            if c.msDisc:
                line = g['x'] - (g['x'] - g['p']) * c.msPct / 100.0
                if ob.d * (line - ob.ent) < 0: continue
            if c.msOld and g['pick'] != ob.uid: continue
            return True
        return False

    def kz_next(i):
        if not (c.kzTA or c.kzTL or c.kzTN or c.kzTC): return True
        t0 = T[i] + cs
        on = [z for z, f in (('A', c.kzTA), ('L', c.kzTL), ('N', c.kzTN), ('C', c.kzTC)) if f]
        for m in range(0, cs, 60):
            dt = datetime.datetime.fromtimestamp(t0 + m, NY)
            mm = dt.hour * 60 + dt.minute
            for z in on:
                a, b = SES[z]
                a = (a + 60 * c.kzShift) % 1440; b = (b + 60 * c.kzShift) % 1440
                if (a < b and a <= mm < b) or (a >= b and (mm >= a or mm < b)):
                    return True
        return False

    for i in range(n):
        fills, closes = [], []
        # ---- the candle: fills of the waiting orders, exits of the open parts (orders were placed at the previous close)
        for tr in trades:
            for pt in tr['parts']:
                if pt.open:
                    x = part_exit(pt, i, 0, O[i], True)
                    if x:
                        pt.open = False; pt.done = True; closes.append((pt.pid, x[0]))
        newly = []
        for ob in obs:
            if ob.placed:
                f = walk_fill(ob, i)
                if f:
                    px, sg, at_open = f
                    for pt in ob.parts.values():
                        pt.open = True; pt.px = px
                        fills.append((pt.pid, px))
                        x = part_exit(pt, i, sg, px, at_open)
                        if x:
                            pt.open = False; pt.done = True; closes.append((pt.pid, x[0]))
                    newly.append((ob, sg, px, at_open))
        # ---- 1. structure breaks of this candle (from the engine), then the waiting breaks / leg extremes
        for (k, d, sb, sp, lvl, strong) in byBar.get(i, []):
            if c.msStr and not strong: continue
            x = max(H[sb:i + 1]) if d == 1 else min(L[sb:i + 1])
            g = dict(d=d, s=sb, k=i, p=sp, x=x, l=lvl, pick=None, end=(T[i] // htf + 1) * htf)
            if swOn: pend[k] = g
            else: leg[k] = g
        for k in range(3):
            g = pend[k]
            if g is not None:
                g['x'] = max(g['x'], H[i]) if g['d'] == 1 else min(g['x'], L[i])
                if T[i] >= g['end'] or T[i] + cs >= g['end']:
                    hc = C[i - 1] if T[i] >= g['end'] else C[i]
                    if g['d'] * (hc - g['l']) > 0: leg[k] = g
                    pend[k] = None
            if leg[k] is not None and leg[k] is not g:
                leg[k]['x'] = max(leg[k]['x'], H[i]) if leg[k]['d'] == 1 else min(leg[k]['x'], L[i])
        # ---- 2. the waiting OBs: touched = used (a filled one becomes a trade), expired, too many
        keep = []
        for ob in obs:
            touched = (ob.d == 1 and L[i] <= ob.ent) or (ob.d == -1 and H[i] >= ob.ent)
            expired = c.obExp > 0 and i - ob.b1 > c.obExp
            if touched and ob.placed:
                nfill += 1
                sg, px, ao = [(s, p, a) for (o2, s, p, a) in newly if o2 is ob][0]
                tr = dict(ob=ob, fb=i, parts=list(ob.parts.values()), be=False, vmax=ob.d * ob.ent, vend=False)
                stopped = vwalk(tr, i, sg, px, True, ao)
                resolve(tr, stopped)
                trades.append(tr)
            elif touched or expired:
                pass
            else:
                keep.append(ob)
        obs = keep
        while len(obs) > 150: obs.pop(0)
        # ---- 3. a new OB: candle 1 = i - 2, candle 2 = i - 1, candle 3 = i
        if i >= 2:
            inside = H[i] <= H[i - 1] and L[i] >= L[i - 1]
            gapmin = dist(c.obMinF, C[i])
            for d in (1, -1):
                if d == 1:
                    ok = C[i - 2] < O[i - 2] and L[i] > H[i - 2] and not inside and (L[i - 1] >= L[i - 2] if c.obEq else L[i - 1] > L[i - 2])
                    ok = ok and (not c.obSwing or (i >= 3 and (L[i - 3] >= L[i - 2] if c.obEq else L[i - 3] > L[i - 2]))) and L[i] - H[i - 2] >= gapmin
                    near, far, c3 = H[i - 2], L[i - 2], L[i]
                else:
                    ok = C[i - 2] > O[i - 2] and H[i] < L[i - 2] and not inside and (H[i - 1] <= H[i - 2] if c.obEq else H[i - 1] < H[i - 2])
                    ok = ok and (not c.obSwing or (i >= 3 and (H[i - 3] <= H[i - 2] if c.obEq else H[i - 3] < H[i - 2]))) and L[i - 2] - H[i] >= gapmin
                    near, far, c3 = L[i - 2], H[i - 2], H[i]
                if ok:
                    ent = r2(near if c.obEnt == 'OB near edge' else c3 if c.obEnt == 'FVG near edge' else (near + c3) / 2)
                    sb = far if c.obStp == 'OB far edge' else near
                    sl = r2(sb - d * dist(c.obBuf, sb))
                    if d * (ent - sl) > 0:
                        obs.append(Ob(uid, d, i - 2, H[i - 2], L[i - 2], ent, sl))
                        uid += 1
        # ---- 4. the oldest OB of each leg
        if c.msOld:
            for k in range(3):
                g = leg[k]
                if g is not None and g['pick'] is None:
                    cands = [ob for ob in obs if in_leg(ob, k)]
                    if cands: g['pick'] = min(cands, key=lambda o: o.b1).uid
        # ---- 5. the open trades after this candle: TP accuracy walk, break-even
        for tr in trades:
            ob = tr['ob']
            if tr['fb'] != i and not tr['vend']:
                resolve(tr, vwalk(tr, i, 0, O[i], False))
            live = any(pt.open for pt in tr['parts'])
            if live and 0 < beK < fin and not tr['be'] and tr['vmax'] >= ob.d * tp(ob, beK):
                tr['be'] = True
                for pt in tr['parts']:
                    if pt.open: pt.sl = ob.ent
        trades = [tr for tr in trades if any(pt.open for pt in tr['parts']) or not tr['vend']]
        if len(trades) > 300: trades = trades[-300:]
        # ---- 6. the orders for the next candle
        nopen = sum(1 for tr in trades if any(pt.open for pt in tr['parts']))
        slots = c.rkMax - nopen
        side = 0
        for tr in trades:
            for pt in tr['parts']:
                if pt.open: side = pt.d
        cand = [ob for ob in obs if supported(ob)]
        if side == 0 and cand:
            best = None
            for ob in cand:
                if best is None or abs(C[i] - ob.ent) < abs(C[i] - best.ent): best = ob
            side = best.d
        sel = []
        if slots > 0 and kz_next(i):
            pool = [ob for ob in cand if ob.d == side]
            while len(sel) < slots and pool:
                best = None
                for ob in pool:
                    if best is None or abs(C[i] - ob.ent) < abs(C[i] - best.ent): best = ob
                sel.append(best); pool.remove(best)
        for ob in obs:
            if ob in sel and not ob.placed:
                q = math.floor(c.rkAmt / abs(ob.ent - ob.sl) / step + 1e-9) * step
                if q >= step:
                    qa = math.floor(q * c.tpP1 / 100 / step + 1e-9) * step if fin > 1 else 0.0
                    qa = qa if q - qa >= step else 0.0
                    qb = math.floor(q * c.tpP2 / 100 / step + 1e-9) * step if fin > 2 else 0.0
                    qb = qb if q - qa - qb >= step else 0.0
                    qc = math.floor(q * c.tpP3 / 100 / step + 1e-9) * step if fin > 3 else 0.0
                    qc = qc if q - qa - qb - qc >= step else 0.0
                    qf = math.floor((q - qa - qb - qc) / step + 0.5) * step
                    base = ('L' if ob.d == 1 else 'S') + str(ob.uid)
                    ob.parts = {}
                    for pc, qq, k in (('a', qa, 1), ('b', qb, 2), ('c', qc, 3), ('f', qf, fin)):
                        if qq > 0: ob.parts[pc] = Part(base + pc, ob.d, qq, ob.ent, ob.sl, tp(ob, k))
                    ob.placed = True
                else:
                    ob.small = True; nsmall += 1
            elif ob not in sel and ob.placed:
                ob.placed = False
        log.append(dict(fills=fills, closes=closes, obA=[(o.uid, o.d, o.b1, o.top, o.bot, o.ent, o.sl, o.placed, o.small) for o in obs],
                        legs=[None if g is None else (g['d'], g['s'], g['k'], g['p'], round(g['x'], 6), g['l']) for g in leg],
                        pend=[None if g is None else (g['d'], g['s'], g['k']) for g in pend],
                        taR=list(taR), taF=list(taF), nfill=nfill, nsmall=nsmall, uid=uid))
    return log
