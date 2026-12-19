# indep.py - the rules of SMC OrderFlow v1.0 written again in plain Python (not from its Pine), compared after EVERY bar with
# the indicator's own Pine run (sofrun): FVG / OB first touches (chart + HTF, Dynamic mode), swing / level sweeps, previous
# day / week / month sweeps (own 17:00 New York calendar), equal highs / lows, the last bar of each supply / demand point,
# the per-structure leg state (leg start, pullback start, depth, HTF PB arm / window), the CONT / PB / HTF PB candidates
# (points, type, structure, grade, text), the score, the signals and each signal's label text / targets.
# Inputs taken from the Pine run (checked elsewhere): the structure engine (cmp_struct = the SMC file), the HTF engine
# values (cmp_htf), the order flow conditions b0..b14 / s0..s14, ATR, the time filters (fOk).
import sys, os, json, math, datetime
from zoneinfo import ZoneInfo
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sofrun as S
import ofrun as O
import bench as B

NYZ = ZoneInfo('America/New_York')
ISTZ = ZoneInfo('Asia/Kolkata')
NAN = float('nan')


def na(x):
    return x is None or (isinstance(x, float) and x != x)


def tday(ts):
    """trading day (date) of a UTC second: the New York day after 17:00 belongs to the next day"""
    return (datetime.datetime.fromtimestamp(ts, NYZ) + datetime.timedelta(hours=7)).date()


def mins(ts, z):
    t = datetime.datetime.fromtimestamp(ts, z)
    return t.hour * 60 + t.minute


def fok(P, ts, cs, rng, atrp, atr, atravg):
    """H37-40 written again: kill zones on the New York clock, news windows, ATR filter, IST hours / days"""
    m = mins(ts, NYZ)
    zin = [1200 <= m < 1440, 120 <= m < 300, 420 <= m < 600, 600 <= m < 720]
    kz = (not P('kzOn')) or any(P(k) and zin[j] for j, k in enumerate(('kzA', 'kzL', 'kzN', 'kzC')))
    t = datetime.datetime.fromtimestamp(ts, NYZ)
    tc = (ts + cs) * 1000; to = ts * 1000
    def hit(T):
        return tc > T - P('nwB') * 60000 and to < T + P('nwAft') * 60000
    def at(h, mi):
        return int(datetime.datetime(t.year, t.month, t.day, h, mi, tzinfo=NYZ).timestamp()) * 1000
    wd = t.weekday()            # Mon 0 .. Sun 6
    bday = sum(1 for k in range(1, t.day + 1) if datetime.date(t.year, t.month, k).weekday() < 5)
    auto = P('nwAuto') and wd < 5 and (((wd == 3 or (wd == 4 and t.day <= 7)) and hit(at(8, 30))) or (bday in (1, 3) and hit(at(10, 0))))
    news = P('nwOn') and (auto or any(P('nw%dOn' % j) and hit(P('nw%dT' % j)) for j in (1, 2, 3)))
    atb = P('atOn') and ((P('atBig') > 0 and not na(atrp) and rng > P('atBig') * atrp) or (P('atDead') > 0 and not na(atr) and not na(atravg) and atr < P('atDead') * atravg))
    mi = mins(ts, ISTZ)
    di = datetime.datetime.fromtimestamp(ts, ISTZ).weekday()
    dok = P(('dMon', 'dTue', 'dWed', 'dThu', 'dFri', 'dSat', 'dSun')[di])
    a, b = P('ssWin').split('-')
    a = int(a[:2]) * 60 + int(a[2:]); b = int(b[:2]) * 60 + int(b[2:])
    insess = (a <= mi < b) if a < b else (mi >= a or mi < b)
    ss = P('ssOn') and (not insess or not dok)
    return kz and not news and not atb and not ss


