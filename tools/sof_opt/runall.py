import sys, os, pickle, numpy as np, datetime
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/opt')
from multiprocessing import Pool
OUT = '/tmp/claude-0/s/626716654269/scratchpad/opt/rec'
os.makedirs(OUT, exist_ok=True)
CFG = {'base': {}, 'alt': {'altMode': True}, 'lv38': {'lvPct': 38}, 'lv62': {'lvPct': 62}, 'pw5': {'poiWin': 5}, 'pw20': {'poiWin': 20}}
z = np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz'); T = z['t']


def idx_of(cs, ts):
    key = T // cs if cs > 60 else T
    if cs > 60:
        k = np.unique(key); return int(np.searchsorted(k * cs, ts)), len(k)
    return int(np.searchsorted(T, ts)), len(T)


def job(a):
    cs, name, y0, y1 = a
    fn = '%s/%d_%s_%d.pkl' % (OUT, cs, name, y0)
    if os.path.exists(fn): return fn
    import record as R
    ts0 = int(datetime.datetime(y0, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
    ts1 = int(datetime.datetime(y1, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
    i0, N = idx_of(cs, ts0 - 10 * 86400); i1, _ = idx_of(cs, ts1)
    i1 = min(i1, N)
    r = R.record(cs, i0, i1 - i0, ovr=CFG[name])
    r.pop('sig', None)
    keep = r['T'] >= ts0
    for k in ('T', 'O', 'H', 'L', 'C', 'ob', 'os', 'fok', 'qtr', 'atr'):
        r[k] = r[k][keep]
    r['cands'] = [c for c, kk in zip(r['cands'], keep) if kk]
    pickle.dump(r, open(fn, 'wb'))
    return fn


if __name__ == '__main__':
    jobs = []
    for name in CFG:
        jobs.append((900, name, 2021, 2027))
        jobs.append((300, name, 2021, 2027))
    for name in CFG:
        for y in range(2021, 2027):
            jobs.append((60, name, y, y + 1))
    with Pool(3) as p:
        for fn in p.imap_unordered(job, jobs): print(fn, flush=True)
