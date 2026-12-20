# cmp_swp.py - the strategy's structure engines WITH the sweep check vs the separate reference (ref.py):
# per chart bar and engine: trend, both levels (all fields), leg high / low, 'waiting for the next timeframe' (pend), and the
# events emitted at that bar (direction, kind, strong, candle time). Also the candles each engine received.
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfsrun as S
import ofrun as O
import bench as B
import ref as R

INIT = (0, None, None, 'nan', 'nan')


def compare(cs, date, n, ovr, maxrep=3, wconv='fri', ks=None, extra=()):
    t0 = time.time()
    if cs >= 14400:
        import sdata as SD
        env, d, br = SD.make(cs, date, n, ovr, wconv=wconv, extra=extra); n = d.n
    else:
        n0 = O.find_index(cs, date)
        env, d, br = S.make(cs, n0, n, ovr, wconv=wconv, extra=extra)
    g = env.g
    got = {}      # k -> per bar (view, pend, events)
    cand = {k: [] for k in range(8)}

    def wrap(env_=None):
        o_pre = g['f_pre']

        def pre(e, o, h, l, c, t):
            cand[e.k].append((t, o, h, l, c))
            return o_pre(e, o, h, l, c, t)
        g['f_pre'] = pre
    env.hook = wrap; env.hook_names = ('f_pre',)
    kS = None

    def hook(env_, i, fills):
        nonlocal kS
        if kS is None:
            kS = g['kS']; hI = max(g['hI'], kS)
            for k in range(kS, hI + 1): got[k] = []
        evs = {}
        for j in range(len(g['evK'])):
            evs.setdefault(g['evK'][j], []).append((g['evD'][j], g['evE'][j], bool(g['evS'][j]), int(g['evT'][j])))
        for k in got:
            e = g['EN'][k]
            got[k].append(((e.tr, R.slv(e.cl), R.slv(e.fl), R.nn(e.hi), R.nn(e.lo)), bool(e.pend), evs.get(k, [])))
    S.run(env, d, br, n, hook)
    chkC = ovr.get('iChkC', True); chkB = ovr.get('iChkB', True)
    smo = dict(pbSwp2=ovr.get('pbR3', True), pbBodyOn=ovr.get('pbR1', False), pbBodyRef=ovr.get('pbR2', False),
               altMode=ovr.get('altMode', False), histBars=10 ** 9, i_m_fvg=False, i_m_vob=False, i_m_htf=False, **{'i_tf_' + x: False for x in ('1m', '2m', '3m', '5m', '10m', '15m', '30m', '1h', '2h', '3h', '4h', '6h', '8h', '12h', '1d', '1w', '1M')})
    cl = R.candles(d, kS, wconv)
    res = {}
    for k in (ks if ks is not None else sorted(got)):
        mine = got[k]
        # 1. the candles the engine received (order + values) = the separate aggregation (only the completed ones)
        refc = [(c['t'], c['o'], c['h'], c['l'], c['c']) for c in cl[k] if c['at'] is not None]
        cbad = 0
        for a, b in zip(refc, cand[k]):
            if (a[0], B.norm(a[1]), B.norm(a[2]), B.norm(a[3]), B.norm(a[4])) != (b[0], B.norm(b[1]), B.norm(b[2]), B.norm(b[3]), B.norm(b[4])):
                cbad += 1
                if cbad <= 2: print('  tf %d CANDLE DIFF ref %s new %s' % (k, a, b))
        # the strategy may have processed fewer (a held candle + queue at the end): it never processes more
        if len(cand[k]) > len(refc): cbad += 1; print('  tf %d more candles than the reference' % k)
        st = R.structure(d, [c for c in cl[k] if c['at'] is not None], k, (chkC, chkB), smo)
        cc = [c for c in cl[k] if c['at'] is not None]
        view, pend, evs = R.timeline(cc, st, n, k)
        bad = 0; rep = 0; nev = 0; nsg = 0; npend = 0; nneed = sum(1 for x in st if x['need'])
        for j in range(n):
            v = view[j] if view[j] is not None else INIT
            mv, mp, me = mine[j]
            nev += len(me); nsg += sum(1 for x in me if x[2]); npend += mp
            if v != mv or pend[j] != mp or evs[j] != me:
                bad += 1
                if rep < maxrep:
                    rep += 1
                    print('  tf %d DIFF chart bar %d (pend ref %s new %s)' % (k, j, pend[j], mp))
                    if v != mv:
                        for f, (x, y) in enumerate(zip(v, mv)):
                            if x != y: print('     field', f, '\n       REF', x, '\n       NEW', y)
                    if evs[j] != me: print('     events REF', evs[j], '\n            NEW', me)
        res[k] = dict(candles=len(cc), bars=n, bad=bad, cbad=cbad, events=nev, strong=nsg, held=nneed, pend_bars=npend)
    return dict(cs=cs, date=date, n=n, ovr=ovr, wconv=wconv, res=res, secs=round(time.time() - t0, 1))


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    ovr.setdefault('iHtf', '1M'); ovr.setdefault('iMtf', '1W')
    print(json.dumps(compare(cs, date, n, ovr)))
