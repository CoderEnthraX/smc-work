# cmp2.py - the v2 strategy (its own Pine on the bench) vs indep2.py (the rules written again) on the same gold candles. After
# every chart bar: the G leg (start, extreme, line, target, candles, liquidity, path extreme, retracement, used flags), every
# reaction, every waiting order, every open trade (stop moves), every zone of every timeframe, the labels and every strategy.*
# call (entries with size, limit, TheConnector message; exits; closes; cancels); at the end every trade. Each side has its own
# broker emulator.
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfs2run as RUN
import ref2 as R2
import bench as B
import indep2 as I

INPUTS = ('iLegTf', 'iChkC', 'iChkB', 'iPct', 'altMode', 'pbR1', 'pbR2', 'pbR3', 'iRtS', 'iRtN', 'iFvg', 'iOb', 'iZCap', 'iLine',
          'iNear', 'iLqA', 'iSwB', 'iSg1', 'iSg2', 'iMulti', 'iEA', 'iEB', 'iEC', 'iED', 'iEE', 'iEF', 'iEG0', 'iEG1', 'iEG2', 'iASw',
          'iBfU', 'iBfV', 'iPip', 'iTgL', 'iTgM', 'iRR', 'iMinR', 'iBeOn', 'iBeR', 'iPcOn', 'iPcP', 'iPcR', 'iTrOn', 'xRev', 'xFcOn',
          'xFcT', 'xFriOn', 'xFriT', 'xRkM', 'xRkA', 'xRkP', 'xCs', 'xStep', 'xLev', 'xFlOn', 'xFlMost', 'xFlLock', 'xFlPct',
          'xPsOn', 'xPsN', 'xPsD', 'xDlOn', 'xDlA', 'xWhOn', 'xWhSym', 'xWhTag')
SMO_BASE = dict(histBars=10 ** 9, i_m_fvg=False, i_m_vob=False, i_m_htf=False,
                **{'i_tf_' + x: False for x in ('1m', '2m', '3m', '5m', '10m', '15m', '30m', '1h', '2h', '3h', '4h', '6h', '8h', '12h', '1d', '1w', '1M')})


def nv(x):
    if x is None or B.isna(x): return None
    return B.norm(x)


def ms(x):
    """a Pine time (ms) -> seconds"""
    if x is None or B.isna(x): return None
    return int(x) // 1000


# ------------------------------------------------------------------------------------------------ state snapshots
def lg_pine(L):
    return (int(L.d), int(L.uid), nv(L.S), nv(L.X), nv(L.ln), nv(L.T), bool(L.Tf), nv(L.SB), nv(L.XB), nv(L.lq), nv(L.rx),
            nv(L.runX), ms(L.tX), ms(L.rSt), L.rTx, bool(L.lnU), bool(L.lnA), bool(L.g0U), bool(L.g0S))


def lg_ind(L):
    g = lambda k: nv(L[k])
    return (int(L['d']), int(L['uid']), g('S'), g('X'), g('ln'), g('T'), bool(L['Tf']), g('SB'), g('XB'), g('lq'), g('rx'),
            g('runX'), L['tX'], L['rSt'], L['rTx'], L['lnU'], L['lnA'], L['g0U'], L['g0S'])


def rc_pine(r):
    zu = None if B.isna(r.zn) or r.zn is None else int(r.zn.uid)
    return (bool(r.on), int(r.src), zu, int(r.zk), int(r.d), int(r.k1), int(r.k2), int(r.uid), ms(r.t), nv(r.sp), int(r.leg),
            bool(r.dNow), tuple(bool(x) for x in r.spt))


def rc_ind(r):
    zu = None if r['zn'] is None else r['zn'].uid
    return (r['on'], r['src'], zu, r['zk'], r['d'], r['k1'], r['k2'], r['uid'], r['t'], nv(r['sp']), r['leg'], r['dNow'], tuple(r['spt']))


