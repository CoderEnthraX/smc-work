# indep2.py - the v2 strategy rules written again in plain Python (test only), from the agreed rules, not from the Pine:
# moments in time order (every candle of every timeframe that ends in a chart bar), FVG + order block zones per timeframe,
# the G leg (start / extreme / line / target), the price path (retracement extreme), liquidity of the left leg (IDM swings +
# trapped candles), the retracement CHOCH one timeframe below G, reactions (the smallest POI decides, aligned timeframes),
# the 2nd CHOCH, entries A-G, stop / target / tick rounding, spent rules, one direction / several trades, partial close,
# break-even, trailing stop, money (risk, floor, pause, daily limit, force / Friday close, reverse), TheConnector messages.
# Structure input = ref2.py (the SMC indicator file + the next-timeframe oracle + the timing model, checked = the Pine).
import math, datetime
from zoneinfo import ZoneInfo
import ref2 as R2
import sfsrun as S

IST = ZoneInfo('Asia/Kolkata')
NYZ = ZoneInfo('America/New_York')
TFN = ('1m', '5m', '15m', '1h', '4h', '1D', '1W', '1M')
TFI = {s: i for i, s in enumerate(TFN)}
ALN = (0, 0, 0, 1, 2, 3, 4, 5)           # POI timeframe -> its reaction CHOCH timeframe
TYN = ('A', 'B', 'C', 'D', 'E', 'F', 'G0', 'G1', 'G2')
LVT = (0, 1, 1, 2, 2, 2, 0, 1, 2)        # leg level of each entry type


def rt(x):
    """price on the tick (0.01), halves up"""
    return math.floor(x / 0.01 + 0.5) * 0.01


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


def fmt_r(x):
    """str.tostring(x, '#.#')"""
    v = math.floor(abs(x) * 10 + 0.5) / 10
    s = ('%.1f' % v).rstrip('0').rstrip('.')
    return ('-' if x < 0 and v != 0 else '') + s


# ------------------------------------------------------------------------------------------------ engines
class Eng:
    """one timeframe's structure in time (ref2.REng) + my own bookkeeping: per candle after its break part the leg
    high / low since the last event and their candles (first candle that reached them), the number of event candles; per
    candle after its pre part the newest swing high / low the 3-candle pullback trackers confirmed and when"""

    def __init__(self, k, cl, st):
        self.k = k; self.cl = cl; self.st = st
        self.re = R2.REng(k, cl, st)
        self.hb = []
        hi = lo = hiB = loB = None; ev = 0
        for i, c in enumerate(cl):
            if st[i]['ev']:
                hi, lo, hiB, loB = c['h'], c['l'], i, i; ev += 1
            else:
                if hi is None or c['h'] > hi: hi, hiB = c['h'], i
                if lo is None or c['l'] < lo: lo, loB = c['l'], i
            self.hb.append((hi, hiB, lo, loB, ev))
        self.sw = []
        sH = sHt = sL = sLt = None
        for i, c in enumerate(cl):
            ph, pl = st[i]['trk']
            if ph is not None: sH, sHt = ph, c['te']
            if pl is not None: sL, sLt = pl, c['te']
            self.sw.append((sH, sHt, sL, sLt))

    @property
    def view(self):
        return self.re.view

    @property
    def tr(self):
        return self.re.view[0]

    @property
    def pend(self):
        return self.re.pend

    def legb(self):
        """(hi, hiB, lo, loB, ev) after the last candle whose break part ran"""
        return self.hb[self.re.last] if self.re.last >= 0 else (None, None, None, None, 0)

    def n(self):
        return self.re.pre_n

    def swings(self):
        return self.sw[self.re.pre_n] if self.re.pre_n >= 0 else (None, None, None, None)


def legv(v, d, pct):
    """leg in direction d of a view: start (CHOCH* level, else the leg low / high), extreme, line, target, target fixed"""
    tr, ce, fl, hi, lo = v
    cs = fl if d == 1 else ce
    bs = ce if d == 1 else fl
    X = hi if d == 1 else lo
    Sx = cs[0] if cs is not None else (lo if d == 1 else hi)
    ln = X - (X - Sx) * pct / 100
    return Sx, X, ln, (bs[0] if bs is not None else X), bs is not None


# ------------------------------------------------------------------------------------------------ zones
class Zone:
    def __init__(self, top, bot, mid, d, k, t0, te, ob, uid):
        self.top, self.bot, self.mid, self.d, self.k, self.t0, self.te, self.ob, self.uid = top, bot, mid, d, k, t0, te, ob, uid
        self.zx = None
        self.fU = self.oU = self.fA = self.oA = self.aS = self.aO = self.dead = False


