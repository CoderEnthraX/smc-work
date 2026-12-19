import sys, os, pickle, numpy as np, datetime
sys.path.insert(0, '/tmp/claude-0/s/626716654269/scratchpad/opt')
from multiprocessing import Pool
OUT = '/tmp/claude-0/s/626716654269/scratchpad/opt/rec'
CFG = {'base': {}, 'alt': {'altMode': True}, 'lv38': {'lvPct': 38}, 'lv62': {'lvPct': 62}, 'pw5': {'poiWin': 5}, 'pw20': {'poiWin': 20}}


def job(a):
    cs, name = a
    fn = '%s/%d_%s_2021.pkl' % (OUT, cs, name)
    if os.path.exists(fn): return fn
    import recordx as X
    T = X.chart_times(cs)
    n = len(T)
    r = X.R.record(cs, 0, n, ovr=CFG[name])
    r.pop('sig', None)
    pickle.dump(r, open(fn, 'wb'))
    return fn + ' bars %d' % n


if __name__ == '__main__':
    cs_list = [int(x) for x in sys.argv[1].split(',')]
    names = sys.argv[2].split(',')
    jobs = [(cs, nm) for cs in cs_list for nm in names]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 1) as p:
        for fn in p.imap_unordered(job, jobs): print(fn, flush=True)
