# search.py - random search + hill climb of the indicator's settings on 2021-23, report 2024-26 (never used to choose)
import numpy as np, sys, json, time, random, pickle
import fast as F, replay as RP, outcome as OC
KZ = {'none': None, 'L': [(120, 300)], 'NY': [(420, 600)], 'LC': [(600, 720)], 'AS': [(1200, 1440)],
      'L+NY': [(120, 300), (420, 600)], 'NY+LC': [(420, 720)], 'L+NY+LC': [(120, 300), (420, 720)]}
RS = [1.0, 1.5, 2.0, 3.0, 4.0]
BFS = [0.5, 1.0, 2.0, 3.0]
TIERS = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
OFN = RP.OFN; OFP = RP.OFP


def rand_setting(rng):
    P = dict(RP.DEF)
    t = TIERS[rng.integers(len(TIERS))]; P['uM'], P['uI'], P['uN'] = t
    P['ctOn'] = int(rng.random() < .85); P['pbOn'] = int(rng.random() < .6); P['hpOn'] = int(rng.random() < .7); P['hpEarly'] = int(rng.random() < .3)
    if not (P['ctOn'] or P['pbOn'] or P['hpOn']): P['ctOn'] = 1
    P['aOnly'] = int(rng.random() < .4); P['sgOnly'] = int(rng.random() < .15)
    P['ctPt'], P['pbPt'], P['hpPt'] = (int(x) for x in rng.integers(0, 5, 3))
    P['dpPt'], P['haPt'], P['sgPt'] = (int(x) for x in rng.integers(0, 5, 3))
    P['P'] = [int(x) for x in rng.integers(0, 5, 6)]
    for j in range(15):
        P[OFN[j]] = int(rng.random() < .75) if j != 10 else 0
        P[OFP[j]] = int(rng.integers(0, 5))
    P['scWin'] = int(rng.integers(1, 7)); P['ofMin'] = int(rng.integers(0, 9)); P['scMin'] = int(rng.integers(4, 30))
    P['nrOn'] = int(rng.random() < .8); P['nrN'] = int(rng.choice([3, 5, 10, 20, 40]))
    P['kz'] = str(rng.choice(list(KZ))); P['R'] = float(rng.choice(RS)); P['bf'] = float(rng.choice(BFS))
    return P


def mutate(P, rng):
    Q = json.loads(json.dumps(P))
    for _ in range(int(rng.integers(1, 4))):
        c = rng.integers(14)
        if c == 0: Q['scMin'] = max(1, Q['scMin'] + int(rng.choice([-3, -2, -1, 1, 2, 3])))
        elif c == 1: Q['ofMin'] = max(0, Q['ofMin'] + int(rng.choice([-2, -1, 1, 2])))
        elif c == 2:
            j = int(rng.integers(15))
            if j != 10: Q[OFP[j]] = int(np.clip(Q[OFP[j]] + rng.choice([-1, 1]), 0, 6))
        elif c == 3:
            j = int(rng.integers(15))
            if j != 10: Q[OFN[j]] = 1 - Q[OFN[j]]
        elif c == 4:
            j = int(rng.integers(6)); Q['P'][j] = int(np.clip(Q['P'][j] + rng.choice([-1, 1]), 0, 6))
        elif c == 5:
            k = str(rng.choice(['ctPt', 'pbPt', 'hpPt', 'dpPt', 'haPt', 'sgPt'])); Q[k] = int(np.clip(Q[k] + rng.choice([-1, 1]), 0, 6))
        elif c == 6: Q['scWin'] = int(np.clip(Q['scWin'] + rng.choice([-1, 1]), 1, 10))
        elif c == 7: Q['R'] = float(rng.choice(RS))
        elif c == 8: Q['bf'] = float(rng.choice(BFS))
        elif c == 9: Q['kz'] = str(rng.choice(list(KZ)))
        elif c == 10:
            t = TIERS[rng.integers(len(TIERS))]; Q['uM'], Q['uI'], Q['uN'] = t
        elif c == 11:
            k = str(rng.choice(['ctOn', 'pbOn', 'hpOn', 'hpEarly', 'aOnly', 'sgOnly'])); Q[k] = 1 - Q[k]
            if not (Q['ctOn'] or Q['pbOn'] or Q['hpOn']): Q['ctOn'] = 1
        elif c == 12: Q['nrOn'] = 1 - Q['nrOn']
        elif c == 13: Q['nrN'] = int(rng.choice([3, 5, 10, 20, 40]))
    return Q


