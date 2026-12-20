import json, sys, time
import cmp_eng2 as C
RUNS = [
    (300, '2025-03-03', 3000, {}, None),
    (900, '2024-05-06', 3000, {'altMode': True}, None),
    (900, '2023-02-06', 3000, {'pbR3': False, 'pbR1': True}, None),
    (900, '2025-06-02', 3000, {'iChkC': False, 'iChkB': False}, None),
    (900, '2025-06-02', 3000, {'iLegTf': '1h'}, None),
    (900, '2025-09-01', 2000, {}, 700),
    (3600, '2024-01-08', 1500, {}, None),
    (3600, '2024-06-03', 1500, {'iLegTf': '4h', 'pbR2': True}, None),
    (60, '2025-06-02', 6000, {'iLegTf': '15m'}, None),
    (60, '2025-07-07', 6000, {'iLegTf': '1h', 'altMode': True}, None),
    (60, '2025-08-04', 4000, {}, None),
    (14400, '2023-01-09', 800, {}, None),
    (86400, '2022-01-10', 400, {}, None),
]
res = []
for cs, date, n, ovr, ib in RUNS:
    r = C.compare(cs, date, n, ovr, ib_last=ib)
    print(json.dumps(r)); sys.stdout.flush()
    res.append(r)
print('TOTAL bad', sum(r['bad'] for r in res), 'runs', len(res), 'events', sum(r['events'] for r in res), 'orphans', sum(r['orphans'] for r in res))
json.dump(res, open('suite_eng2.json', 'w'))
