# cmp_ind.py - the strategy (its own Pine) vs indep.py (the rules written again) on the same gold candles: after every chart
# bar the two setups (state, the three watched legs: start / extreme / line / target, taps, armed POI edges, last POI), the
# setup labels, every strategy.* call (entries with size + limit + TheConnector message, exits, closes, cancels) and at the
# end every trade. Each side has its own broker emulator.
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfsrun as S
import ofrun as O
import bench as B
import ref as R
import indep as I

INPUTS = ('iHtf', 'iMtf', 'iChkC', 'iChkB', 'iPct', 'altMode', 'pbR1', 'pbR2', 'pbR3', 'iRet', 'iWit', 'iWNeed', 'iSgM', 'iSg1',
          'iSg2', 'iOb', 'iFvg', 'iIfvg', 'iMb', 'iZCap', 'iEA', 'iEB', 'iEC', 'iED', 'iEE', 'iEF', 'iEG0', 'iEG1', 'iEG2', 'iSep',
          'iBfU', 'iBfV', 'iPip', 'iTgL', 'iTgM', 'iRR', 'iMinR', 'xRev', 'xFcOn', 'xFcT', 'xFriOn', 'xFriT', 'xRkM', 'xRkA',
          'xRkP', 'xCs', 'xStep', 'xLev', 'xFlOn', 'xFlMost', 'xFlLock', 'xFlPct', 'xPsOn', 'xPsN', 'xPsD', 'xDlOn', 'xDlA',
          'xWhOn', 'xWhSym', 'xWhTag')


def nv(x):
    return None if B.isna(x) else B.norm(x)


def w_pine(w):
    on = bool(w.on)
    base = (on, w.k if on else None, w.d if on else None, w.t0 if on else None)
    leg = (nv(w.S), nv(w.X), nv(w.ln), nv(w.T), bool(w.Tf), tuple(nv(x) for x in w.tap)) if on else None
    na = tuple(nv(x) for x in w.nA)
    lp = None if (B.isna(w.lpN) or w.lpK < 0) else (nv(w.lpN), nv(w.lpTop), nv(w.lpBot), w.lpK, w.lpT0, w.lpKind)
    return base + (leg, na, lp)


def w_ind(w):
    on = w.on
    base = (on, w.k if on else None, w.d if on else None, w.t0 if on else None)
    leg = (nv(w.S), nv(w.X), nv(w.ln), nv(w.T), bool(w.Tf), tuple(nv(x) for x in w.tap)) if on else None
    na = tuple(nv(x) for x in w.nA)
    lp = None if w.lp is None else (nv(w.lp[0]), nv(w.lp[1]), nv(w.lp[2]), w.lp[3], w.lp[4], w.lp[5])
    return base + (leg, na, lp)


def su_pine(s):
    on = bool(s.on)
    return (on, s.d if on else None, s.uid, bool(s.armed) if on else None, s.trades, tuple(bool(x) for x in s.done), tuple(bool(x) for x in s.spent),
            w_pine(s.w0), w_pine(s.w1), w_pine(s.w2))


def su_ind(s):
    on = s.on
    return (on, s.d if on else None, s.uid, s.armed if on else None, s.trades, tuple(s.done), tuple(s.spent),
            w_ind(s.w[0]), w_ind(s.w[1]), w_ind(s.w[2]))


