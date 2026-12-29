"""
Look-ahead test: cut the RAW ROWS right after the last row of a candle, run program A again on the cut rows only and compare the
values at that candle (score, calm value, stop, signal yes / no) with the full run. Also compares every earlier candle and signal.
150 random signals and 150 random non-signal candles per file AND level.
"""
import json, pickle, sys, time
import numpy as np
from multiprocessing import Pool
import rule_a as A

LV = A.LEVELS
full, raw = {}, {}

def init():
    for name in A.FILES:
        full[name] = pickle.load(open(A.FOLDER + 'work/a_%s.pkl' % name, 'rb'))
        raw[name] = A.load(name)

def one(job):
    name, T, kind, i = job
    F = full[name]
    n_rows = int(F['C']['last_row'][i]) + 1
    cut = {k: v[:n_rows].copy() for k, v in raw[name].items()}
    R = A.calculate(cut)
    j = len(R['C']['t']) - 1                                    # the last candle of the cut data must be candle i
    out = {'job': [name, T, kind, int(i)], 'same_candle': bool(j == i and R['C']['t'][j] == F['C']['t'][i])}
    out['score'] = bool(R['score'][j] == F['score'][i])
    out['calm'] = bool(R['calm_value'][j] == F['calm_value'][i])
    out['stop'] = all(A.stop_at(R['C'], j, s) == A.stop_at(F['C'], i, s) for s in (1, -1))
    sig_at = lambda X, t, c: sorted(int(s) for q, s in X['signals'][t] if q == c)
    out['signal'] = all(sig_at(R, t, j) == sig_at(F, t, i) for t in LV)
    out['is_signal'] = sig_at(R, T, j)
    out['expected'] = (kind == 'signal') == (len(sig_at(R, T, j)) > 0)
    # stronger: everything before is unchanged too
    out['all_scores'] = bool(np.array_equal(R['score'], F['score'][:i + 1], equal_nan=True) and np.array_equal(R['calm_value'], F['calm_value'][:i + 1], equal_nan=True))
    out['all_signals'] = all([(int(q), int(s)) for q, s in R['signals'][t]] == [(int(q), int(s)) for q, s in F['signals'][t] if q <= i] for t in LV)
    return out

if __name__ == '__main__':
    init()
    rng = np.random.default_rng(20261229)
    jobs = []
    for name in A.FILES:
        F = full[name]
        ready = np.nonzero(~np.isnan(F['score']))[0]            # candles after the first 250 days
        for T in LV:
            s = np.array(sorted(set(int(i) for i, _ in F['signals'][T])))
            non = np.setdiff1d(ready, s)
            jobs += [(name, T, 'signal', int(i)) for i in rng.choice(s, 150, replace=False)]
            jobs += [(name, T, 'none', int(i)) for i in rng.choice(non, 150, replace=False)]
    t0 = time.time()
    keys = ('same_candle', 'score', 'calm', 'stop', 'signal', 'expected', 'all_scores', 'all_signals')
    done = []
    with Pool(4, initializer=init) as p:
        for k, r in enumerate(p.imap_unordered(one, jobs)):
            done.append(r)
            if k % 100 == 99: print(k + 1, 'of', len(jobs), '%.0f s' % (time.time() - t0), 'bad so far', sum(not all(x[q] for q in keys) for x in done), flush=True)
    json.dump(done, open('lookahead.json', 'w'))
    for name in A.FILES:
        for T in LV:
            for kind in ('signal', 'none'):
                v = [r for r in done if r['job'][:3] == [name, T, kind]]
                print(name, T, kind, 'candles', len(v), 'different:', {q: sum(not r[q] for r in v) for q in keys})
    print('finished', '%.0f s' % (time.time() - t0))
