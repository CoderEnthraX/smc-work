# planted_v2.py - planted bugs: each one small change to the v2.0 strategy's Pine; cmp2 (Pine vs indep2) must find a difference
# python3 planted_v2.py [check]     check = only test that every original text occurs exactly once in the file
import sys, json, os
from multiprocessing import Pool
import cmp2 as C

ALL = dict(iEA=True, iEB=True, iEC=True, iED=True, iEE=True, iEF=True, iEG0=True, iEG1=True, iEG2=True)
MGMT = dict(iBeOn=True, iPcOn=True, iTrOn=True)
R = {
    'A':    (900, '2024-05-06', 6000, dict(ALL)),
    'A1':   (900, '2024-05-06', 6000, dict(iEA=True, iEB=False, iED=False)),
    'LQ':   (900, '2024-05-06', 6000, dict(ALL, iLqA=True, iSwB=True)),
    'CAP':  (900, '2023-03-06', 6000, dict(ALL, iZCap=3, iPct=61.8, iNear=25.0, iASw=30.0)),
    'NOF':  (900, '2024-05-06', 6000, dict(ALL, iFvg=False)),
    'MINR': (900, '2024-05-06', 6000, dict(ALL, iTgM='R multiple', iRR=2.0, iMinR=1.5)),
    'LOW':  (900, '2023-03-06', 6000, dict(ALL, iSg2=False, iTgL='Lower leg', iTgM='Structure')),
    'MG':   (900, '2024-05-06', 6000, dict(ALL, iSg1=False, **MGMT)),
    'PC':   (900, '2023-03-06', 6000, dict(ALL, iSg1=False, iPcOn=True, iPcP=30, iPcR=1.5)),
    'TR':   (900, '2025-01-06', 6000, dict(ALL, iSg1=False, iTrOn=True)),
    'MU':   (900, '2024-05-06', 6000, dict(ALL, iSg1=False, iSg2=False, iMulti=True)),
    'RV':   (900, '2023-03-06', 6000, dict(ALL, iSg1=False, xRev=True)),
    'MON':  (900, '2024-05-06', 6000, dict(ALL, iSg1=False, xRkM='% of equity', xRkP=1.0, xFlOn=True, xFlMost=300.0,
                                            xPsOn=True, xPsN=2, xPsD=1, xDlOn=True, xDlA=100.0)),
    'TE':   (900, '2025-01-06', 6000, dict(ALL, iSg1=False, xFcOn=True, xFriOn=True)),
    'RT':   (900, '2023-03-06', 6000, dict(ALL, iRtN=True, iRtS=False)),
    'M15':  (60, '2025-03-03', 20000, dict(ALL, iSg1=False, iLegTf='15m', **MGMT)),
}
P = [
    # POI zones
    ('ob_colour', 'not s.pB or s.cC.get(0) < s.cO.get(0)', 'not s.pB or s.cC.get(0) > s.cO.get(0)', 'A'),
    ('zone_death_eq', 'if (c.c - f_fe(z)) * z.d < 0', 'if (c.c - f_fe(z)) * z.d <= 0', 'A'),
    ('zone_death_ne', 'if (c.c - f_fe(z)) * z.d < 0', 'if (c.c - f_ne(z)) * z.d < 0', 'A'),
    ('zone_cap', 'if cnt > iZCap', 'if cnt > iZCap + 1', 'CAP'),
    ('fvg_gap_eq', 'bool bu = c.l > h0', 'bool bu = c.l >= h0', 'A'),
    ('zx_te', 'if z.te < c.te', 'if z.te <= c.te', 'A'),
    ('ztch_swap', 'z.d == -1 ? math.max(z.zx, a) : math.min(z.zx, a)', 'z.d == -1 ? math.min(z.zx, a) : math.max(z.zx, a)', 'A'),
    ('obT_far', 'not na(t) and (t - z.mid) * z.d <= 0', 'not na(t) and (t - f_fe(z)) * z.d <= 0', 'A'),
    ('ne_noFvg', 'iFvg ? (z.d == -1 ? z.bot : z.top) : z.mid', 'iFvg ? (z.d == -1 ? z.bot : z.top) : (z.d == -1 ? z.bot : z.top)', 'NOF'),
    ('inleg_eq', 'math.max(a, b) >= lo and math.min(a, b) <= hi', 'math.max(a, b) > lo and math.min(a, b) <= hi', 'A'),
    # leg, liquidity, retracement
    ('liq_sw_eq', 'hj > e.bH.get(j - 1) and hj > e.bH.get(j + 1)', 'hj >= e.bH.get(j - 1) and hj > e.bH.get(j + 1)', 'A'),
    ('liq_tp_col', 'bool tp = e.bS.get(j) == -d and', 'bool tp = e.bS.get(j) == d and', 'A'),
    ('liq_tp_eq', '(run - wj) * d > 0', '(run - wj) * d >= 0', 'A'),
    ('liq_pick', 'lq := na(lq) ? hj : d == -1 ? math.min(lq, hj) : math.max(lq, hj)', 'lq := na(lq) ? hj : d == -1 ? math.max(lq, hj) : math.min(lq, hj)', 'A'),
    ('liq_j0', 'int j0 = math.max(sb + 1 - base, 1)', 'int j0 = math.max(sb - base, 1)', 'A'),
    ('legv_line', 'X - (X - S) * iPct / 100, na(bs)', 'S + (X - S) * iPct / 100, na(bs)', 'CAP'),
    ('runX_eq', 'if na(LG.runX) or (ex - LG.runX) * d > 0', 'if na(LG.runX) or (ex - LG.runX) * d >= 0', 'A'),
    ('rx_reset', 'LG.tX   := c.te\n            LG.rx   := na', 'LG.tX   := c.te', 'A'),
    ('tX_rule', 'st > LG.tX and', 'st >= LG.tX and', 'A'),
    ('lqT_eq', 'bool lqT = not na(LG.lq) and not na(LG.rx) and (LG.rx - LG.lq) * d < 0', 'bool lqT = not na(LG.lq) and not na(LG.rx) and (LG.rx - LG.lq) * d <= 0', 'A'),
    ('near_sign', '(sp - (LG.ln + d * math.abs(LG.X - LG.S) * iNear / 100)) * d <= 0', '(sp - (LG.ln - d * math.abs(LG.X - LG.S) * iNear / 100)) * d <= 0', 'A'),
    ('zone_newest', '(na(bz) or z.te > bz.te)', '(na(bz) or z.te < bz.te)', 'A'),
    ('aln_ge', 'if na(bz) and k >= math.max(ALN.get(p), kB)', 'if na(bz) and k > math.max(ALN.get(p), kB)', 'A'),
    ('okB_ne', 'bool okB = not iSwB or (sp - f_fe(z)) * d < 0', 'bool okB = not iSwB or (sp - f_ne(z)) * d < 0', 'LQ'),
    ('okA_part', '(LG.lq - (part == 1 ? z.mid : f_ne(z))) * d >= 0', '(LG.lq - (part == 1 ? f_ne(z) : z.mid)) * d >= 0', 'LQ'),
    ('fU_r0', 'not z.fU and not z.fA and not (hasO and f_obT(z)) ? 0 : -1', 'not z.fA and not (hasO and f_obT(z)) ? 0 : -1', 'A'),
    ('retr_strong', 'if d == -ld and (sg or not iRtS) and na(LG.rSt)', 'if d == -ld and (sg or iRtS) and na(LG.rSt)', 'A'),
    ('retr_end', 'else if d == ld and not na(LG.rSt) and not f_reached()', 'else if d == ld and not na(LG.rSt)', 'A'),
    ('retr_needed', 'LG.rSt <= st))', 'LG.rSt < st))', 'RT'),
    # reactions, events
    ('bos_renew', 'r.k2 := -1\n                    f_spt(r, 0)', 'r.k2 := -1\n                    f_spt(r, 1)', 'A'),
    ('r2_time', 'st > r.t and f_r2(r, k, sp, st)', 'st >= r.t and f_r2(r, k, sp, st)', 'A'),
    ('r2_edge', 'z.te < st and (sp - f_ne(z)) * r.d <= 0', 'z.te < st and (sp - f_fe(z)) * r.d <= 0', 'A'),
    ('rcChk_k2', 'r.k2 := -1\n                f_spt(r, 2)', 'r.k2 := -1', 'A'),
    ('group_order', '(evT.get(j) * 8 + 7 - evK.get(j)) * 2', '(evT.get(j) * 8 + evK.get(j)) * 2', 'A'),
    ('comp_kB', 'if cc.k >= kB', 'if cc.k > kB', 'M15'),
    ('low_key', 't1, wE.get(j), time))', 't1, wE.get(j), na))', 'A'),
    ('path_step', 'if c0.k <= kC\n            f_step(c0)', 'if c0.k < kC\n            f_step(c0)', 'M15'),
    # orders
    ('fin_whichever', 'd == 1 ? math.min(tsr, trr) : math.max(tsr, trr)', 'd == 1 ? math.max(tsr, trr) : math.min(tsr, trr)', 'A'),
    ('fin_fx', 'tp == trr or tf', 'tp == trr and tf', 'A'),
    ('fin_minR', '>= iMinR * rk - 1e-9', '>= iMinR * rk * 1.1', 'MINR'),
    ('fin_close', 'and (tp - close) * d > 0 and (close - sl) * d > 0', 'and (tp - close) * d > 0', 'A'),
    ('line_stop', '(r.d == 1 ? math.min(S, LG.rx) : math.max(S, LG.rx)) : S', '(r.d == 1 ? math.max(S, LG.rx) : math.min(S, LG.rx)) : S', 'A'),
    ('tgt_lower', 'int tl = math.min(TGL, lv)', 'int tl = TGL', 'LOW'),
    ('entryD', 'ty == 3 ? (r.dNow ? close : na)', 'ty == 3 ? close', 'A'),
    ('entryG', '(r.dNow ? close : na) : (iRR * sl + ts) / (iRR + 1)', '(r.dNow ? close : na) : (iRR * sl + ts) / (iRR + 2)', 'A'),
    ('lastPoi_cmp', 'if na(best) or (ne - best) * d < 0', 'if na(best) or (ne - best) * d > 0', 'A'),
    ('swB_lim', 'math.abs(v - fe) <= lim and', 'math.abs(v - fe) <= lim * 2 and', 'A1'),
    ('ordA_pick', '(na(bne) or (ne - bne) * d < 0)', '(na(bne) or (ne - bne) * d > 0)', 'A1'),
    ('ordA_aS', 'not z.fU and not z.fA and not z.aS and not (hasO', 'not z.fU and not z.fA and not (hasO', 'A1'),
    ('spent_fx', 'if (o.fx and (o.d == 1 ? high >= o.tp : low <= o.tp))', 'if ((o.d == 1 ? high >= o.tp : low <= o.tp))', 'A'),
    ('spent_close_eq', 'or (close - o.sl) * o.d <= 0', 'or (close - o.sl) * o.d < 0', 'A'),
    ('nearest_type', 'if na(bd) or ds < bd\n                            bt := ty', 'if na(bd) or ds > bd\n                            bt := ty', 'A'),
    ('busy_cls', 'busy.push(t.cls)', 'busy.push(t.tk)', 'MU'),
    ('qty_round', 'float q = math.floor(xRisk / rk / qs) * qs', 'float q = math.round(xRisk / rk / qs) * qs', 'A'),
    ('partial_tp', 'float tpP = math.round_to_mintick(w.en + w.d * iPcR * rk)', 'float tpP = math.round_to_mintick(w.en + w.d * iPcR * rk * 2)', 'PC'),
    ('be_r', '(t.mfe - t.en) * t.d >= iBeR * t.rk', '(t.mfe - t.en) * t.d >= iBeR * t.rk * 1.2', 'MG'),
    ('trail_time', 'if not na(sw) and swt > t.t0', 'if not na(sw)', 'TR'),
    ('rev_side', 'if xRev and o.d == -pd', 'if xRev and o.d == pd', 'RV'),
    # money, time exits
    ('pause_days', 'xPause := xPsD', 'xPause := xPsD - 1', 'MON'),
    ('fc_ge', 'xFc := f0 > (na(xPc) ? time : xPc)', 'xFc := f0 >= (na(xPc) ? time : xPc)', 'TE'),
    ('daily_lim', 'bool xDlBlk = xDlOn and xEq - xDay0 <= -xDlA', 'bool xDlBlk = xDlOn and xEq - xDay0 <= -xDlA * 1.5', 'MON'),
    ('floor_pct', 'math.max(0, cu) * xFlPct / 100)', 'math.max(0, cu) * xFlPct / 50)', 'MON'),
    # engine
    ('pkey', 'e.pKey := key', 'e.pKey := key + 1', 'A'),
    ('brk_hiB', 'if na(e.hi) or e.h > e.hi', 'if na(e.hi) or e.h >= e.hi', 'A'),
    ('minor_swing', 'if h1 > e.bH.get(m - 3) and h1 > h', 'if h1 >= e.bH.get(m - 3) and h1 > h', 'A1'),
    ('ag_slb', 'if (not na(cl) and time_close >= cl) or slb', 'if (not na(cl) and time_close >= cl)', 'A'),
    ('resolve_q', 'e.qT.get(i))\n            f_brk(e, upC)', 'e.qT.get(i))\n            f_brk(e, na)', 'A'),
]
SRC = '/home/user/smc-work/SMC_Fractal_Strategy_by_EnthraX_v2.0.txt'