def wo_pine(o):
    ru = None if B.isna(o.rc) or o.rc is None else int(o.rc.uid)
    zu = None if B.isna(o.zn) or o.zn is None else int(o.zn.uid)
    return (o.id, int(o.kind), ru, zu, int(o.part), int(o.leg), int(o.ty), int(o.d), nv(o.en), nv(o.sl), nv(o.tp), bool(o.fx), int(o.cls),
            int(o.tk), o.txt, bool(o.hasP), nv(o.tpP))


def wo_ind(o):
    ru = None if o['rc'] is None else o['rc']['uid']
    zu = None if o['zn'] is None else o['zn'].uid
    return (o['id'], o['kind'], ru, zu, o['part'], o['leg'], o['ty'], o['d'], nv(o['en']), nv(o['sl']), nv(o['tp']), bool(o['fx']), o['cls'],
            o['tk'], o['txt'], bool(o['hasP']), nv(o['tpP']))


def tr_pine(t):
    return (t.id, int(t.d), nv(t.en), nv(t.sl), nv(t.tp), nv(t.tpP), nv(t.rk), int(t.tk), int(t.cls), int(t.bar), ms(t.t0), bool(t.m),
            bool(t.p), bool(t.be), nv(t.mfe))


def tr_ind(t):
    return (t['id'], t['d'], nv(t['en']), nv(t['sl']), nv(t['tp']), nv(t['tpP']), nv(t['rk']), t['tk'], t['cls'], t['bar'], t['t0'], t['m'],
            t['p'], t['be'], nv(t['mfe']))


def zn_pine(z):
    return (int(z.uid), nv(z.top), nv(z.bot), nv(z.mid), int(z.d), int(z.k), ms(z.t0), ms(z.te), bool(z.ob), nv(z.zx), bool(z.fU),
            bool(z.oU), bool(z.fA), bool(z.oA), bool(z.aS), bool(z.aO), bool(z.dead))


def zn_ind(z):
    return (z.uid, nv(z.top), nv(z.bot), nv(z.mid), z.d, z.k, z.t0, z.te, bool(z.ob), nv(z.zx), z.fU, z.oU, z.fA, z.oA, z.aS, z.aO, z.dead)


def trade_rows(br):
    return [(t.eid, t.d, t.q, B.norm(t.px), t.bar, t.xid, B.norm(t.xpx) if t.xpx is not None else None, t.xbar, B.norm(round(t.pnl, 6)))
            for t in br.closed]


