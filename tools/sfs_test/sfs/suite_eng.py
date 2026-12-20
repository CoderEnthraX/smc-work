# engine suite (sweep check OFF): every engine vs the SMC file on the same candles, several charts / periods / rule settings
import sys, json, os
from multiprocessing import Pool
import cmp_eng as C
RUNS_ALL = [
    (60, '2023-01-02', 360000, {}),
    (60, '2022-01-03', 200000, {'altMode': True, 'pbR3': False}),
    (900, '2021-01-04', 135890, {'pbR1': True, 'pbR2': True}),
    (3600, '2021-01-04', 33995, {}),
    (300, '2025-01-02', 100000, {'altMode': True}),
    (3600, '2021-01-04', 33995, {'altMode': True, 'pbR3': False, 'pbR1': True}),
]
import os as _os
RUNS = [r for r in RUNS_ALL if r[0] in (900, 3600)] if _os.environ.get('ONLY_HI') else RUNS_ALL
def one(r):
    cs, date, n, ov = r
    ov = dict(ov); ov.setdefault('iChkC', False); ov.setdefault('iChkB', False); ov['iHtf'] = '1M'; ov['iMtf'] = '1W'
    try:
        res = C.compare(cs, date, n, ov, maxrep=2)
    except Exception as e:
        import traceback
        res = dict(cs=cs, date=date, error=repr(e), tb=traceback.format_exc()[-2000:])
    print(json.dumps(res), flush=True)
    return res
if __name__ == '__main__':
    with Pool(int(os.environ.get('NP', '4'))) as p:
        out = p.map(one, RUNS)
    json.dump(out, open(_os.environ.get('OUT', 'suite_eng.json'), 'w'))
