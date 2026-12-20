# planted2_v2.py - the planted bugs that planted_v2.py did not catch, tried again on other periods / charts / leg timeframes
# python3 planted2_v2.py            (reads planted_v2.json, writes planted2_v2.json)
import sys, json, os
from multiprocessing import Pool
import cmp2 as C
import planted_v2 as PV

ALL = PV.ALL
R2 = {
    'A21':  (900, '2021-03-01', 6000, dict(ALL)),
    'A23':  (900, '2023-09-04', 6000, dict(ALL, iSg1=False, iSg2=False)),
    'B5':   (300, '2025-09-01', 8000, dict(ALL, iSg1=False)),
    'M15':  PV.R['M15'],
    'H1':   (3600, '2022-01-03', 6000, dict(ALL, iSg1=False)),
    'LQ21': (900, '2021-03-01', 6000, dict(ALL, iLqA=True, iSg1=False)),
    'LQ5':  (300, '2025-09-01', 8000, dict(ALL, iLqA=True, iSg1=False)),
    'RT21': (900, '2021-03-01', 6000, dict(ALL, iRtN=True, iRtS=False)),
    'RT5':  (300, '2025-09-01', 8000, dict(ALL, iRtN=True, iRtS=False, iSg1=False)),
    'MR1':  (900, '2025-01-06', 6000, dict(ALL, iTgM='Structure', iMinR=1.5)),
    'MR2':  (900, '2024-05-06', 6000, dict(ALL, iSg1=False, iRR=4.0, iMinR=2.0)),
    'DL1':  (900, '2021-03-01', 6000, dict(ALL, iSg1=False, iSg2=False, iMulti=True, xDlOn=True, xDlA=100.0)),
    'DL5':  (300, '2025-09-01', 8000, dict(ALL, iSg1=False, iSg2=False, iMulti=True, xDlOn=True, xDlA=100.0)),
    'D15':  (900, '2024-05-06', 6000, dict(iEB=False, iED=True, iEE=True, iEF=True, iEG2=True, iSg1=False, iSg2=False)),
    'D5':   (300, '2025-09-01', 8000, dict(iEB=False, iED=True, iEE=True, iEF=True, iEG2=True, iSg1=False, iSg2=False)),
    'DP5':  (300, '2025-09-01', 8000, dict(iEB=False, iED=True, iEE=True, iEF=True, iEG2=True, iSg1=False, iSg2=False, xPsOn=True, xPsN=2, xPsD=1)),
    'DP15': (900, '2024-05-06', 6000, dict(iEB=False, iED=True, iEE=True, iEF=True, iEG2=True, iSg1=False, iSg2=False, xDlOn=True, xDlA=40.0)),
    # A / G0 trades (no CHOCH needed) are often open when a 2nd CHOCH comes -> its D cannot be placed that candle
    'DA5':  (300, '2025-09-01', 8000, dict(iEA=True, iEG0=True, iEB=False, iED=True, iSg1=False, iSg2=False)),
    'DA15': (900, '2021-03-01', 6000, dict(iEA=True, iEG0=True, iEB=False, iED=True, iSg1=False, iSg2=False)),
}
DEFAULT = ('A21', 'A23', 'B5', 'M15')
# changes that cannot alter anything (shown by reading the code): zx_te (no zone made at this moment exists yet when f_zx runs),
# bos_renew / rcChk_k2 (the 2nd-CHOCH entries' flags are cleared again by the next 2nd CHOCH before they can be used),
# tgt_lower (a 1st-CHOCH-leg entry's 'lower leg' IS its own leg)
SKIP = {'zx_te', 'bos_renew', 'rcChk_k2', 'tgt_lower'}
PICK = {'entryD': ('D15', 'D5', 'DP5', 'DP15', 'DA5', 'DA15'), 'daily_lim': ('DL1', 'DL5'), 'fin_minR': ('MR1', 'MR2'), 'okA_part': ('LQ21', 'LQ5'), 'okB_ne': ('LQ21', 'LQ5'), 'retr_needed': ('RT21', 'RT5')}


def one(job):
    nm, a, b, rk = job
    cs, date, n, ov = R2[rk]
    try:
        r = C.compare(cs, date, n, dict(ov), maxrep=1, stop_at=1, extra=((a, b),), quiet=True)
        bad = r['bad'] + (0 if r['trades_same'] else 1)
        out = dict(name=nm, run=rk, caught=bad > 0, bad=r['bad'], first=r['first'])
    except Exception as e:
        out = dict(name=nm, run=rk, caught=True, error=repr(e)[:300])
    print(json.dumps(out), flush=True)
    return out


if __name__ == '__main__':
    miss = {r['name'] for r in json.load(open('planted_v2.json')) if not r['caught']}
    only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None      # e.g. python3 planted2_v2.py entryD (merges into the json)
    jobs = [(nm, a, b, r2) for nm, a, b, rk in PV.P if nm in miss and nm not in SKIP and (only is None or nm in only)
            for r2 in PICK.get(nm, DEFAULT)]
    with Pool(int(os.environ.get('NP', '4'))) as pool:
        res = pool.map(one, jobs, chunksize=1)
    if only is not None and os.path.exists('planted2_v2.json'):
        res = [r for r in json.load(open('planted2_v2.json')) if r['name'] not in only] + res
    json.dump(res, open('planted2_v2.json', 'w'), indent=0)
    by = {}
    for r in res: by.setdefault(r['name'], []).append(r['caught'])
    for nm, v in by.items(): print('%-16s caught on %d of %d runs' % (nm, sum(v), len(v)))
    print('NOW CAUGHT %d of %d' % (sum(1 for v in by.values() if any(v)), len(by)))