class Ev:
    def __init__(self, cs, name):
        self.r = F.load(cs, name); self.B = F.Book(self.r)
        T = self.r['T']
        import pandas as pd
        ny = pd.to_datetime(T, unit='s', utc=True).tz_convert('America/New_York')
        self.ny0 = (ny.hour * 60 + ny.minute).values
        self.kzm = {}
        for k, v in KZ.items():
            if v is None: self.kzm[k] = None; continue
            m = np.zeros(len(T), bool)
            for a, b in v:
                # the indicator's time(timeframe.period, sess) = the bar's open time inside the session
                m |= (self.ny0 >= a) & (self.ny0 < b)
            self.kzm[k] = m
        self.year = self.B.year
        days = (T[-1] - T[0]) / 86400 * 5 / 7
        self.daysA = ((self.year <= 2023).sum() / len(T)) * days; self.daysB = days - self.daysA

    def run(self, P):
        f = self.r['fok'] if self.kzm[P['kz']] is None else (self.r['fok'] & self.kzm[P['kz']])
        s = self.B.sig(P, fok=f)
        if not s: return None
        tr = self.B.trades(s, P['bf'])
        g = OC.result_R(tr, P['R'])
        return tr, g

    def score(self, P, minA):
        x = self.run(P)
        if x is None: return -9, None
        tr, g = x
        A = tr['year'] <= 2023
        gA = g[A]
        if len(gA) < minA: return -9 + len(gA) / minA, x
        # t-like score on 2021-23 (mean / standard error), mild preference for more trades
        return float(gA.mean() / (gA.std() / np.sqrt(len(gA)) + 1e-9)), x


def summary(ev, P, x):
    tr, g = x
    y = tr['year']; A = y <= 2023; B = ~A
    out = dict(n=len(g), nA=int(A.sum()), nB=int(B.sum()), perDayA=A.sum() / ev.daysA, perDayB=B.sum() / ev.daysB,
               winA=float((g[A] > 0).mean()) if A.any() else None, winB=float((g[B] > 0).mean()) if B.any() else None,
               avgA=float(g[A].mean()) if A.any() else None, avgB=float(g[B].mean()) if B.any() else None,
               sumA=float(g[A].sum()), sumB=float(g[B].sum()),
               yr={int(k): [int((y == k).sum()), round(float(g[y == k].mean()), 3)] for k in np.unique(y)})
    return out


if __name__ == '__main__':
    cs = int(sys.argv[1]); names = sys.argv[2].split(','); nrand = int(sys.argv[3]); nclimb = int(sys.argv[4]); minA = int(sys.argv[5])
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    rng = np.random.default_rng(seed)
    res = []
    for name in names:
        ev = Ev(cs, name)
        t0 = time.time(); best = []
        for q in range(nrand):
            P = rand_setting(rng); sc, x = ev.score(P, minA)
            best.append((sc, q, P))
        best.sort(key=lambda z: -z[0])
        top = best[:8]
        for b0 in range(len(top)):
            sc, _, P = top[b0]
            for it in range(nclimb):
                Q = mutate(P, rng); s2, _ = ev.score(Q, minA)
                if s2 > sc: sc, P = s2, Q
            top[b0] = (sc, b0, P)
        top.sort(key=lambda z: -z[0])
        for sc, _, P in top:
            x = ev.run(P)
            res.append(dict(cs=cs, name=name, scoreA=sc, P=P, sum=summary(ev, P, x)))
        print(name, 'secs %.0f' % (time.time() - t0), flush=True)
    pickle.dump(res, open('search_%d_%s_s%d.pkl' % (cs, '-'.join(names), seed), 'wb'))
    for r in sorted(res, key=lambda z: -z['scoreA'])[:10]:
        s = r['sum']
        print('%s tA %.2f | A n%d %.2f/day win %.0f%% avg %+.3f | B n%d %.2f/day win %.0f%% avg %+.3f | R %s bf %s kz %s' % (
            r['name'], r['scoreA'], s['nA'], s['perDayA'], 100 * (s['winA'] or 0), s['avgA'] or 0, s['nB'], s['perDayB'], 100 * (s['winB'] or 0),
            s['avgB'] or 0, r['P']['R'], r['P']['bf'], r['P']['kz']))
