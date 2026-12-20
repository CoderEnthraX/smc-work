# sweep-check suite: the strategy's engines WITH the next-timeframe check vs ref.py (SMC file + oracle + timing model),
# plus the engine check (sweep OFF) on the session-aligned 4h / 1D charts
import sys, json, os
from multiprocessing import Pool
import cmp_swp as C
import cmp_eng as E
RUNS_ALL = [
    ('swp', 60, '2023-01-02', 360000, {}, 'fri'),
    ('swp', 60, '2022-01-03', 200000, {'altMode': True, 'pbR3': False, 'iChkB': False}, 'fri'),
    ('swp', 60, '2025-01-02', 200000, {'iChkC': False, 'pbR1': True}, 'fri'),
    ('swp', 300, '2021-01-04', 150000, {}, 'fri'),
    ('swp', 900, '2021-01-04', 135890, {'pbR1': True, 'pbR2': True}, 'fri'),
    ('swp', 3600, '2021-01-04', 33995, {'altMode': True}, 'fri'),
    ('swp', 14400, '2021-01-04', 100000, {}, 'fri'),
    ('swp', 86400, '2021-01-04', 100000, {}, 'fri'),
    ('swp', 60, '2024-01-02', 200000, {}, 'next'),
    ('swp', 14400, '2021-01-04', 100000, {'altMode': True, 'pbR3': False}, 'next'),
    ('eng', 14400, '2021-01-04', 100000, {}, 'fri'),
    ('eng', 86400, '2021-01-04', 100000, {'altMode': True}, 'fri'),
]
RUNS = [r for r in RUNS_ALL if r[1] >= 14400] if os.environ.get('ONLY_4H') else RUNS_ALL
def one(r):
    kind, cs, date, n, ov, wc = r
    ov = dict(ov); ov['iHtf'] = '1M'; ov['iMtf'] = '1W'
    try:
        if kind == 'swp':
            res = C.compare(cs, date, n, ov, maxrep=2, wconv=wc)
        else:
            ov.setdefault('iChkC', False); ov.setdefault('iChkB', False)
            res = E.compare(cs, date, n, ov, maxrep=2)
        res['kind'] = kind
    except Exception as e:
        import traceback
        res = dict(kind=kind, cs=cs, date=date, error=repr(e), tb=traceback.format_exc()[-2500:])
    print(json.dumps(res), flush=True)
    return res
if __name__ == '__main__':
    with Pool(int(os.environ.get('NP', '3'))) as p:
        out = p.map(one, RUNS, chunksize=1)
    json.dump(out, open(os.environ.get('OUT', 'suite_swp.json'), 'w'))