class Zones:
    """one timeframe of the Fractal FVG + OB rules, Dynamic mode"""

    def __init__(s):
        s.fu, s.fd, s.ou, s.od = [], [], [], []      # [top, bottom, key]
        s.wu, s.wd = {}, {}                          # key -> (top, bottom), insertion order
        s.pU = s.pD = False

    @staticmethod
    def test(lst, up, lo, hi, skip_new=0):
        keys = []
        n = len(lst) - skip_new
        for i in range(n - 1, -1, -1):
            t, b, k = lst[i]
            if (lo <= t) if up else (hi >= b):
                keys.append(k)
                del lst[i]
        del lst[:max(0, len(lst) - 8)]
        return keys

    def bar(s, nb, c1, c3, key, lo, hi):
        if nb:
            h1, l1 = c1
            h3, l3, o3, c3c = c3
            bu = not na(l1) and not na(h3) and l1 > h3
            be = not na(h1) and not na(l3) and h1 < l3
            bo = bu and (not s.pU or (not na(c3c) and not na(o3) and c3c < o3))
            so = be and (not s.pD or (not na(c3c) and not na(o3) and c3c > o3))
            s.pU, s.pD = bu, be
            if bu: s.fu.append([l1, h3, key])
            if be: s.fd.append([l3, h1, key])
            if bo: s.wu[key] = (h3, l3)
            if so: s.wd[key] = (h3, l3)
        hu = s.test(s.fu, True, lo, hi)
        hd = s.test(s.fd, False, lo, hi)
        out = [bool(hu), bool(hd)]
        for keys, w, o, up in ((hu, s.wu, s.ou, True), (hd, s.wd, s.od, False)):
            nrel = 0
            for k in keys:
                if k in w:
                    t, b = w.pop(k)
                    o.append([t, b, k]); nrel += 1
            while len(w) > 60:
                del w[next(iter(w))]
            out.append(bool(s.test(o, up, lo, hi, skip_new=nrel)))
        return out          # bull FVG, bear FVG, bull OB, bear OB touched


def swp(levels, up, hi, lo, cl):
    hit = False
    keep = []
    for v in levels:
        if (hi > v) if up else (lo < v):
            hit = hit or ((cl < v) if up else (cl > v))
        else:
            keep.append(v)
    levels[:] = keep
    return hit


