# compare.py - the Pine code (prun) vs the separate rules (indep), every candle
import sys, time, json
import prun, indep

def cmp(name, cs, n0, n, cfg):
    t0 = time.time()
    r = prun.run(cs, n0, n, cfg)
    lg = indep.run(r['T'], r['O'], r['H'], r['L'], r['C'], cs, r['calls'], cfg)
    bad = 0; first = None
    for i, (a, b) in enumerate(zip(r['log'], lg)):
        diffs = []
        if a['obA'] != b['obA']: diffs.append(('obA', a['obA'], b['obA']))
        if a['taR'] != b['taR'] or a['taF'] != b['taF']: diffs.append(('ta', (a['taR'], a['taF']), (b['taR'], b['taF'])))
        pf = sorted([(x[1], x[2]) for x in a['fills'] if x[0] == 'F']); bf = sorted(b['fills'])
        pq = sorted([(x[1], x[3]) for x in a['fills'] if x[0] == 'Q']); bq = sorted(b['closes'])
        if pf != bf: diffs.append(('fills', pf, bf))
        if pq != bq: diffs.append(('closes', pq, bq))
        legs_p = [None if x[0] == 0 else (x[0], x[1], x[2], x[4], x[5], x[6]) for x in a['lg'][:3]]
        if legs_p != b['legs']: diffs.append(('legs', legs_p, b['legs']))
        pend_p = [None if x[0] == 0 else (x[0], x[1], x[2]) for x in a['lg'][3:]]
        if pend_p != b['pend']: diffs.append(('pend', pend_p, b['pend']))
        if a['obG'] != [b['uid'], b['nfill'], b['nsmall']]: diffs.append(('counts', a['obG'], [b['uid'], b['nfill'], b['nsmall']]))
        if diffs:
            bad += 1
            if first is None: first = (i, diffs)
    last = r['log'][-1]
    nT = last['obG'][1]
    print('%-34s %5d bars: breaks %4d, OBs %5d, trades %4d, parts closed %4d | TP reached %s of %s | %s  (%.0fs)' % (
        name, n, len(r['calls']), last['obG'][0], nT, len(r['closed']), last['taR'], [a + b for a, b in zip(last['taR'], last['taF'])],
        'IDENTICAL' if bad == 0 else '%d candles DIFFER' % bad, time.time() - t0), flush=True)
    if first:
        i, diffs = first
        print('   first difference at candle', i)
        for d in diffs[:3]:
            print('    ', d[0]); print('       pine ', str(d[1])[:600]); print('       rules', str(d[2])[:600])
    return bad == 0

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    cmp('5m default', 300, 0, n, {})
