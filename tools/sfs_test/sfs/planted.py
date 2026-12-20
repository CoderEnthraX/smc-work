# planted bugs: each one small change to the strategy's Pine; the comparison must find a difference
import sys, json, os
from multiprocessing import Pool
import cmp_ind as CI
import cmp_swp as CW
ALLE = dict(iEA=True, iEB=True, iEC=True, iED=True, iEE=True, iEF=True, iEG0=True, iEG1=True, iEG2=True)
BASE = dict(iHtf='1h', iMtf='15m', iSgM=False, iSg1=False, iSg2=False, iSep=True, **ALLE)
MON = dict(BASE, xPsOn=True, xPsN=2, xPsD=1, xFcOn=True, xFcT='02:00')
P = [
    ('ob_colour', 'not s.pB or s.cC.get(0) < s.cO.get(0)', 'not s.pB or s.cC.get(0) > s.cO.get(0)', 'ind', BASE),
    ('scan_edge', 'z.top >= lo and z.bot <= hi', 'z.top > lo and z.bot <= hi', 'ind', BASE),
    ('tap_time', '(sg or not iSg1) and not na(tp) and t >= tp', '(sg or not iSg1) and not na(tp) and t > tp', 'ind', BASE),
    ('target_leg', 'int tl = math.min(TGL, lv)', 'int tl = TGL', 'ind', dict(BASE, iTgL='Lower leg')),
    ('spent_close', 'or (close - loSl.get(i)) * d <= 0', 'or (close - loSl.get(i)) * d < 0', 'ind', BASE),
    ('pause_days', 'xPause := xPsD', 'xPause := xPsD - 1', 'ind', MON),
    ('tap_low', '(w.d == -1 ? high >= ne : low <= ne)', '(w.d == -1 ? high >= ne : low < ne)', 'ind', BASE),
    ('mb_fvg', 'if f.kind == 0 and f.d == m.d', 'if (f.kind == 0 or f.kind == 2) and f.d == m.d', 'ind', BASE),
    ('mb_rule', '(z.d == 1 ? z.ext < z.ref : z.ext > z.ref)', '(z.d == 1 ? z.ext > z.ref : z.ext < z.ref)', 'ind', BASE),
    ('size_round', 'float q = math.floor(xRisk / rk / qs) * qs', 'float q = math.round(xRisk / rk / qs) * qs', 'ind', BASE),
    ('fc_ge', 'xFc := f0 > (na(xPc) ? time : xPc)', 'xFc := f0 >= (na(xPc) ? time : xPc)', 'ind', MON),
    ('pend_m', 'EN.get(hI).pend or EN.get(mI).pend or', 'EN.get(hI).pend or', 'ind', BASE),
    ('line_pct', 'w.ln := X - (X - S) * iPct / 100', 'w.ln := S + (X - S) * iPct / 100', 'ind', dict(BASE, iPct=40)),
    ('dnow', 's.spReset(2)\n                s.dNow := true', 's.spReset(2)', 'ind', BASE),
    ('rev', 'keepD := -pd', 'keepD := pd', 'ind', dict(BASE, iSep=False, xRev=True)),
    ('run_zero', 'else if pr > 0', 'else if pr >= 0', 'ind', MON),
    ('na_edge', 'w.nA.set(al, na(cur) ? ne : w.d == -1 ? math.min(cur, ne) : math.max(cur, ne))', 'w.nA.set(al, na(cur) ? ne : w.d == -1 ? math.max(cur, ne) : math.min(cur, ne))', 'ind', BASE),
    ('lp_tie', '(p > w.lpK or (p == w.lpK and z.t0 > w.lpT0))', '(p < w.lpK or (p == w.lpK and z.t0 > w.lpT0))', 'ind', BASE),
    ('ob_ext', 'if z.kind == 1\n            z.ext', 'if z.kind == 9\n            z.ext', 'ind', BASE),
    ('fvg_t0', 's.z.push(Zn.new(l, h0, 1, 0, k, t, na, na))', 's.z.push(Zn.new(l, h0, 1, 0, k, t - 1, na, na))', 'ind', BASE),
    ('arm_rule', 'bool arm = w.lv < 2 and al >= kS and al < w.k', 'bool arm = w.lv < 2 and al >= kS and al <= w.k', 'ind', BASE),
    ('resolve_late', 'f_resolve(e, u.lC)', 'f_resolve(e, u.c)', 'swp', {}),
    ('pkey', 'e.pKey := key', 'e.pKey := key + 1', 'swp', {}),
    ('probe_both', '    else if not na(f) and e.n > f.born and e.c < f.price', '    if not na(f) and e.n > f.born and e.c < f.price', 'swp', {}),
]
def one(p):
    nm, a, b, kind, ov = p
    try:
        if kind == 'ind':
            r = CI.compare(60, '2024-01-02', 100000, dict(ov), maxrep=1, stop_at=3, extra=((a, b),))
            bad = r['bad'] + (0 if r['trades_same'] else 1)
        else:
            ov = dict(ov); ov['iHtf'] = '1M'; ov['iMtf'] = '1W'
            r = CW.compare(60, '2024-01-02', 100000, ov, maxrep=1, wconv='next', extra=((a, b),))
            bad = sum(v.get('bad', 0) + v.get('cbad', 0) for v in r['res'].values())
        out = dict(name=nm, caught=bad > 0, bad=bad)
    except Exception as e:
        out = dict(name=nm, caught=True, error=repr(e)[:300])
    print(json.dumps(out), flush=True)
    return out
if __name__ == '__main__':
    with Pool(int(os.environ.get('NP', '3'))) as pool:
        res = pool.map(one, P, chunksize=1)
    json.dump(res, open('planted.json', 'w'))
    print('CAUGHT %d of %d' % (sum(r['caught'] for r in res), len(res)))