def run(cs, date, n, ovr=None, maxrep=3, verbose=True):
    ovr = dict(ovr or {})
    n0 = O.find_index(cs, date)
    d = B.Data(cs, n0, n)
    env, _ = S.make(cs, n0, n, ovr=ovr, data=d)
    g = env.g
    I = lambda nm: g[nm]
    HTF = '15' if cs <= 60 else '60' if cs <= 300 else '240' if cs <= 900 else 'D' if cs <= 3600 else 'W' if cs <= 14400 else 'M'
    r = d.tfdata(HTF)
    # own D / W / M candles from the 1m base (trading day, ISO week of the trading day, calendar month of it)
    bt = d.bt
    days = [tday(int(x)) for x in bt]
    ids = {'D': [x.toordinal() for x in days], 'W': [(x.isocalendar()[0], x.isocalendar()[1]) for x in days],
           'M': [(x.year, x.month) for x in days]}
    agg = {}
    for tf in 'DWM':
        hi, lo, order = {}, {}, []
        for j, key in enumerate(ids[tf]):
            if key not in hi:
                hi[key], lo[key] = bt_h(d, j), bt_l(d, j); order.append(key)
            else:
                hi[key] = max(hi[key], bt_h(d, j)); lo[key] = min(lo[key], bt_l(d, j))
        agg[tf] = (hi, lo, order, {k: i for i, k in enumerate(order)})
    TFS = {'D': 86400, 'W': 604800, 'M': 2628000}
    cs_ = cs
    # chart bar -> its D / W / M key (by its open time)
    def key_of(tf, ts):
        x = tday(ts)
        return x.toordinal() if tf == 'D' else (x.isocalendar()[0], x.isocalendar()[1]) if tf == 'W' else (x.year, x.month)

    zc, zh = Zones(), Zones()
    swH, swL, eqH, eqL = [], [], [], []
    eqHp = eqHb = eqLp = eqLb = None
    plV = [None] * 6
    lpB = [-100000] * 6; lpS = [-100000] * 6
    lgB = [0] * 3; pbB = [0] * 3; dpB = [-100000] * 3
    hpA = [False] * 3; hpD = [0] * 3; hpT = [-100000] * 3; hpW = [-100000] * 3
    lastB = [-100000] * 15; lastS = [-100000] * 15
    lsB = lsS = -100000
    prevTier = None
    prevK = None
    P = lambda nm: ovr[nm] if nm in ovr else DEF[nm]
    PO = [P('p%dOn' % i) for i in range(6)]; PP = [P('p%dPt' % i) for i in range(6)]
    PN = ["Chart order block", "Chart FVG", "HTF order block / FVG", "Swing sweep", "Day / week / month sweep", "Equal highs / lows sweep"]
    NM = ["Volume spike", "Absorption", "Exhaustion", "Strong delta", "Delta divergence", "Stopping volume", "Effort vs result",
          "No supply / demand", "Delta flip", "Imbalance stacking", "Footprint imbalance", "MFI divergence", "OBV divergence", "RSI divergence", "HTF bias"]
    OFK = ['sp', 'ab', 'ex', 'sd', 'dv', 'st', 'ev', 'ns', 'fl', 'sk', 'fp', 'mf', 'ob', 'rs', 'hb']
    ON = [P(k + 'On') for k in OFK]; PT = [P(k + 'Pt') for k in OFK]; MU = [P(k + 'Mu') for k in OFK]
    lvPct = P('lvPct'); poiWin = P('poiWin')
    stat = dict(bad=0, sigB=0, sigS=0, cand=0, types=[0, 0, 0], grades=[0, 0], poi=[0] * 12, lv=[0, 0, 0], htfpb_arm=0)
    rep = 0
    boxes = []
    atrPrev = NAN
    stat['fok_off'] = 0
    fmt = lambda v: ('%d' % v) if float(v) == int(v) else repr(float(v))
    for i in range(n):
        env.step(i, n)
        hi_, lo_, cl_ = d.Hl[i], d.Ll[i], d.Cl[i]
        e = g['eC']
        diffs = []
        # ---- zones
        zcv = zc.bar(i > 0, (d.Hl[i - 1] if i >= 1 else NAN, d.Ll[i - 1] if i >= 1 else NAN),
                     tuple((d.Hl[i - 3], d.Ll[i - 3], d.Ol[i - 3], d.Cl[i - 3]) if i >= 3 else (NAN,) * 4), i, lo_, hi_)
        k = r['k'][i]
        nbH = prevK is not None and k != prevK
        prevK = k
        def hc(j, a):
            return r[a][j] if j >= 0 else NAN
        zhv = zh.bar(nbH, (hc(k - 1, 'h'), hc(k - 1, 'l')), (hc(k - 3, 'h'), hc(k - 3, 'l'), hc(k - 3, 'o'), hc(k - 3, 'c')), i, lo_, hi_)
        pz = [g['zCfb'], g['zCfs'], g['zCob'], g['zCos'], g['zHfb'], g['zHfs'], g['zHob'], g['zHos']]
        if [bool(x) for x in pz] != zcv + zhv: diffs.append(('zones', pz, zcv + zhv))
        # ---- swing sweeps: pivots + the 3 structures' levels before this bar
        swU = swp(swH, True, hi_, lo_, cl_)
        swD = swp(swL, False, hi_, lo_, cl_)
        if prevTier:
            for (cp, fp, tr, th, tl) in prevTier:
                for v, up in ((cp, True), (fp, False), (th if tr == 1 else NAN, True), (tl if tr == -1 else NAN, False)):
                    if na(v): continue
                    if up and hi_ > v and cl_ < v: swU = True
                    if not up and lo_ < v and cl_ > v: swD = True
        for v, lst in ((e.phP, swH), (e.aPhP, swH), (e.plP, swL), (e.aPlP, swL)):
            if not na(v):
                lst.append(v); del lst[:max(0, len(lst) - 8)]
        # ---- previous day / week / month
        dwU = dwD = False
        tb = d.Tl[i]
        for j, tf in enumerate('DWM'):
            hi_d, lo_d, order, pos = agg[tf]
            kk = key_of(tf, tb)
            p = pos.get(kk)
            prev = order[p - 1] if p is not None and p >= 1 else None
            for up, v in ((True, hi_d[prev] if prev is not None else None), (False, lo_d[prev] if prev is not None else None)):
                jj = 2 * j + (0 if up else 1)
                if v is None or plV[jj] == v or cs_ >= TFS[tf]: continue
                if (hi_ > v) if up else (lo_ < v):
                    plV[jj] = v
                    if up and cl_ < v: dwU = True
                    if not up and cl_ > v: dwD = True
        # ---- equal highs / lows from the internal pivots
        eqU = swp(eqH, True, hi_, lo_, cl_)
        eqD = swp(eqL, False, hi_, lo_, cl_)
        atr = g['atrV']
        for up in (True, False):
            p, b = (e.aPhP, e.aPhB) if up else (e.aPlP, e.aPlB)
            if na(p): continue
            q, qb = (eqHp, eqHb) if up else (eqLp, eqLb)
            if q is not None and b > qb and b - qb <= 300 and not na(atr) and abs(p - q) <= 0.1 * atr:
                m = max(p, q) if up else min(p, q)
                seg = d.Hl[max(0, qb + 1):b] if up else d.Ll[max(0, qb + 1):b]
                if all((x <= m) if up else (x >= m) for x in seg):
                    lst = eqH if up else eqL
                    lst.append(m); del lst[:max(0, len(lst) - 5)]
            if up: eqHp, eqHb = p, b
            else: eqLp, eqLb = p, b
        pw = [g['swU'], g['swD'], g['dwU'], g['dwD'], g['eqU'], g['eqD']]
        if [bool(x) for x in pw] != [swU, swD, dwU, dwD, eqU, eqD]: diffs.append(('sweeps', pw, [swU, swD, dwU, dwD, eqU, eqD]))
        # ---- points: last bar per type
        poB = [zcv[2], zcv[0], zhv[0] or zhv[2], swD, dwD, eqD]
        poS = [zcv[3], zcv[1], zhv[1] or zhv[3], swU, dwU, eqU]
        for j in range(6):
            if poB[j]: lpB[j] = i; stat['poi'][j] += 1
            if poS[j]: lpS[j] = i; stat['poi'][6 + j] += 1
        def poi(dd, since, incl, win):
            pts = 0; tx = ''
            for j in range(6):
                b = lpB[j] if dd == 1 else lpS[j]
                if PO[j] and ((b >= since) if incl else (b > since)) and i - b < win:
                    pts += PP[j]; tx += '\n+%d  %s' % (PP[j], PN[j])
            return pts, tx, tx != ''
        # ---- HTF line / arm
        qTr, qS, qX = g['qTr'], g['qS'], g['qX']
        hL5 = NAN
        if not na(qTr) and not na(qX) and not na(qS) and (qX - qS) * qTr > 0:
            hL5 = qX - (qX - qS) * lvPct / 100
        armB = (zhv[0] or zhv[2]) and qTr == 1 and not na(hL5) and lo_ <= hL5
        armS = (zhv[1] or zhv[3]) and qTr == -1 and not na(hL5) and hi_ >= hL5
        # ---- per structure
        tiers = (e.tM, e.tI, e.tN)
        mEv = e.tM.eu > 0 or e.tM.ed > 0
        iEv = e.tI.eu > 0 or e.tI.ed > 0
        cand = {1: None, -1: None}      # side -> (c, ty, k, a, tx, l)
        aOnly = P('grMode') == 'A only'
        def take(side, c, ty, kk, a, tx, l):
            if not (a or not aOnly): return
            cur = cand[side]
            if cur is None or c > cur[0]: cand[side] = (c, ty, kk, a, tx, l)
        UT = [P('uM'), P('uI'), P('uN')]
        for kk, t in enumerate(tiers):
            dd = t.tr
            rs = (kk == 1 and mEv) or (kk == 2 and (mEv or iEv))
            if rs or t.eu > 0 or t.ed > 0:
                lgB[kk] = pbB[kk] = i
            elif prevTier is not None:
                pcp, pfp, ptr, pth, ptl = prevTier[kk]
                if (dd == 1 and hi_ > pth) or (dd == -1 and lo_ < ptl): pbB[kk] = i
            if dd == 1:
                Sv = t.lo if na(t.f.p) else t.f.p; X = t.hi
            elif dd == -1:
                Sv = t.hi if na(t.c.p) else t.c.p; X = t.lo
            else:
                Sv = X = NAN
            ok = dd != 0 and not na(X) and not na(Sv) and (X - Sv) * dd > 0
            L = X - (X - Sv) * lvPct / 100 if ok else NAN
            if ok and ((lo_ <= L) if dd == 1 else (hi_ >= L)) and i > pbB[kk]: dpB[kk] = i
            if hpA[kk] and qTr != hpD[kk]: hpA[kk] = False
            if rs or t.eu == 2 or t.ed == 2:
                hpW[kk] = i if (hpA[kk] and dd == hpD[kk]) else -100000
                hpA[kk] = False
            if dd != 0 and not na(qTr) and dd == -qTr and (armB if dd == -1 else armS):
                hpA[kk] = True; hpD[kk] = -dd; hpT[kk] = i; stat['htfpb_arm'] += 1
            if UT[kk] and ok:
                if P('ctOn') and i > pbB[kk] and (t.sg or not P('sgOnly')):
                    pp, tx, anyp = poi(dd, pbB[kk], False, poiWin)
                    dp = P('dpOn') and dpB[kk] > pbB[kk] and i - dpB[kk] < poiWin
                    if anyp or dp:
                        ag = P('haOn') and qTr == dd
                        sg = P('sgOn') and t.sg
                        txt = '\n+%d  CONT (with the leg)' % P('ctPt')
                        if dp: txt += '\n+%d  Deep: reached the %s%% line' % (P('dpPt'), fmt(lvPct))
                        if ag: txt += '\n+%d  HTF trend agrees' % P('haPt')
                        if sg: txt += '\n+%d  Strong leg' % P('sgPt')
                        take(dd, P('ctPt') + pp + (P('dpPt') if dp else 0) + (P('haPt') if ag else 0) + (P('sgPt') if sg else 0), 0, kk,
                             qTr == dd and anyp, txt + tx, L)
                if P('pbOn') and (cl_ - L) * dd > 0:
                    pp, tx, anyp = poi(-dd, lgB[kk], True, poiWin)
                    if anyp:
                        ag = P('haOn') and qTr == -dd
                        txt = '\n+%d  PB (pullback of the leg)' % P('pbPt') + ('\n+%d  HTF trend agrees' % P('haPt') if ag else '')
                        take(-dd, P('pbPt') + pp + (P('haPt') if ag else 0), 1, kk, qTr == -dd, txt + tx, L)
            if UT[kk] and P('hpOn'):
                hd = hpD[kk]
                win = i - hpW[kk] < poiWin and dd == hd and qTr == hd
                ea = P('hpEarly') and hpA[kk] and i - hpT[kk] < poiWin
                if win or ea:
                    pp, tx, anyp = poi(hd, hpT[kk], True, 1000000)
                    txt = '\n+%d  HTF PB (%s at an HTF zone)' % (P('hpPt'), 'chart turned back' if win else 'early')
                    if P('haOn'): txt += '\n+%d  HTF trend agrees' % P('haPt')
                    if P('dpOn'): txt += '\n+%d  Deep: beyond the HTF %s%% line' % (P('dpPt'), fmt(lvPct))
                    take(hd, P('hpPt') + pp + (P('haPt') if P('haOn') else 0) + (P('dpPt') if P('dpOn') else 0), 2, kk, True, txt + tx, NAN)
        prevTier = [(t.c.p, t.f.p, t.tr, t.hi, t.lo) for t in tiers]
        for side, cd in ((1, g['cdB']), (-1, g['cdS'])):
            mine = cand[side]
            pine = None if cd.c < 0 else (cd.c, cd.ty, cd.lv, bool(cd.a), cd.tx, B.norm(cd.l))
            mine_n = None if mine is None else (mine[0], mine[1], mine[2], bool(mine[3]), mine[4], B.norm(mine[5]))
            if pine != mine_n: diffs.append(('cand', side, pine, mine_n))
        # ---- time filters
        myok = fok(P, int(d.Tl[i]), cs, hi_ - lo_, atrPrev, g['atrV'], g['atrAvg'])
        stat['fok_off'] += (not myok)
        if bool(g['fOk']) != myok: diffs.append(('fOk', g['fOk'], myok))
        atrPrev = g['atrV']
        # ---- score and signals
        conf = True
        sc = {1: 0, -1: 0}; of = {1: 0, -1: 0}; okk = {1: True, -1: True}; tx = {1: '', -1: ''}; mx = 0
        allM = P('scMode') == 'All must agree'
        for j in range(15):
            bj, sj = bool(g['b%d' % j]), bool(g['s%d' % j])
            if j < 14:
                if bj: lastB[j] = i
                if sj: lastS[j] = i
            if ON[j]:
                mx += PT[j]
                for side, act in ((1, bj if j == 14 else i - lastB[j] < P('scWin')), (-1, sj if j == 14 else i - lastS[j] < P('scWin'))):
                    if act:
                        sc[side] += PT[j]; of[side] += PT[j] if j < 14 else 0; tx[side] += '\n+%d  %s' % (PT[j], NM[j])
                    elif MU[j] or allM:
                        okk[side] = False
        cmx = max(P('ctPt') + (P('dpPt') if P('dpOn') else 0) + (P('sgPt') if P('sgOn') else 0) if P('ctOn') else 0,
                  P('pbPt') if P('pbOn') else 0, P('hpPt') + (P('dpPt') if P('dpOn') else 0) if P('hpOn') else 0)
        cmx += (P('haPt') if P('haOn') else 0) + sum(PP[j] for j in range(6) if PO[j])
        mxt = mx + cmx
        to = {s_: sc[s_] + (cand[s_][0] if cand[s_] else -1) for s_ in (1, -1)}
        sig = {s_: conf and bool(g['fOk']) and okk[s_] and cand[s_] is not None and of[s_] >= P('ofMin') and (allM or to[s_] >= P('scMin'))
               for s_ in (1, -1)}
        if sig[1] and sig[-1]:
            sig[1], sig[-1] = to[1] > to[-1], to[-1] > to[1]
        if P('nrOn'):
            sig[1] = sig[1] and i - lsB >= P('nrN')
            sig[-1] = sig[-1] and i - lsS >= P('nrN')
        if sig[1]:
            lsB = i
            if P('nrOpp'): lsS = -100000
        if sig[-1]:
            lsS = i
            if P('nrOpp'): lsB = -100000
        if (bool(g['sigB']), bool(g['sigS'])) != (sig[1], sig[-1]): diffs.append(('signal', g['sigB'], g['sigS'], sig[1], sig[-1], to, of))
        if (g['toB'], g['toS'], g['mx'], g['txB'], g['txS']) != (to[1], to[-1], mxt, tx[1], tx[-1]):
            diffs.append(('score', (g['toB'], g['toS'], g['mx']), (to[1], to[-1], mxt)))
        for s_ in (1, -1):
            if cand[s_]:
                stat['cand'] += 1
        # ---- open boxes: cut at the stop / final TP candle (stop first in a tie), a new signal (tlNew) or tlLen candles
        for bx in boxes:
            if not bx['done'] and i > bx['sb']:
                nT = len(bx['tp'])
                if (lo_ <= bx['sl']) if bx['dr'] > 0 else (hi_ >= bx['sl']):
                    bx['done'] = True; bx['sh'] = True
                else:
                    for kq in range(bx['hit'], nT):
                        if (hi_ >= bx['tp'][kq]) if bx['dr'] > 0 else (lo_ <= bx['tp'][kq]):
                            bx['hit'] = kq + 1
                    if bx['hit'] >= nT or (P('tlNew') and (sig[1] or sig[-1])) or i - bx['sb'] >= P('tlLen'):
                        bx['done'] = True
                bx['right'] = i
        # ---- the signal's label text and targets
        if sig[1] or sig[-1]:
            s_ = 1 if sig[1] else -1
            c = cand[s_]
            stat['sigB' if s_ == 1 else 'sigS'] += 1; stat['types'][c[1]] += 1; stat['grades'][0 if c[3] else 1] += 1; stat['lv'][c[2]] += 1
            nm = ['CONT', 'PB', 'HTF PB'][c[1]] + (' BUY ' if s_ == 1 else ' SELL ') + ('A' if c[3] else 'B') + ' (' + 'MIN'[c[2]] + ')'
            if P('scStr'): nm += ' %d/%d' % (to[s_], mxt)
            lab = g['lbA'][-1] if P('lbOn') else None
            if lab is not None and lab.d.get('text') != nm: diffs.append(('label', lab.d.get('text'), nm))
            bfU, bfV = P('bfU'), P('bfV')
            pip = P('pipIn') if P('pipIn') > 0 else 0.01 * 10
            bf = bfV * pip if bfU == 'Pips' else cl_ * bfV / 100 if bfU == '% of price' else bfV
            sl = lo_ - bf if s_ == 1 else hi_ + bf
            rk = max(abs(cl_ - sl), 0.01)
            tpR = sorted([P('tp1R'), P('tp2R'), P('tp3R'), P('tp4R')][:P('tpN')])
            tps = [cl_ + x * s_ * rk for x in tpR]
            if P('pbTp50') and c[1] == 1 and (c[5] - cl_) * s_ > 0:
                tps = [y for y in tps if (y - c[5]) * s_ < 0] + [c[5]]
            if P('tlOn'):
                if len(boxes) >= P('tlKeep'): boxes.pop(0)
                boxes.append(dict(sb=i, dr=s_, sl=sl, tp=tps, hit=0, done=False, sh=False, right=i + 1))
                o = g['osA'][-1]
                if [B.norm(x) for x in o.tp] != [B.norm(x) for x in tps] or B.norm(o.sl) != B.norm(sl):
                    diffs.append(('box', list(o.tp), tps, o.sl, sl))
        if P('tlOn'):
            po = g['osA']
            pv = [(o.sb, B.norm(o.sl), tuple(B.norm(x) for x in o.tp), o.hit, bool(o.done), o.bS.d.get('right'), o.bT.d.get('right'),
                   (o.lb[0].d.get('text', '').endswith(' hit') if P('tlTxt') else None),
                   (tuple(l.d.get('text', '').endswith(' hit') for l in o.lb[1:]) if P('tlTxt') else None)) for o in po]
            mv = [(bx['sb'], B.norm(bx['sl']), tuple(B.norm(x) for x in bx['tp']), bx['hit'], bx['done'], bx['right'], bx['right'],
                   (bx['sh'] if P('tlTxt') else None), (tuple(kq < bx['hit'] for kq in range(len(bx['tp']))) if P('tlTxt') else None)) for bx in boxes]
            if pv != mv: diffs.append(('boxes', pv[-3:], mv[-3:]))
            stat['box_done'] = sum(1 for bx in boxes if bx['done'])
        if diffs:
            stat['bad'] += 1
            if rep < maxrep and verbose:
                rep += 1
                print('DIFF bar', i, 't', d.Tl[i])
                for x in diffs[:4]: print('   ', str(x)[:900])
    stat['days'] = round((d.Tl[-1] - d.Tl[0]) / 86400.0, 1)
    return stat


def bt_h(d, j): return round(float(d.bh[j]), 2)
def bt_l(d, j): return round(float(d.bl[j]), 2)


# the indicator's defaults (read from its inputs)
def defaults():
    import re
    out = {}
    for l in open(S.SRC, encoding='utf-8'):
        m = re.match(r'^(\w+)\s*=\s*input\.(\w+)\((.*)$', l)
        if not m: continue
        nm, kind, rest = m.groups()
        a = rest.split(',')[0].strip()
        if kind == 'bool': out[nm] = a == 'true'
        elif kind == 'int': out[nm] = int(a)
        elif kind == 'float': out[nm] = float(a)
        elif kind in ('string', 'timeframe', 'session', 'symbol'): out[nm] = a.strip('"')
        elif kind == 'time':
            ts = re.search(r'timestamp\("([^"]+)"\)', rest).group(1)
            out[nm] = int(datetime.datetime.fromisoformat(ts).replace(tzinfo=datetime.timezone.utc).timestamp()) * 1000
    return out


DEF = defaults()

if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    print(json.dumps(run(cs, date, n, ovr)))