# ------------------------------------------------------------------------------------------------ compare
def compare(cs, date, n, ovr, maxrep=4, ib_last=None, stop_at=None, extra=(), src=None, quiet=False):
    t0 = time.time()
    RUN.LIMIT['n'] = ib_last
    kw = {} if src is None else dict(src=src)
    env, d, br = RUN.make(cs, date, n, ovr, extra=extra, **kw)
    n = getattr(d, 'n', len(d.Tl))
    g = env.g
    lbl = []

    def wrap(env_=None):
        o_lbl = g['f_lbl']

        def f_lbl(tx, dd, col):
            lbl.append((g['bar_index'], tx))
            return o_lbl(tx, dd, col)
        g['f_lbl'] = f_lbl
    env.hook = wrap; env.hook_names = ('f_lbl',)
    snaps = []

    def hook(env_, i, fills):
        kB = g['kB']
        zs = tuple(tuple(zn_pine(z) for z in g['ZT'][k].z) for k in range(kB, 8))
        snaps.append((lg_pine(g['LG']), tuple(rc_pine(r) for r in g['RC']), tuple(wo_pine(o) for o in g['WO']),
                      tuple(tr_pine(t) for t in g['TRS'] if t.m or t.p), zs, list(br.calls)))
    RUN.run(env, d, br, n, hook)
    P = {k: g[k] for k in INPUTS}
    kC, kG, kB, nL = g['kC'], g['kG'], g['kB'], g['nL']
    t1 = time.time()
    # the structure input: candles of every timeframe + the SMC file + oracle + timing model per engine
    ib = [j for j in range(n) if ib_last is None or j >= n - ib_last] if nL > 0 else []
    cl = R2.all_candles(d, kC, kB, ib)
    smo = dict(SMO_BASE, pbSwp2=P['pbR3'], pbBodyOn=P['pbR1'], pbBodyRef=P['pbR2'], altMode=P['altMode'])
    st = {k: R2.structure(d, cl[k], k, (P['iChkC'], P['iChkB']), smo) for k in range(kB, 8)}
    M = I.Model(P, d, kC, kG, kB, cl, st)
    mb = M.br
    t2 = time.time()
    bad = 0; rep = 0; first = None; ncall = 0; nE = 0
    for j in range(n):
        if j > 0: mb.bar(j, d.Ol[j], d.Hl[j], d.Ll[j], d.Cl[j])
        mb.calls = []
        calls, MM = M.bar(j)
        for c in calls:
            if c[0] == 'E': mb.entry(c[1], c[2], qty=c[3], limit=float('nan') if c[4] is None else c[4], alert_message=c[5])
            elif c[0] == 'X': mb.exit(c[1], from_entry=c[2], stop=c[3], limit=c[4], alert_message=c[5])
            elif c[0] == 'Q': mb.close(c[1], comment=c[2], alert_message=c[3])
            elif c[0] == 'C': mb.cancel(c[1])
        a = snaps[j]
        zs = tuple(tuple(zn_ind(z) for z in M.zones[k]) for k in range(kB, 8))
        b = (lg_ind(M.L), tuple(rc_ind(r) for r in M.RC), tuple(wo_ind(o) for o in M.WO),
             tuple(tr_ind(t) for t in M.TRS if t['m'] or t['p']), zs, list(mb.calls))
        lp = [x[1] for x in lbl if x[0] == j]; li = [x[1] for x in M.labels if x[0] == j]
        ncall += len(a[5]); nE += sum(1 for c in a[5] if c[0] == 'E')
        if a != b or lp != li:
            bad += 1
            if first is None: first = j
            if rep < maxrep and not quiet:
                rep += 1
                print('DIFF bar %d (%s)' % (j, d.Tl[j]))
                names = ('LEG', 'REACTIONS', 'ORDERS', 'TRADES', 'ZONES', 'CALLS')
                for nm, x, y in zip(names, a, b):
                    if x != y:
                        if nm == 'LEG':
                            for f, (u, v) in enumerate(zip(x, y)):
                                if u != v: print('   LEG field %d  PINE %s  IND %s' % (f, u, v))
                        elif nm == 'ZONES':
                            for kk, (u, v) in enumerate(zip(x, y)):
                                if u != v:
                                    su, sv = set(u), set(v)
                                    print('   ZONES tf %d  pine-only %s\n                ind-only  %s' % (kB + kk, sorted(su - sv)[:3], sorted(sv - su)[:3]))
                        else:
                            print('   %s\n     PINE %s\n     IND  %s' % (nm, x, y))
                if lp != li: print('   LABELS PINE %s\n          IND  %s' % (lp, li))
            if stop_at and bad >= stop_at: break
    tp = trade_rows(br); ti = trade_rows(mb)
    res = dict(cs=cs, date=date, n=n, ovr=ovr, kC=kC, kG=kG, kB=kB, bad=bad, first=first, calls=ncall, entry_calls=nE,
               trades=len(br.closed), trades_ind=len(mb.closed), trades_same=tp == ti, open=len(br.open), net=round(sum(t.pnl for t in br.closed), 2),
               labels=len(lbl), labels_ind=len(M.labels), reactions=sum(1 for x in lbl if x[1].startswith(('BUY:', 'SELL:'))),
               anom=len(br.anom) + len(mb.anom), secs=round(time.time() - t0, 1), secs_pine=round(t1 - t0, 1))
    return res


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    ib = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != '-' else None
    print(json.dumps(compare(cs, date, n, ovr, ib_last=ib)))
