# cmp_eng2.py - every engine of the strategy (its own Pine, fed by the chart candles + intrabar data) vs ref2.py (the SMC
# indicator file on separately built candles + the timing model): after every chart bar each timeframe's trend, ceiling,
# floor, leg high / low, waiting flag; every event (timeframe, direction, kind, strong, candle time, swing price + time).
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfs2run as RUN
import ref2 as R2
import bench as B

SMO_BASE = dict(histBars=10 ** 9, i_m_fvg=False, i_m_vob=False, i_m_htf=False,
                **{'i_tf_' + x: False for x in ('1m', '2m', '3m', '5m', '10m', '15m', '30m', '1h', '2h', '3h', '4h', '6h', '8h', '12h', '1d', '1w', '1M')})


def nn(v):
    return None if B.isna(v) else B.norm(v)


def pine_view(e):
    c = None if B.isna(e.cl) else (nn(e.cl.price), int(e.cl.x1))
    f = None if B.isna(e.fl) else (nn(e.fl.price), int(e.fl.x1))
    return (int(e.tr), c, f, nn(e.hi), nn(e.lo))


def compare(cs, date, n, ovr, maxrep=4, ib_last=None):
    t0 = time.time()
    RUN.LIMIT['n'] = ib_last
    env, d, br = RUN.make(cs, date, n, ovr)
    n = getattr(d, "n", n)
    g = env.g
    evp = []

    def wrap(env_=None):
        o_ev = g['f_evLog']

        def f_evLog(e, dd, kind, sg, sw):
            r = o_ev(e, dd, kind, sg, sw)
            evp.append((g['bar_index'], int(e.k), int(dd), int(kind), bool(sg), int(e.t) // 1000, nn(g['evP'][-1]), None if B.isna(g['evW'][-1]) else int(g['evW'][-1]) // 1000))
            return r
        g['f_evLog'] = f_evLog
    env.hook = wrap; env.hook_names = ('f_evLog',)
    views = []

    def hook(env_, i, fills):
        views.append([(pine_view(g['EN'][k]), bool(g['EN'][k].pend), int(g['EN'][k].n)) for k in range(8)])
    RUN.run(env, d, br, n, hook)
    kC, kG, kB, nL = g['kC'], g['kG'], g['kB'], g['nL']
    ib = [j for j in range(n) if ib_last is None or j >= n - ib_last] if nL > 0 else []
    cl = R2.all_candles(d, kC, kB, ib)
    smo = dict(SMO_BASE, pbSwp2=g['pbR3'], pbBodyOn=g['pbR1'], pbBodyRef=g['pbR2'], altMode=g['altMode'])
    RE = {}
    for k in range(kB, 8):
        st = R2.structure(d, cl[k], k, (g['iChkC'], g['iChkB']), smo)
        RE[k] = R2.REng(k, cl[k], st)
    # actions per chart bar: (te, k) order; candle k: resolve k-1, then the candle itself
    acts = {}
    for k in range(kB, 8):
        for i, c in enumerate(cl[k]):
            acts.setdefault(c['bar'], []).append((c['te'], k, i))
    bad = 0; rep = 0; evr = []
    for j in range(n):
        out = []
        for te, k, i in sorted(acts.get(j, [])):
            c = cl[k][i]
            if k - 1 >= kB:
                RE[k - 1].resolve(c, out)
            RE[k].cand(i, out)
        for e in out:
            k, dd, kind, sg, rp, rb, te = e
            sw_t = None if rb is None else RE[k].cl[rb]['te']
            evr.append((j, k, dd, kind, sg, te, rp, sw_t))
        pv = views[j]
        rv = [(RE[k].view, RE[k].pend, (RE[k].pre_n if RE[k].held is None else RE[k].held)) if k >= kB else None for k in range(8)]
        for k in range(kB, 8):
            a = pv[k]; b = rv[k]
            v = b[0]
            bview = (v[0], v[1], v[2], v[3], v[4])
            if a[0] != bview or a[1] != b[1] or a[2] != b[2]:
                bad += 1
                if rep < maxrep:
                    rep += 1
                    print('DIFF bar %d tf %d\n   PINE %s\n   REF  %s' % (j, k, a, (bview, b[1], b[2])))
    pe = sorted(evp); re_ = sorted(evr)
    if pe != re_:
        bad += 1
        sp = set(pe); sr = set(re_)
        print('EVENTS differ: pine-only %d ref-only %d' % (len(sp - sr), len(sr - sp)))
        for x in sorted(sp - sr)[:4]: print('   PINE', x)
        for x in sorted(sr - sp)[:4]: print('   REF ', x)
    orph = sum(RE[k].orphan for k in RE)
    return dict(cs=cs, date=date, n=n, ovr=ovr, kC=kC, kG=kG, kB=kB, bad=bad, events=len(evp), orphans=orph,
                ev_tf=[sum(1 for e in evp if e[1] == k) for k in range(8)], secs=round(time.time() - t0, 1))


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    ib = int(sys.argv[5]) if len(sys.argv) > 5 else None
    print(json.dumps(compare(cs, date, n, ovr, ib_last=ib)))