def one(p):
    nm, a, b, rk = p
    cs, date, n, ov = R[rk]
    try:
        r = C.compare(cs, date, n, dict(ov), maxrep=1, stop_at=1, extra=((a, b),), quiet=True)
        bad = r['bad'] + (0 if r['trades_same'] else 1)
        out = dict(name=nm, run=rk, caught=bad > 0, bad=r['bad'], first=r['first'], trades_same=r['trades_same'])
    except Exception as e:
        out = dict(name=nm, run=rk, caught=True, error=repr(e)[:300])
    print(json.dumps(out), flush=True)
    return out


if __name__ == '__main__':
    s = open(SRC).read()
    ok = True
    for nm, a, b, rk in P:
        c = s.count(a)
        if c != 1:
            print('NOT UNIQUE', nm, c); ok = False
    print('texts checked', len(P), 'ok' if ok else 'FIX THEM')
    if not ok or (len(sys.argv) > 1 and sys.argv[1] == 'check'):
        sys.exit(0 if ok else 1)
    with Pool(int(os.environ.get('NP', '4'))) as pool:
        res = pool.map(one, P, chunksize=1)
    json.dump(res, open('planted_v2.json', 'w'), indent=0)
    print('CAUGHT %d of %d' % (sum(r['caught'] for r in res), len(res)))
    for r in res:
        if not r['caught']: print('  missed', r['name'], r['run'])
