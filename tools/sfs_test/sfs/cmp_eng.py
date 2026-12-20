# cmp_eng.py - every structure engine of the strategy (1m .. 1M, sweep check OFF) vs the SMC file (fix 4, its own Pine) run on
# the SAME candles as its chart: after every candle the trend, the CHOCH* / BOS* levels with all their fields, the event, the
# leg high / low; strong: SMC's main strong mark (an emoji label at a BOS that took its IDM) = the strategy's sg on the new level.
import sys, os, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfsrun as S
import ofrun as O
import bench as B

SMC = '/home/user/smc-work/SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.0.txt'
SLF = ('x1', 'price', 'sid', 'born', 'swpP', 'swpB', 'refP', 'idmP', 'idmB', 'idmHit', 'swpT')
EMO_MAIN = '\U0001F4AA'


def nn(v):
    return 'nan' if B.isna(v) else B.norm(v)


def sl(o):
    return None if B.isna(o) else tuple(nn(getattr(o, f)) for f in SLF)


def record(cs, n0, n, ovr, wconv='fri', date=None):
    """run the strategy; per engine the candles it got and its state after each candle"""
    if cs >= 14400:
        import sdata as SD
        env, d, br = SD.make(cs, date, n, ovr, wconv=wconv); n = d.n
    else:
        env, d, br = S.make(cs, n0, n, ovr, wconv=wconv)
    g = env.g
    cand = {k: [] for k in range(8)}
    st = {k: [] for k in range(8)}
    evs = []

    def wrap(env_=None):
        o_pre, o_brk, o_ev = g['f_pre'], g['f_brk'], g['f_evLog']

        def pre(e, o, h, l, c, t):
            cand[e.k].append((t, o, h, l, c))
            return o_pre(e, o, h, l, c, t)

        def brk(e, upC):
            evs.clear()
            r = o_brk(e, upC)
            up = [x for x in evs if x[0] == 1]; dn = [x for x in evs if x[0] == -1]
            # strong mark at a BOS: the new opposite level's sg
            sgm = False
            for dd, kind, sg in evs:
                if kind == 1:
                    o = e.fl if dd == 1 else e.cl
                    if not B.isna(o) and o.sg: sgm = True
            st[e.k].append((e.n, e.tr, sl(e.cl), sl(e.fl), up[0][1] if up else 0, dn[0][1] if dn else 0, nn(e.hi), nn(e.lo), sgm))
            return r

        def ev(e, dd, kind, sg):
            evs.append((dd, kind, bool(sg)))
            return o_ev(e, dd, kind, sg)
        g['f_pre'], g['f_brk'], g['f_evLog'] = pre, brk, ev
    env.hook = wrap; env.hook_names = ('f_pre', 'f_brk', 'f_evLog')
    for i in range(n):
        if i > 0: br.bar(i, d.Ol[i], d.Hl[i], d.Ll[i], d.Cl[i])
        br.calls = []
        env.step(i, n)
    return cand, st, d


class CData(B.Data):
    """chart bars = given candles (t in ms of the candle's close for the strategy; here only the order matters)"""
    def __init__(self, base, cl, cs):
        self.__dict__.update({k: v for k, v in base.__dict__.items()})
        self.htf = {}
        t = np.array([x[0] // 1000 for x in cl], dtype=np.int64)
        o = np.array([x[1] for x in cl]); h = np.array([x[2] for x in cl]); l = np.array([x[3] for x in cl]); c = np.array([x[4] for x in cl])
        # unique increasing times (the candle close time is unique per engine)
        self.T = t; self.O = o; self.H = h; self.L = l; self.C = c; self.V = np.ones(len(t))
        self.cs = cs
        self.css, self.cd17, self.coff = B.session_starts(self.T)
        self.Tl = self.T.tolist(); self.Ol = o.tolist(); self.Hl = h.tolist(); self.Ll = l.tolist(); self.Cl = c.tolist()
        self.Vl = self.V.tolist(); self.HLl = ((h + l + 2 * c) / 4).tolist(); self.H2l = ((h + l) / 2).tolist()
        self.H3l = ((h + l + c) / 3).tolist(); self.O4l = ((o + h + l + c) / 4).tolist(); self.TMl = [int(x) * 1000 for x in self.Tl]


def smc_run(base, cl, ovr, k):
    cs = {0: 60, 1: 300, 2: 900, 3: 3600}.get(k, 14400)
    d = CData(base, cl, cs)
    prog = B.Prog(SMC, 'SMC')
    env = B.Env(prog, d, ovr, False, True)
    import ref as _R
    _R.safe_sec(env)
    g = env.g
    out = []
    n = len(cl)
    for i in range(n):
        nl0 = len(env.reg.objs['label'])
        env.step(i, n)
        smk = any(o.d.get('text') == EMO_MAIN for o in env.reg.objs['label'][nl0:])
        out.append((i, g['trendDir'], sl(g['ceilS']), sl(g['florS']), (2 if g['evChoUp'] else 1 if g['evBosUp'] else 0),
                    (2 if g['evChoDn'] else 1 if g['evBosDn'] else 0), nn(g['mRunHi']), nn(g['mRunLo']), smk))
    return out


def compare(cs, date, n, ovr, maxrep=3, ks=None):
    n0 = O.find_index(cs, date) if cs < 14400 else 0
    t0 = time.time()
    cand, st, d = record(cs, n0, n, ovr, date=date)
    smo = dict(pbSwp2=ovr.get('pbR3', True), pbBodyOn=ovr.get('pbR1', False), pbBodyRef=ovr.get('pbR2', False),
               altMode=ovr.get('altMode', False), histBars=10 ** 9, i_m_fvg=False, i_m_vob=False, i_m_htf=False, **{'i_tf_' + x: False for x in ('1m', '2m', '3m', '5m', '10m', '15m', '30m', '1h', '2h', '3h', '4h', '6h', '8h', '12h', '1d', '1w', '1M')})
    res = {}
    for k in (ks if ks is not None else range(8)):
        cl = cand[k]
        if len(cl) < 5: res[k] = dict(candles=len(cl)); continue
        ref = smc_run(d, cl, smo, k)
        mine = st[k]
        bad = 0; rep = 0; far = 0; nev = 0; nsg = 0
        for a, b in zip(ref, mine):
            A = a[1:8]; Bv = b[1:8]
            nev += (b[4] > 0 or b[5] > 0); nsg += b[8]
            sgd = a[8] != b[8]
            if sgd and b[8] and not a[8]:
                # SMC draws the mark only when the leg start is <= 1500 bars back
                lv = b[3] if b[4] == 1 else b[2]
                if lv is not None and a[0] - lv[0] > 1500:
                    far += 1; sgd = False
            if A != Bv or sgd:
                bad += 1
                if rep < maxrep:
                    rep += 1
                    print('  tf %d DIFF candle %d' % (k, a[0]))
                    for j, (x, y) in enumerate(zip(a[1:], b[1:])):
                        if x != y: print('     field', j, 'SMC', x, '\n               NEW', y)
        res[k] = dict(candles=len(cl), states=len(mine), bad=bad, events=nev, strong=nsg, strong_only_new=far)
    return dict(cs=cs, date=date, n=n, ovr=ovr, res=res, secs=round(time.time() - t0, 1))


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    ovr.setdefault('iChkC', False); ovr.setdefault('iChkB', False); ovr.setdefault('iHtf', '1M'); ovr.setdefault('iMtf', '1W')
    print(json.dumps(compare(cs, date, n, ovr)))
