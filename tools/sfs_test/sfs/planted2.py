# the 5 plants not caught in the first window: try longer / other windows
import json, os
from multiprocessing import Pool
import cmp_ind as CI, cmp_swp as CW, planted as PL
PP = {p[0]: p for p in PL.P}
ALLE = PL.ALLE; NOSG = dict(iSgM=False, iSg1=False, iSg2=False)
J = [
    ('tap_time', 'ind', 60, '2023-01-02', 300000, dict(PL.BASE)),
    ('tap_time', 'ind', 900, '2021-01-04', 135890, dict(iHtf='4h', iMtf='1h', iSep=True, **ALLE, **NOSG)),
    ('spent_close', 'ind', 60, '2023-01-02', 300000, dict(PL.BASE)),
    ('spent_close', 'ind', 300, '2021-01-04', 200000, dict(iHtf='1h', iMtf='15m', iSep=True, **ALLE, **NOSG)),
    ('resolve_late', 'swp', 60, '2021-01-04', 360000, {}),
    ('resolve_late', 'swp', 900, '2021-01-04', 135890, {}),
    ('resolve_late', 'swp', 3600, '2021-01-04', 33995, {}),
    ('resolve_late', 'swp', 14400, '2021-01-04', 100000, {}),
]
def one(j):
    nm, kind, cs, date, n, ov = j
    a, b = PP[nm][1], PP[nm][2]
    try:
        if kind == 'ind':
            r = CI.compare(cs, date, n, ov, maxrep=1, stop_at=3, extra=((a, b),))
            bad = r['bad'] + (0 if r['trades_same'] else 1)
        else:
            ov = dict(ov); ov['iHtf'] = '1M'; ov['iMtf'] = '1W'
            r = CW.compare(cs, date, n, ov, maxrep=1, wconv='fri', extra=((a, b),))
            bad = sum(v.get('bad', 0) + v.get('cbad', 0) for v in r['res'].values())
        out = dict(name=nm, cs=cs, date=date, caught=bad > 0, bad=bad)
    except Exception as e:
        out = dict(name=nm, cs=cs, caught=None, error=repr(e)[:200])
    print(json.dumps(out), flush=True)
    return out
if __name__ == '__main__':
    with Pool(3) as p:
        res = p.map(one, J, chunksize=1)
    json.dump(res, open('planted2.json', 'w'))
