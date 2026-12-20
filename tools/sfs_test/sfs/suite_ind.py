# independent rules suite: strategy vs indep.py on many settings / charts
import sys, json, os
from multiprocessing import Pool
import cmp_ind as C
ALLE = dict(iEA=True, iEB=True, iEC=True, iED=True, iEE=True, iEF=True, iEG0=True, iEG1=True, iEG2=True)
NOSG = dict(iSgM=False, iSg1=False, iSg2=False)
RUNS = [
    ('d15', 900, '2021-01-04', 135890, {}),
    ('d1h', 3600, '2021-01-04', 33995, {}),
    ('d5', 300, '2021-01-04', 200000, {}),
    ('allE_sep_1m', 60, '2024-01-02', 150000, dict(iHtf='1h', iMtf='15m', iSep=True, **ALLE, **NOSG)),
    ('allE_1m', 60, '2025-01-02', 150000, dict(iHtf='1h', iMtf='15m', **ALLE, **NOSG)),
    ('rmult_5m', 300, '2022-01-03', 150000, dict(iHtf='4h', iMtf='1h', iTgM='R multiple', iMinR=1.5, iEA=True, iEG0=True, iEG1=True, **NOSG)),
    ('money_15m', 900, '2021-01-04', 135890, dict(iHtf='4h', iMtf='1h', iTgM='Whichever comes first', iTgL='Lower leg', xRev=True, xPsOn=True,
        xPsN=2, xPsD=1, xDlOn=True, xDlA=100, xFlOn=True, xFlMost=800, xFlPct=20, xFcOn=True, xFriOn=True, iEC=True, iEE=True, **NOSG)),
    ('alt_1m', 60, '2023-01-02', 150000, dict(iHtf='1h', iMtf='15m', iChkC=False, iChkB=False, altMode=True, pbR3=False, iOb=False, iMb=False, iZCap=3, **NOSG)),
    ('h4', 14400, '2021-01-04', 100000, dict(iHtf='1W', iMtf='1D', **NOSG)),
    ('d1', 86400, '2021-01-04', 100000, dict(iHtf='1M', iMtf='1W', **NOSG)),
    ('pct_1m', 60, '2024-06-03', 150000, dict(iHtf='4h', iMtf='15m', xRkM='% of equity', xRkP=1.0, xStep=0.1, xLev=10, iBfU='Pips', iBfV=5, iEG2=True, iEF=True, **NOSG)),
    ('wonly_5m', 300, '2023-01-02', 150000, dict(iHtf='1h', iMtf='15m', iRet=False, iWNeed=False, iBfU='% of price', iBfV=0.05, iEA=True, **NOSG)),
    ('ronly_1m_rev', 60, '2022-06-01', 150000, dict(iHtf='1h', iMtf='5m', iWit=False, xRev=True, iTgL='Middle leg', iTgM='Whichever comes first', iRR=2.0, **NOSG)),
    ('d1m_long', 60, '2023-01-02', 500000, {}),
    ('strong_1m', 60, '2024-01-02', 300000, dict(iHtf='4h', iMtf='15m')),
    # force close at a minute with no candle (03:00 IST = 21:30 UTC = inside the summer daily break) + Friday close
    ('fc_gap_1m', 60, '2024-04-01', 150000, dict(iHtf='1h', iMtf='5m', xFcOn=True, xFcT='03:00', xFriOn=True, **NOSG)),
    # force close between two 15m closes (02:10) + Friday close at 15:50
    ('fc_odd_15m', 900, '2021-01-04', 135890, dict(iHtf='4h', iMtf='1h', xFcOn=True, xFcT='02:10', xFriOn=True, xFriT='15:50', **NOSG)),
    # 5m force close at 03:15 IST with close and reverse + separate trades
    ('fc_5m_rev', 300, '2024-01-02', 150000, dict(iHtf='1h', iMtf='15m', xFcOn=True, xFcT='03:15', xRev=True, iSep=True, iEB=True,
        iED=True, iEE=True, **NOSG)),
]
def one(r):
    nm, cs, date, n, ov = r
    try:
        res = C.compare(cs, date, n, ov, maxrep=3)
        res['name'] = nm
    except Exception as e:
        import traceback
        res = dict(name=nm, cs=cs, error=repr(e), tb=traceback.format_exc()[-2500:])
    print(json.dumps(res), flush=True)
    return res
if __name__ == '__main__':
    sel = os.environ.get('SEL')
    runs = [r for r in RUNS if not sel or r[0] in sel.split(',')]
    with Pool(int(os.environ.get('NP', '3'))) as p:
        out = p.map(one, runs, chunksize=1)
    json.dump(out, open(os.environ.get('OUT', 'suite_ind.json'), 'w'))