def compare(cs, date, n, ovr, maxrep=4, wconv='fri', stop_at=None, extra=()):
    t0 = time.time()
    if cs >= 14400:
        import sdata as SD
        env, d, br = SD.make(cs, date, n, ovr, wconv=wconv, extra=extra); n = d.n
    else:
        n0 = O.find_index(cs, date)
        env, d, br = S.make(cs, n0, n, ovr, wconv=wconv, extra=extra)
    g = env.g
    lbl = []

    def wrap(env_=None):
        o_lbl = g['f_lbl']

        def f_lbl(tx, dd, col):
            lbl.append((g['bar_index'], tx))
            return o_lbl(tx, dd, col)
        g['f_lbl'] = f_lbl
    env.hook = wrap; env.hook_names = ('f_lbl',)
    st_pine = []
    calls_pine = []

    def hook(env_, i, fills):
        st_pine.append((su_pine(g['R']), su_pine(g['W'])))
        calls_pine.append(list(br.calls))
    S.run(env, d, br, n, hook)
    P = {k: g[k] for k in INPUTS}
    kS = g['kS']; hI = max(g['hI'], kS)
    # the structure input: the SMC file + oracle + timing model per engine
    cl = R.candles(d, kS, wconv)
    smo = dict(pbSwp2=P['pbR3'], pbBodyOn=P['pbR1'], pbBodyRef=P['pbR2'], altMode=P['altMode'], histBars=10 ** 9, i_m_fvg=False,
               i_m_vob=False, i_m_htf=False, **{'i_tf_' + x: False for x in ('1m', '2m', '3m', '5m', '10m', '15m', '30m', '1h', '2h', '3h', '4h', '6h', '8h', '12h', '1d', '1w', '1M')})
    views = {}; pends = {}; events = [[] for _ in range(n)]
    for k in range(kS, hI + 1):
        cc = [c for c in cl[k] if c['at'] is not None]
        st = R.structure(d, cc, k, (P['iChkC'], P['iChkB']), smo)
        v, p, e = R.timeline(cc, st, n, k)
        views[k] = v; pends[k] = p
        for j in range(n):
            for x in e[j]: events[j].append((k,) + x)
    t1 = time.time()
    M = I.Model(P, d, kS, views, pends, events, cl)
    mb = M.br
    bad = 0; rep = 0; ncall = 0; nE = 0; first = None
    for j in range(n):
        if j > 0: mb.bar(j, d.Ol[j], d.Hl[j], d.Ll[j], d.Cl[j])
        mb.calls = []
        calls, MM = M.bar(j)
        for c in calls:
            if c[0] == 'E': mb.entry(c[1], c[2], qty=c[3], limit=float('nan') if c[4] is None else c[4], alert_message=c[5])
            elif c[0] == 'X': mb.exit(c[1], from_entry=c[2], stop=c[3], limit=c[4], alert_message=c[5])
            elif c[0] == 'Q': mb.close(c[1], comment=c[2], alert_message=c[3])
            elif c[0] == 'C': mb.cancel(c[1])
        a = st_pine[j]; b = (su_ind(M.R), su_ind(M.W))
        cp = calls_pine[j]; ci = list(mb.calls)
        lp = [x[1] for x in lbl if x[0] == j]; li = [x[1] for x in M.labels if x[0] == j]
        ncall += len(cp); nE += sum(1 for c in cp if c[0] == 'E')
        if a != b or cp != ci or lp != li:
            bad += 1
            if first is None: first = j
            if rep < maxrep:
                rep += 1
                print('DIFF bar %d (%s)' % (j, d.Tl[j]))
                for nm, x, y in (('R', a[0], b[0]), ('W', a[1], b[1])):
                    if x != y:
                        for f, (u, v) in enumerate(zip(x, y)):
                            if u != v: print('   %s field %d\n     PINE %s\n     IND  %s' % (nm, f, u, v))
                if cp != ci: print('   calls PINE %s\n         IND  %s' % (cp, ci))
                if lp != li: print('   labels PINE %s\n          IND  %s' % (lp, li))
            if stop_at and bad >= stop_at: break
    tp = [(t.eid, t.d, t.q, B.norm(t.px), t.bar, t.xid, B.norm(t.xpx) if t.xpx is not None else None, t.xbar, B.norm(round(t.pnl, 6))) for t in br.closed]
    ti = [(t.eid, t.d, t.q, B.norm(t.px), t.bar, t.xid, B.norm(t.xpx) if t.xpx is not None else None, t.xbar, B.norm(round(t.pnl, 6))) for t in mb.closed]
    res = dict(cs=cs, date=date, n=n, ovr=ovr, bad=bad, first=first, calls=ncall, entries_calls=nE, trades=len(br.closed), trades_ind=len(mb.closed),
               trades_same=tp == ti, open=len(br.open), net=round(sum(t.pnl for t in br.closed), 2), labels=len(lbl), labels_ind=len(M.labels),
               uids=M.uidc, anom=len(br.anom) + len(mb.anom), secs=round(time.time() - t0, 1), secs_struct=round(t1 - t0, 1))
    return res


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    print(json.dumps(compare(cs, date, n, ovr)))