class Model:
    def __init__(self, P, d, kC, kG, kB, cl, st):
        self.P = P; self.d = d; self.kC = kC; self.kG = kG; self.kB = kB; self.cl = cl
        self.EN = {k: Eng(k, cl[k], st[k]) for k in range(kB, 8)}
        km = min(kB, kC)
        self.acts = {}
        for k in range(km, 8):
            for i, c in enumerate(cl[k]):
                if c['bar'] is not None:
                    self.acts.setdefault(c['bar'], []).append((c['te'], k, i))
        for j in self.acts: self.acts[j].sort()
        self.zones = {k: [] for k in range(kB, 8)}
        self.zc = {k: [] for k in range(kB, 8)}
        self.zp = {k: (False, False) for k in range(kB, 8)}
        self.uid = 0
        # the G leg
        self.L = dict(d=0, ev=-1, uid=0, S=None, X=None, ln=None, T=None, Tf=False, SB=None, XB=None, lq=None, lqS=None, lqX=None,
                      rx=None, runX=None, tX=None, cH=None, cL=None, rSt=None, rTx='', lnU=False, lnA=False, g0U=False, g0S=False)
        self.RC = []
        self.WO = []
        self.TRS = []
        self.tags = {}; self.ser = 0; self.ncF = 0; self.fills = 0
        self.labels = []
        self.br = S.Broker(P.get('comm', 0.13))
        self.ENT = [P['iEA'], P['iEB'], P['iEC'], P['iED'], P['iEE'], P['iEF'], P['iEG0'], P['iEG1'], P['iEG2']]
        self.PIP = P['iPip'] if P['iPip'] > 0 else 0.1
        self.TGL = {'Lower leg': 2, 'Middle leg': 1}.get(P['iTgL'], 0)
        self.TGM = {'Structure': 0, 'R multiple': 1}.get(P['iTgM'], 2)
        # money
        self.eqHi = 10000.0; self.nc = 0; self.run = 0; self.pause = 0; self.pToday = False; self.psDay = False
        self.day0 = 10000.0; self.dkL = None; self.pc = None

    def new_uid(self):
        self.uid += 1
        return self.uid

    def label(self, tx):
        self.labels.append((self.j, tx))

    # --- zone edges: near = where price arrives first, far = a close of the zone's own timeframe beyond it kills it
    def ne(self, z):
        if self.P['iFvg']:
            return z.bot if z.d == -1 else z.top
        return z.mid

    def fe(self, z):
        if self.P['iOb'] and z.ob:
            return z.top if z.d == -1 else z.bot
        return z.mid

    def in_leg(self, z, d, lo, hi):
        if z.d != d or z.dead: return False
        if not (self.P['iFvg'] or (self.P['iOb'] and z.ob)): return False
        a, b = self.ne(z), self.fe(z)
        return max(a, b) >= lo and min(a, b) <= hi

    def touch(self, z):
        """furthest price into the zone since it was made: the closed G candles after it + the G candle forming now"""
        L = self.L
        a = L['cH'] if z.d == -1 else L['cL']
        if z.zx is None: return a
        if a is None: return z.zx
        return max(z.zx, a) if z.d == -1 else min(z.zx, a)

    def ob_touched(self, z):
        t = self.touch(z)
        return t is not None and (t - z.mid) * z.d <= 0

    def zone_step(self, k, c):
        P = self.P
        keep = []
        for z in self.zones[k]:
            if (c['c'] - self.fe(z)) * z.d < 0:
                z.dead = True
            else:
                keep.append(z)
        self.zones[k] = keep
        h = self.zc[k]
        h.append(c)
        if len(h) > 3: h.pop(0)
        if len(h) == 3:
            c1 = h[0]
            bu = c['l'] > c1['h']; be = c['h'] < c1['l']
            pB, pS = self.zp[k]
            if bu or be:
                dd = 1 if bu else -1
                if bu:
                    ob = (not pB) or c1['c'] < c1['o']
                    z = Zone(c['l'], c1['l'], c1['h'], 1, k, c1['ts'], c['te'], ob, self.new_uid())
                else:
                    ob = (not pS) or c1['c'] > c1['o']
                    z = Zone(c1['h'], c['h'], c1['l'], -1, k, c1['ts'], c['te'], ob, self.new_uid())
                self.zones[k].append(z)
                same = [x for x in self.zones[k] if x.d == dd]
                if len(same) > P['iZCap']:
                    self.zones[k].remove(same[0])
            self.zp[k] = (bu, be)

    def zone_close_g(self, c):
        for p in range(self.kG, 8):
            for z in self.zones[p]:
                if z.te < c['te']:
                    v = c['h'] if z.d == -1 else c['l']
                    z.zx = v if z.zx is None else (max(z.zx, v) if z.d == -1 else min(z.zx, v))
        self.L['cH'] = None; self.L['cL'] = None

    # --- liquidity of the left leg (candles after S and before X, leg timeframe): minor swings + trapped candles
    def liquidity(self, d, sb, xb):
        cl = self.cl[self.kG]
        j0 = max(sb + 1, 1)
        if xb - 1 < j0: return None
        H = lambda j: cl[j]['h']
        Lw = lambda j: cl[j]['l']
        lq = None
        run = Lw(xb) if d == -1 else H(xb)      # the most extreme price after candle j up to X
        for j in range(xb - 1, j0 - 1, -1):
            c = cl[j]
            if d == -1:
                swing = H(j) > H(j - 1) and H(j) > H(j + 1)
                trapped = c['c'] > c['o'] and run < Lw(j)
                if swing or trapped: lq = H(j) if lq is None else min(lq, H(j))
                run = min(run, Lw(j))
            else:
                swing = Lw(j) < Lw(j - 1) and Lw(j) < Lw(j + 1)
                trapped = c['c'] < c['o'] and run > H(j)
                if swing or trapped: lq = Lw(j) if lq is None else max(lq, Lw(j))
                run = max(run, H(j))
        return lq

    # --- reactions
    def r_off(self, r):
        r['on'] = False
        if r['src'] == 2:
            if r['leg'] == self.L['uid']: self.L['lnA'] = False
        elif r['src'] == 0:
            r['zn'].fA = False
        else:
            r['zn'].oA = False

    def r_txt(self, r):
        a = TFN[self.kG] + ' 50% line' if r['src'] == 2 else TFN[r['zk']] + (' OB' if r['src'] == 1 else ' FVG')
        return a + ' -> ' + TFN[r['k1']] + (' / ' + TFN[r['k2']] if r['k2'] >= 0 else '') + ' CHOCH'

    def spt_clear(self, r, lv):
        for i in range(9):
            if lv == 0 or LVT[i] == lv: r['spt'][i] = False

    def leg_update(self):
        P = self.P; L = self.L
        e = self.EN[self.kG]
        v = e.view; d = v[0]
        hi, hiB, lo, loB, ev = e.legb()
        if d != L['d'] or ev != L['ev']:
            L.update(uid=self.new_uid(), d=d, ev=ev, rSt=None, rTx='', rx=None, runX=None, lq=None, lqS=None, lqX=None,
                     lnU=False, lnA=False, g0U=False, g0S=False)
            for r in self.RC:
                if r['on']: self.r_off(r)
        if d != 0:
            Sx, X, ln, T, Tf = legv(v, d, P['iPct'])
            cs = v[2] if d == 1 else v[1]
            L.update(S=Sx, X=X, ln=ln, T=T, Tf=Tf)
            L['SB'] = cs[1] if cs is not None else (loB if d == 1 else hiB)
            L['XB'] = hiB if d == 1 else loB
            if L['runX'] is None or (X - L['runX']) * d > 0:
                L['runX'] = X; L['tX'] = self.cl[self.kG][L['XB']]['te']
            if self.kG == 0 and Tf and L['rSt'] is None:
                L['rSt'] = self.cl[0][e.n()]['te']; L['rTx'] = '1m swing confirmed (3-candle pullback)'
            if L['SB'] != L['lqS'] or L['XB'] != L['lqX']:
                L['lqS'] = L['SB']; L['lqX'] = L['XB']
                L['lq'] = self.liquidity(d, L['SB'], L['XB'])

    def path(self, c):
        L = self.L
        L['cH'] = c['h'] if L['cH'] is None else max(L['cH'], c['h'])
        L['cL'] = c['l'] if L['cL'] is None else min(L['cL'], c['l'])
        d = L['d']
        if d != 0:
            ex = c['h'] if d == 1 else c['l']
            rv = c['l'] if d == 1 else c['h']
            if L['runX'] is None or (ex - L['runX']) * d > 0:
                L['runX'] = ex; L['tX'] = c['te']; L['rx'] = None
            else:
                L['rx'] = rv if L['rx'] is None else (min(L['rx'], rv) if d == 1 else max(L['rx'], rv))

    def reached(self):
        L = self.L; d = L['d']
        if L['rx'] is None: return False
        if (L['rx'] - L['ln']) * d <= 0: return True
        lo, hi = min(L['ln'], L['S']), max(L['ln'], L['S'])
        for p in range(self.kG, 8):
            for z in self.zones[p]:
                if self.in_leg(z, d, lo, hi) and (L['rx'] - self.ne(z)) * d <= 0: return True
        return False

    def r0(self, k, d, sg, sp, st):
        P = self.P; L = self.L
        if not (L['d'] == d and L['S'] is not None and L['tX'] is not None and st > L['tX'] and (sg or not P['iSg1'])):
            return
        if P['iRtN'] and not (L['rSt'] is not None and L['rSt'] <= st):
            return
        lo, hi = min(L['ln'], L['S']), max(L['ln'], L['S'])
        lqT = L['lq'] is not None and L['rx'] is not None and (L['rx'] - L['lq']) * d < 0
        bz = None; bp = -1
        for p in range(self.kG, 8):
            if bz is not None: break
            if k < max(ALN[p], self.kB): continue
            for z in self.zones[p]:
                if not (self.in_leg(z, d, lo, hi) and z.te < st): continue
                hasO = P['iOb'] and z.ob
                if hasO and (sp - z.mid) * d <= 0:
                    part = -1 if (z.oU or z.oA) else 1
                elif P['iFvg'] and (sp - self.ne(z)) * d <= 0 and not z.fU and not z.fA and not (hasO and self.ob_touched(z)):
                    part = 0
                else:
                    part = -1
                okB = (not P['iSwB']) or (sp - self.fe(z)) * d < 0
                okA = (not P['iLqA']) or (lqT and (L['lq'] - (z.mid if part == 1 else self.ne(z))) * d >= 0)
                if part >= 0 and okB and okA and (bz is None or z.te > bz.te):
                    bz = z; bp = part
        near = L['ln'] + d * abs(L['X'] - L['S']) * P['iNear'] / 100
        ln_ok = (P['iLine'] and not L['lnU'] and not L['lnA'] and lqT and k >= max(ALN[self.kG], self.kB)
                 and (bz is None or bz.k > self.kG) and (sp - near) * d <= 0)
        if ln_ok or bz is not None:
            r = dict(on=True, src=2 if ln_ok else bp, zn=None if ln_ok else bz, zk=self.kG if ln_ok else bz.k, d=d, k1=k, k2=-1,
                     uid=self.new_uid(), t=st, sp=sp, leg=L['uid'], dNow=False, spt=[False] * 9)
            self.RC.append(r)
            if ln_ok: L['lnA'] = True
            elif bp == 0: bz.fA = True
            else: bz.oA = True
            self.label(('BUY: ' if d == 1 else 'SELL: ') + self.r_txt(r) + (' (strong)' if sg else ''))

    def r2(self, r, k, sp, st):
        e1 = self.EN[r['k1']]
        if e1.tr != r['d']: return False
        S1, X1, ln1, T1, Tf1 = legv(e1.view, r['d'], self.P['iPct'])
        lo, hi = min(ln1, S1), max(ln1, S1)
        for p in range(r['k1'], 8):
            if k < max(ALN[p], self.kB): continue
            for z in self.zones[p]:
                if self.in_leg(z, r['d'], lo, hi) and z.te < st and (sp - self.ne(z)) * r['d'] <= 0:
                    return True
        return False

    def event(self, k, d, kind, sg, t, sp, st):
        P = self.P; L = self.L
        ld = L['d']
        if ld != 0 and self.kG > 0 and k == self.kG - 1 and kind == 2:
            if d == -ld and (sg or not P['iRtS']) and L['rSt'] is None:
                L['rSt'] = t
                L['rTx'] = TFN[k] + ' CHOCH ' + ('up' if d == 1 else 'down') + (' (strong)' if sg else '')
                self.label('Retracement: ' + L['rTx'])
            elif d == ld and L['rSt'] is not None and not self.reached():
                L['rSt'] = None
                L['rTx'] = 'ended (' + TFN[k] + ' CHOCH back before the line / a POI)'
        if kind == 1:
            for r in self.RC:
                if r['on'] and r['d'] == d:
                    if k == r['k1']:
                        r['k2'] = -1; self.spt_clear(r, 0)
                    elif k == r['k2']:
                        self.spt_clear(r, 2)
        if kind == 2 and d == ld and sp is not None and st is not None:
            for r in self.RC:
                if (r['on'] and r['d'] == d and r['k2'] < 0 and k != r['k1'] and (sg or not P['iSg2']) and st > r['t']
                        and self.r2(r, k, sp, st)):
                    r['k2'] = k; r['dNow'] = True; self.spt_clear(r, 2)
                    self.label('2nd: ' + TFN[k] + ' CHOCH' + (' (strong)' if sg else ''))
            self.r0(k, d, sg, sp, st)

    def rc_check(self):
        P = self.P
        keep = []
        for r in self.RC:
            if r['on']:
                off = r['leg'] != self.L['uid'] or self.EN[r['k1']].tr != r['d']
                z = r['zn']
                if z is not None:
                    off = off or z.dead or (r['src'] == 0 and P['iOb'] and z.ob and self.ob_touched(z))
                if off:
                    self.r_off(r)
                elif r['k2'] >= 0 and self.EN[r['k2']].tr != r['d']:
                    r['k2'] = -1; self.spt_clear(r, 2)
            if r['on']: keep.append(r)
        self.RC = keep

    # --- one chart bar: the moments (candles that end at the same time), then money and orders
    def moments(self, j):
        P = self.P
        acts = self.acts.get(j, [])
        g = 0
        while g < len(acts):
            te = acts[g][0]
            h = g
            while h + 1 < len(acts) and acts[h + 1][0] == te: h += 1
            grp = acts[g:h + 1]
            k0, i0 = grp[0][1], grp[0][2]
            if k0 <= self.kC:
                self.path(self.cl[k0][i0])
            out = []
            for _, k, i in grp:
                if k < self.kB: continue
                c = self.cl[k][i]
                if k == self.kG: self.zone_close_g(c)
                self.zone_step(k, c)
                if k - 1 >= self.kB:
                    self.EN[k - 1].re.resolve(c, out)
                self.EN[k].re.cand(i, out)
            self.leg_update()
            evs = []
            for (k, dd, kind, sg, rp, rb, tev) in out:
                stt = None if rb is None else self.cl[k][rb]['te']
                evs.append(((tev * 8 + 7 - k) * 2 + (0 if dd == 1 else 1), k, dd, kind, sg, tev, rp, stt))
            evs.sort(key=lambda x: x[0])
            for _, k, dd, kind, sg, tev, rp, stt in evs:
                self.event(k, dd, kind, sg, tev, rp, stt)
            self.rc_check()
            g = h + 1

    # --- money (= v1.0)
    def cbar_close(self, j):
        d = self.d
        tcl = getattr(d, 'TCl', None)
        return tcl[j] if tcl is not None else d.Tl[j] + d.cs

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

    # --- orders
    def buf(self, ref):
        P = self.P
        return P['iBfV'] * self.PIP if P['iBfU'] == 'Pips' else ref * P['iBfV'] / 100 if P['iBfU'] == '% of price' else P['iBfV']

    def fin(self, d, en0, sl0, ts, tf, close):
        P = self.P
        if en0 is None or sl0 is None or ts is None: return None
        en = rt(en0); sl = rt(sl0)
        rk = (en - sl) * d
        trr = rt(en + d * P['iRR'] * rk)
        tsr = rt(ts)
        tp = tsr if self.TGM == 0 else trr if self.TGM == 1 else (min(tsr, trr) if d == 1 else max(tsr, trr))
        fx = tf if self.TGM == 0 else True if self.TGM == 1 else (tp == trr or tf)
        if not (rk > 0 and (tp - en) * d > 0 and (tp - close) * d > 0 and (close - sl) * d > 0): return None
        if P['iMinR'] > 0 and (tp - en) * d < P['iMinR'] * rk - 1e-9: return None
        return (en, sl, tp, fx)

    def last_poi(self, d, k0, ln, Sx):
        lo, hi = min(ln, Sx), max(ln, Sx)
        best = None
        for p in range(k0, 8):
            for z in self.zones[p]:
                if self.in_leg(z, d, lo, hi):
                    ne = self.ne(z)
                    if best is None or (ne - best) * d < 0: best = ne
        return best

    def ord_r(self, r, ty, close):
        P = self.P; L = self.L
        lv = LVT[ty]
        kL = r['k1'] if lv == 1 else r['k2']
        if not (self.ENT[ty] and not r['spt'][ty] and kL >= 0): return None
        e = self.EN[kL]
        if not (e.tr == r['d'] and not e.pend and not self.EN[r['k1']].pend): return None
        d = r['d']
        Sx, X, ln, T, Tf = legv(e.view, d, P['iPct'])
        sb = Sx
        if r['src'] == 2 and lv == 1 and L['rx'] is not None:
            sb = min(Sx, L['rx']) if d == 1 else max(Sx, L['rx'])
        sl = sb - d * self.buf(sb)
        tl = min(self.TGL, lv)
        S1, X1, ln1, T1, Tf1 = legv(self.EN[r['k1']].view, d, P['iPct'])
        ts = L['T'] if tl == 0 else T1 if tl == 1 else T
        tf = L['Tf'] if tl == 0 else Tf1 if tl == 1 else Tf
        if ty in (1, 4): en = ln
        elif ty in (2, 5): en = self.last_poi(d, kL, ln, Sx)
        elif ty == 3: en = close if r['dNow'] else None
        else: en = (P['iRR'] * sl + ts) / (P['iRR'] + 1)
        return self.fin(d, en, sl, ts, tf, close)

    def swing_beyond(self, d, fe, lim):
        e = self.EN[self.kG]
        # minor swings (high above both neighbours / low below both) of the leg timeframe, the newest 200
        cl = self.cl[self.kG]; n = e.n()
        lst = []
        for j in range(1, n):
            if d == -1 and cl[j]['h'] > cl[j - 1]['h'] and cl[j]['h'] > cl[j + 1]['h']: lst.append(cl[j]['h'])
            if d == 1 and cl[j]['l'] < cl[j - 1]['l'] and cl[j]['l'] < cl[j + 1]['l']: lst.append(cl[j]['l'])
        lst = lst[-200:]
        best = None
        for v in lst:
            if (v - fe) * d < 0 and abs(v - fe) <= lim and (best is None or (v - best) * d > 0): best = v
        return best

    def ord_a(self, close):
        P = self.P; L = self.L; d = L['d']
        if not (P['iEA'] and d != 0): return None
        lo, hi = min(L['ln'], L['S']), max(L['ln'], L['S'])
        bz = None; bp = -1; bne = None
        for p in range(self.kG, 8):
            for z in self.zones[p]:
                if not self.in_leg(z, d, lo, hi): continue
                hasO = P['iOb'] and z.ob
                if P['iFvg'] and not z.fU and not z.fA and not z.aS and not (hasO and self.ob_touched(z)): part = 0
                elif hasO and not z.oU and not z.oA and not z.aO: part = 1
                else: part = -1
                if part < 0: continue
                ne = z.mid if part == 1 else self.ne(z)
                if P['iLqA'] and not (L['lq'] is not None and (L['lq'] - ne) * d >= 0): continue
                if bne is None or (ne - bne) * d < 0:
                    bz = z; bp = part; bne = ne
        if bz is None: return None
        fe = self.fe(bz)
        sw = self.swing_beyond(d, fe, abs(L['X'] - L['S']) * P['iASw'] / 100)
        sb = fe if sw is None else sw
        sl = sb - d * self.buf(sb)
        f = self.fin(d, bne, sl, L['T'], L['Tf'], close)
        return None if f is None else f + (bz, bp)

    def msg(self, d, op, q, sl, tp, tg):
        P = self.P
        if not P['xWhOn']: return ''
        sy = P['xWhSym'] if P['xWhSym'] != '' else 'XAUUSD'
        tt = ',"tag":"' + tg + '"' if tg != '' else ''
        if op:
            return ('{"action":"' + ('buy' if d == 1 else 'sell') + '","symbol":"' + sy + '","volume":' + fmt_vol(q / P['xCs'])
                    + ',"sl_price":' + fmt_tick(sl) + ',"tp_price":' + fmt_tick(tp) + tt + '}')
        return '{"action":"' + ('closelong' if d == 1 else 'closeshort') + '","symbol":"' + sy + '"' + tt + '}'

    def orders(self, j, M):
        P = self.P; L = self.L; br = self.br; dd_ = self.d
        high, low, close = dd_.Hl[j], dd_.Ll[j], dd_.Cl[j]
        tagB = P['xWhTag'][:7]
        tag = lambda i: self.tags.get(i, tagB)
        calls = []
        # 1. fills of the waiting orders (the source is used: one trade per POI part / line / leg)
        oIds = [t.eid for t in br.open]
        newc = br.closed[self.ncF:]
        nId = [x.eid for x in newc]; nPx = [x.xpx for x in newc]; nEn = [x.px for x in newc]
        self.ncF = len(br.closed)
        for o in list(reversed(self.WO)):
            fm = o['id'] in oIds or o['id'] in nId
            fp = o['hasP'] and (o['id'] + 'p' in oIds or o['id'] + 'p' in nId)
            if not (fm or fp): continue
            if o['kind'] == 0:
                r = o['rc']
                if r['on']: self.r_off(r)
                if r['src'] == 2:
                    if r['leg'] == L['uid']: L['lnU'] = True
                elif r['src'] == 0: r['zn'].fU = True
                else: r['zn'].oU = True
            elif o['kind'] == 1:
                if o['part'] == 0: o['zn'].fU = True
                else: o['zn'].oU = True
            elif o['leg'] == L['uid']:
                L['g0U'] = True
            if o['hasP'] and not fp:
                calls.append(('C', o['id'] + 'p')); calls.append(('C', o['id'] + 'px'))
            if not fm:
                calls.append(('C', o['id'])); calls.append(('C', o['id'] + 'x'))
            eid = o['id'] if fm else o['id'] + 'p'
            px = next((t.px for t in br.open if t.eid == eid), None)
            if px is None: px = nEn[nId.index(eid)]
            self.TRS.append(dict(id=o['id'], d=o['d'], en=px, sl=o['sl'], tp=o['tp'], tpP=o['tpP'] if fp else None, rk=abs(px - o['sl']),
                                 tk=o['tk'], cls=o['cls'], bar=j, t0=dd_.Tl[j], m=fm, p=fp, be=False, mfe=None))
            self.fills += 1
            self.WO.remove(o)
        # 2. trades that closed
        for t in self.TRS:
            if t['m'] or t['p']:
                if t['m'] and t['id'] in nId: t['m'] = False
                if t['p'] and t['id'] + 'p' in nId: t['p'] = False
        for i in nId: self.tags.pop(i, None)
        # 3. open trades: break-even, trailing stop
        for t in self.TRS:
            if not (t['m'] or t['p']): continue
            d = t['d']; ns = t['sl']
            if j > t['bar']:
                t['mfe'] = (high if d == 1 else low) if t['mfe'] is None else (max(t['mfe'], high) if d == 1 else min(t['mfe'], low))
                if P['iBeOn'] and not t['be'] and (t['mfe'] - t['en']) * d >= P['iBeR'] * t['rk'] and (close - t['en']) * d > 0:
                    t['be'] = True
                    b = rt(t['en'])
                    if (b - ns) * d > 0: ns = b
            if P['iTrOn'] and t['tk'] >= 0:
                sH, sHt, sL, sLt = self.EN[t['tk']].swings()
                sw, swt = (sL, sLt) if d == 1 else (sH, sHt)
                if sw is not None and swt > t['t0']:
                    c2 = rt(sw - d * self.buf(sw))
                    if (c2 - ns) * d > 0 and (close - c2) * d > 0: ns = c2
            if ns != t['sl']:
                t['sl'] = ns
                if t['m']:
                    calls.append(('X', t['id'] + 'x', t['id'], ns, t['tp'], self.msg(d, False, 0, 0, 0, tag(t['id']))))
                if t['p']:
                    calls.append(('X', t['id'] + 'px', t['id'] + 'p', ns, t['tpP'], self.msg(d, False, 0, 0, 0, tag(t['id'] + 'p'))))
        # 4. waiting orders whose fixed target was reached first or with a close beyond the stop: that entry is spent
        for o in self.WO:
            d = o['d']
            if (o['fx'] and (high >= o['tp'] if d == 1 else low <= o['tp'])) or (close - o['sl']) * d <= 0:
                if o['kind'] == 0: o['rc']['spt'][o['ty']] = True
                elif o['kind'] == 1:
                    if o['part'] == 0: o['zn'].aS = True
                    else: o['zn'].aO = True
                elif o['leg'] == L['uid']: L['g0S'] = True
        # 5. candidates: one per reaction (its nearest entry type), entry A, entry G on the leg
        CA = []
        if L['d'] != 0 and not self.EN[self.kG].pend and not M['blk']:
            for r in self.RC:
                if not r['on']: continue
                best = None
                for ty in (1, 2, 3, 4, 5, 7, 8):
                    f = self.ord_r(r, ty, close)
                    if f is None: continue
                    ds = 0.0 if ty == 3 else abs(f[0] - close)
                    if best is None or ds < best[0]: best = (ds, ty, f)
                if best is not None:
                    _, ty, (en, sl, tp, fx) = best
                    CA.append(dict(id=TYN[ty] + '-' + str(r['uid']), kind=0, rc=r, zn=r['zn'], part=r['src'], leg=r['leg'], ty=ty, d=r['d'],
                                   en=en, sl=sl, tp=tp, fx=fx, cls=r['zk'], tk=r['k1'] if LVT[ty] == 1 else r['k2'],
                                   txt=('BUY ' if r['d'] == 1 else 'SELL ') + TYN[ty] + ' | ' + self.r_txt(r), hasP=False, tpP=None))
            a = self.ord_a(close)
            if a is not None:
                en, sl, tp, fx, z, part = a
                CA.append(dict(id='A-' + str(z.uid) + ('f' if part == 0 else 'o'), kind=1, rc=None, zn=z, part=part, leg=L['uid'], ty=0,
                               d=L['d'], en=en, sl=sl, tp=tp, fx=fx, cls=z.k, tk=max(ALN[z.k], self.kB),
                               txt=('BUY A | ' if L['d'] == 1 else 'SELL A | ') + TFN[z.k] + (' OB' if part == 1 else ' FVG'), hasP=False, tpP=None))
            if P['iEG0'] and not L['g0U'] and not L['g0S']:
                gsl = L['S'] - L['d'] * self.buf(L['S'])
                f = self.fin(L['d'], (P['iRR'] * gsl + L['T']) / (P['iRR'] + 1), gsl, L['T'], L['Tf'], close)
                if f is not None:
                    en, sl, tp, fx = f
                    CA.append(dict(id='G0-' + str(L['uid']), kind=2, rc=None, zn=None, part=-1, leg=L['uid'], ty=6, d=L['d'], en=en, sl=sl,
                                   tp=tp, fx=fx, cls=self.kG, tk=max(ALN[self.kG], self.kB),
                                   txt=('BUY G | ' if L['d'] == 1 else 'SELL G | ') + TFN[self.kG] + ' leg', hasP=False, tpP=None))
        dist = lambda o: 0.0 if o['ty'] == 3 else abs(o['en'] - close)
        # 6. one direction
        pos = br.pos()
        pd = 1 if pos > 0 else -1 if pos < 0 else 0
        keepD = 0; rev = False
        if CA:
            if pd == 0:
                bd = None
                for o in CA:
                    if bd is None or dist(o) < bd: bd = dist(o); keepD = o['d']
            else:
                keepD = pd
                if P['xRev'] and any(o['d'] == -pd for o in CA): keepD = -pd; rev = True
        busy = [t['cls'] for t in self.TRS if (t['m'] or t['p']) and not rev]
        WA = []
        for o in CA:
            if o['d'] != keepD: continue
            if not ((o['cls'] not in busy) if P['iMulti'] else (pd == 0 or rev)): continue
            ci = -1
            for jj, w in enumerate(WA):
                if not P['iMulti'] or w['cls'] == o['cls']: ci = jj
            if ci < 0: WA.append(o)
            elif dist(o) < dist(WA[ci]): WA[ci] = o
        # 7. time exits / reverse: every open trade by its own id
        if br.open and (M['fc'] or M['fri'] or rev):
            seen = []
            for t in br.open:
                if t.eid not in [s[0] for s in seen]: seen.append((t.eid, t.d))
            for eid, d in seen:
                calls.append(('Q', eid, 'Time flat' if M['fc'] else 'Weekend' if M['fri'] else 'Reverse', self.msg(d, False, 0, 0, 0, tag(eid))))
        # 8. cancel the waiting orders not wanted now, place / move the wanted ones
        want = [w['id'] for w in WA]
        for o in list(reversed(self.WO)):
            if o['id'] not in want:
                for s in ('', 'x', 'p', 'px'): calls.append(('C', o['id'] + s))
                self.tags.pop(o['id'], None); self.tags.pop(o['id'] + 'p', None)
                self.WO.remove(o)
        qs = P['xStep'] * P['xCs']
        for w in WA:
            d = w['d']
            rk = abs(w['en'] - w['sl'])
            q = math.floor(M['risk'] / rk / qs) * qs
            if P['xLev'] > 0: q = min(q, math.floor(M['eq'] * P['xLev'] / w['en'] / qs) * qs)
            li = next((i for i, o in enumerate(self.WO) if o['id'] == w['id']), -1)
            hadP = li >= 0 and self.WO[li]['hasP']
            tpP = rt(w['en'] + d * P['iPcR'] * rk)
            qa = math.floor(q * P['iPcP'] / 100 / qs) * qs if P['iPcOn'] else 0.0
            if qa < qs or (w['tp'] - tpP) * d <= 0: qa = 0.0
            qb = q - qa
            if qb >= qs:
                lim = None if w['ty'] == 3 else w['en']
                for pp in range(2 if qa > 0 else 1):
                    oid = w['id'] + ('p' if pp == 1 else '')
                    if oid not in self.tags:
                        self.ser += 1; self.tags[oid] = tagB + '-' + b36(self.ser)
                    tg = self.tags[oid]
                    qq = qa if pp == 1 else qb
                    tt = tpP if pp == 1 else w['tp']
                    calls.append(('E', oid, d, qq, lim, self.msg(d, True, qq, w['sl'], tt, tg)))
                    calls.append(('X', oid + 'x', oid, w['sl'], tt, self.msg(d, False, 0, 0, 0, tg)))
                if hadP and qa == 0:
                    calls.append(('C', w['id'] + 'p')); calls.append(('C', w['id'] + 'px'))
                    self.tags.pop(w['id'] + 'p', None)
                w['hasP'] = qa > 0; w['tpP'] = tpP
                if li < 0: self.WO.append(w)
                else: self.WO[li] = w
            elif li >= 0:
                for s in ('', 'x', 'p', 'px'): calls.append(('C', w['id'] + s))
                self.tags.pop(w['id'], None); self.tags.pop(w['id'] + 'p', None)
                self.WO.pop(li)
        return calls

    def bar(self, j):
        self.j = j
        M = self.money(j)
        for r in self.RC: r['dNow'] = False
        self.moments(j)
        return self.orders(j, M), M
