# fast.py - vectorised version of replay.signals + trade results with a cache; = replay.signals (checked in selftest)
import numpy as np, pickle, glob, os
import replay as RP, outcome as OC
REC = '/tmp/claude-0/s/626716654269/scratchpad/opt/rec'


def load(cs, name):
    fs = sorted(glob.glob('%s/%d_%s_*.pkl' % (REC, cs, name)))
    rs = [pickle.load(open(f, 'rb')) for f in fs]
    r = dict(cs=cs)
    for k in ('T', 'O', 'H', 'L', 'C', 'ob', 'os', 'fok', 'qtr', 'atr'):
        r[k] = np.concatenate([x[k] for x in rs])
    r['cands'] = [c for x in rs for c in x['cands']]
    return r


class Book:
    def __init__(self, r):
        self.r = r; self.pp = RP.prep(r); self.n = self.pp['n']
        cv = self.pp['cv']; self.ci = self.pp['ci']
        self.side = np.where(cv[:, 0] == 1, 0, 1)
        self.order = np.arange(len(cv))
        self.cache = {}
        T = r['T']
        # New York clock minutes of the NEXT bar start, IST hour, weekday
        import pandas as pd
        ts = pd.to_datetime(T + r['cs'], unit='s', utc=True)
        ny = ts.tz_convert('America/New_York')
        self.nyMin = (ny.hour * 60 + ny.minute).values
        ist = ts.tz_convert('Asia/Kolkata'); self.istH = ist.hour.values
        self.year = pd.to_datetime(T, unit='s').year.values
        self.dow = ny.dayofweek.values

    def sig(self, P, fok=None):
        pp = self.pp; n = self.n
        sc, of, okm = RP.of_scores(pp, P)
        f = self.r['fok'] if fok is None else fok
        sd, tot, ok, a, ty, k = RP.cand_points(pp, P)
        gate = f & okm & (of >= P['ofMin'])  # (2, n)
        return self._finish(P, sc, of, okm, f, sd, tot, ok, a, ty, k, gate)

    def _finish(self, P, sc, of, okm, f, sd, tot, ok, a, ty, k, gate):
        n = self.n
        sel = ok & gate[self.side, self.ci]
        j = np.flatnonzero(sel)
        if len(j) == 0: return []
        o = np.lexsort((self.order[j], -tot[j], self.ci[j], self.side[j]))
        j = j[o]
        key = self.side[j] * n + self.ci[j]
        first = np.concatenate([[True], key[1:] != key[:-1]])
        j = j[first]
        s_ = self.side[j]; i_ = self.ci[j]
        best = np.full((2, n), -1, np.int64); best[s_, i_] = tot[j]
        bty = np.full((2, n), -1, np.int8); bty[s_, i_] = ty[j]
        ba = np.zeros((2, n), bool); ba[s_, i_] = a[j]
        bk = np.full((2, n), -1, np.int8); bk[s_, i_] = k[j]
        to = sc + best
        sig = gate & (best >= 0) & (bool(P['allM']) | (to >= P['scMin']))
        both = sig[0] & sig[1]
        sb = sig[0] & ~(both & ~(to[0] > to[1])); ss = sig[1] & ~(both & ~(to[1] > to[0]))
        out = []
        lsB = lsS = -10 ** 7
        nrN = P['nrN'] if P['nrOn'] else 0
        for i in np.flatnonzero(sb | ss):
            b = sb[i] and i - lsB >= nrN; s = ss[i] and i - lsS >= nrN
            if b:
                lsB = i
                if P['nrOpp']: lsS = -10 ** 7
            if s:
                lsS = i
                if P['nrOpp']: lsB = -10 ** 7
            if b: out.append((i, 1, int(bty[0, i]), bool(ba[0, i]), int(to[0, i]), int(bk[0, i])))
            if s: out.append((i, -1, int(bty[1, i]), bool(ba[1, i]), int(to[1, i]), int(bk[1, i])))
        return out

    def trades(self, sig, bf=1.0, bfU='Price'):
        if not sig: return None
        key = (bf, bfU)
        c = self.cache.get(key)
        if c is None:
            c = self.cache[key] = {}
        need = [s for s in sig if (s[0], s[1]) not in c]
        if need:
            tr = OC.trades(self.r, need, bf, bfU)
            for q, s in enumerate(need):
                c[(s[0], s[1])] = (tr['st'][q], tr['mfe'][q], tr['mtm'][q], tr['costR'][q], tr['rk'][q], tr['held'][q])
        v = np.array([c[(s[0], s[1])] for s in sig])
        I = np.array([s[0] for s in sig])
        return dict(I=I, D=np.array([s[1] for s in sig]), st=v[:, 0], mfe=v[:, 1], mtm=v[:, 2], costR=v[:, 3], rk=v[:, 4], held=v[:, 5],
                    ty=np.array([s[2] for s in sig]), a=np.array([s[3] for s in sig]), sc=np.array([s[4] for s in sig]),
                    k=np.array([s[5] for s in sig]), year=self.year[I], nyMin=self.nyMin[I])
