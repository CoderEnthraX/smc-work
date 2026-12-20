# suite2.py - cmp2 (the strategy's own Pine vs indep2) over many charts, leg timeframes and settings; one JSON line per run.
# python3 suite2.py [name filter | part:i/n] [out.jsonl]   (part:0/4 .. part:3/4 = 4 workers side by side)
import sys, json, time
import cmp2 as C

ALL = dict(iEA=True, iEB=True, iEC=True, iED=True, iEE=True, iEF=True, iEG0=True, iEG1=True, iEG2=True)
MGMT = dict(iBeOn=True, iPcOn=True, iTrOn=True)
RUNS = [
    # charts and leg timeframes, default settings
    ('15m dflt A', 900, '2025-01-06', 6000, {}, None),
    ('15m dflt B', 900, '2023-03-06', 6000, {}, None),
    ('5m dflt', 300, '2025-03-03', 6000, {}, None),
    ('1h dflt', 3600, '2024-01-08', 3000, {}, None),
    ('4h dflt', 14400, '2023-01-09', 1500, {}, None),
    ('1D dflt', 86400, '2022-01-10', 600, {}, None),
    ('1m leg 15m', 60, '2025-06-02', 20000, {'iLegTf': '15m'}, None),
    ('1m leg 5m', 60, '2025-07-07', 10000, {'iLegTf': '5m'}, None),
    ('1m leg 1h', 60, '2025-05-05', 20000, {'iLegTf': '1h'}, None),
    ('15m leg 1h', 900, '2024-05-06', 6000, {'iLegTf': '1h'}, None),
    ('5m leg 15m', 300, '2024-09-02', 6000, {'iLegTf': '15m'}, None),
    ('1m leg 1m', 60, '2025-08-04', 8000, {}, None),
    # entries and rules (15m)
    ('15m all entries', 900, '2024-05-06', 6000, dict(ALL), None),
    ('15m A only', 900, '2024-05-06', 6000, dict(iEA=True, iEB=False, iED=False), None),
    ('15m G only', 900, '2023-03-06', 6000, dict(iEB=False, iED=False, iEG0=True, iEG1=True, iEG2=True), None),
    ('15m C E F', 900, '2025-01-06', 6000, dict(iEB=False, iED=False, iEC=True, iEE=True, iEF=True), None),
    ('15m 2nd CHOCH entries D E F G2', 900, '2024-05-06', 6000, dict(iEB=False, iED=True, iEE=True, iEF=True, iEG2=True, iSg1=False, iSg2=False), None),
    ('5m 2nd CHOCH entries D E F G2', 300, '2025-09-01', 8000, dict(iEB=False, iED=True, iEE=True, iEF=True, iEG2=True, iSg1=False, iSg2=False), None),
    ('15m liq A + swept B', 900, '2024-05-06', 6000, dict(ALL, iLqA=True, iSwB=True), None),
    ('15m no line', 900, '2025-01-06', 6000, dict(ALL, iLine=False), None),
    ('15m no FVG', 900, '2024-05-06', 6000, dict(ALL, iFvg=False), None),
    ('15m no OB', 900, '2024-05-06', 6000, dict(ALL, iOb=False), None),
    ('15m retr needed, not strong', 900, '2023-03-06', 6000, dict(ALL, iRtN=True, iRtS=False), None),
    ('15m reactions not strong', 900, '2025-01-06', 6000, dict(ALL, iSg1=False, iSg2=False), None),
    ('15m multi', 900, '2024-05-06', 6000, dict(ALL, iSg1=False, iSg2=False, iMulti=True), None),
    ('15m reverse', 900, '2023-03-06', 6000, dict(ALL, iSg1=False, xRev=True), None),
    ('15m target structure middle', 900, '2025-01-06', 6000, dict(ALL, iTgM='Structure', iTgL='Middle leg'), None),
    ('15m target R2 minR', 900, '2024-05-06', 6000, dict(ALL, iTgM='R multiple', iRR=2.0, iMinR=1.5), None),
    ('15m target lower', 900, '2023-03-06', 6000, dict(ALL, iSg2=False, iTgL='Lower leg', iTgM='Structure'), None),
    ('15m target structure minR', 900, '2025-01-06', 6000, dict(ALL, iTgM='Structure', iMinR=1.5), None),
    ('15m whichever minR 2', 900, '2024-05-06', 6000, dict(ALL, iSg1=False, iRR=4.0, iMinR=2.0), None),
    ('15m mgmt all', 900, '2024-05-06', 6000, dict(ALL, iSg1=False, **MGMT), None),
    ('15m trailing', 900, '2025-01-06', 6000, dict(ALL, iSg1=False, iTrOn=True), None),
    ('15m partial', 900, '2023-03-06', 6000, dict(ALL, iSg1=False, iPcOn=True, iPcP=30, iPcR=1.5), None),
    ('15m money', 900, '2024-05-06', 6000, dict(ALL, iSg1=False, xRkM='% of equity', xRkP=1.0, xFlOn=True, xFlMost=300.0,
                                                     xPsOn=True, xPsN=2, xPsD=1, xDlOn=True, xDlA=100.0), None),
    ('15m time exits', 900, '2025-01-06', 6000, dict(ALL, iSg1=False, xFcOn=True, xFriOn=True), None),
    ('15m pips buffer', 900, '2024-05-06', 6000, dict(ALL, iBfU='Pips', iBfV=5.0), None),
    ('15m pct buffer', 900, '2023-03-06', 6000, dict(ALL, iBfU='% of price', iBfV=0.05), None),
    ('15m alt + pb1 pb2', 900, '2025-01-06', 6000, dict(ALL, altMode=True, pbR1=True, pbR2=True), None),
    ('15m no sweep check', 900, '2024-05-06', 6000, dict(ALL, iChkC=False, iChkB=False), None),
    ('15m cap pct near', 900, '2023-03-06', 6000, dict(ALL, iZCap=3, iPct=61.8, iNear=25.0, iASw=30.0), None),
    ('15m intrabars last 500', 900, '2025-01-06', 3000, dict(ALL, iSg1=False), 500),
    # other charts with every entry
    ('1m leg 1m all + mgmt', 60, '2025-03-03', 20000, dict(ALL, iSg1=False, **MGMT), None),
    ('1m leg 15m all + mgmt', 60, '2025-03-03', 20000, dict(ALL, iSg1=False, iLegTf='15m', **MGMT), None),
    ('1h leg 4h all', 3600, '2023-06-05', 3000, dict(ALL, iLegTf='4h'), None),
    ('5m all multi', 300, '2025-09-01', 6000, dict(ALL, iSg1=False, iSg2=False, iMulti=True), None),
    ('4h all', 14400, '2021-03-01', 2500, dict(ALL), None),
    ('1D all', 86400, '2021-01-11', 1200, dict(ALL, iSg1=False), None),
]

if __name__ == '__main__':
    pick = sys.argv[1] if len(sys.argv) > 1 else None
    out = sys.argv[2] if len(sys.argv) > 2 else 'suite2.jsonl'
    res = []
    with open(out, 'w') as f:
        for ri, (nm, cs, date, n, ovr, ib) in enumerate(RUNS):
            if pick and pick.startswith('part:'):
                pi, pn = map(int, pick[5:].split('/'))
                if ri % pn != pi: continue
            elif pick and pick not in nm: continue
            try:
                r = C.compare(cs, date, n, ovr, ib_last=ib, maxrep=2)
            except Exception as ex:
                import traceback
                traceback.print_exc()
                r = dict(error=repr(ex)[:300], bad=-1)
            r['name'] = nm
            print(json.dumps(r)); sys.stdout.flush()
            f.write(json.dumps(r) + '\n'); f.flush()
            res.append(r)
    print('TOTAL runs', len(res), 'bad', sum(1 for r in res if r.get('bad') != 0), 'trades', sum(r.get('trades', 0) for r in res),
          'reactions', sum(r.get('reactions', 0) for r in res))
