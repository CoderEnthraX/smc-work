"""other readings of RULE3: signals (+ new - gone) and stars against the delivered files"""
import csv, types, numpy as np
import rule_b as B
src = open('rule3_b.py').read()
def module(s):
    m = types.ModuleType('b3'); m.__dict__['__name__'] = 'b3'; exec(compile(s, 'b3', 'exec'), m.__dict__); return m
L = [('as delivered', []),
     ('POS >= 0.4 with plain floats', [("(p * 10 >= w * 9)", "((c['c'] - c['l'].rolling(50, min_periods=1).min()) / (c['h'].rolling(50, min_periods=1).max() - c['l'].rolling(50, min_periods=1).min()) - 0.5 >= 0.4)"),
                                        ("(p * 10 <= w)", "((c['c'] - c['l'].rolling(50, min_periods=1).min()) / (c['h'].rolling(50, min_periods=1).max() - c['l'].rolling(50, min_periods=1).min()) - 0.5 <= -0.4)")]),
     ('POS > 0.4 (ties left out)', [("(p * 10 >= w * 9)", "(p * 10 > w * 9)"), ("(p * 10 <= w)", "(p * 10 < w)")]),
     ('MOVE = 0 also counts as up / down', [("M.gt(0).all(axis=1), M.lt(0).all(axis=1)", "M.ge(0).all(axis=1), M.le(0).all(axis=1)")]),
     ('H50 / L50 without candle i', [("c['h'].rolling(50, min_periods=1).max() * 200", "c['h'].rolling(50, min_periods=1).max().shift(1) * 200"), ("c['l'].rolling(50, min_periods=1).min() * 200", "c['l'].rolling(50, min_periods=1).min().shift(1) * 200")]),
     ('L(n) = one day further back (n full days + today)', [("lc.shift(n) ", "lc.shift(n + 1) ")]),
     ('S from 61 changes', [("chg.rolling(60)", "chg.rolling(61)")]),
     ('S = standard deviation of the 60 changes', [("1.2533 * chg.rolling(60).mean().shift(1)", "lc.diff().rolling(60).std().shift(1)")]),
     ('S without the factor 1.2533', [("1.2533 * chg", "1.0 * chg")]),
     ('simple % changes in S instead of ln', [("chg = lc.diff().abs()", "chg = d['close'].pct_change().abs()")]),
     ('wait more than 16 candles', [("i - last >= 16", "i - last > 16")]),
     ('star SCORE limit 0.42', [(">= 0.37", ">= 0.42"), ("<= -0.37", "<= -0.42")]),
     ('star with MOVE(60) instead of MOVE(250)', [("c['m250'].abs() >= 0.8", "c['m60'].abs() >= 0.8")])]
D = {n: {k: np.load(B.FOLDER + n + '.npz')[k] for k in ('t', 'o', 'h', 'l', 'c', 'sp')} for n in B.MOST}
REF = {n: {(int(r['t_signal']), int(r['side'])): int(r['star']) for r in csv.DictReader(open(B.FOLDER + 'out3_%s.csv' % n))} for n in D}
print('%-52s %-34s %-34s' % ('reading', 'gold_2021_2026', 'gold_2004_2011'))
for title, ch in L:
    s = src
    for a, b in ch: assert a in s, (title, a); s = s.replace(a, b)
    m = module(s); out = []
    for n in D:
        c, d = m.table3(D[n]); sg = m.signals3(c); t = c['t'].to_numpy(); sb, ss = c['star_buy'].to_numpy(), c['star_sell'].to_numpy()
        X = {(int(t[i]), q): int(sb[i] if q == 1 else ss[i]) for i, q in sg}; ref = REF[n]
        out.append('%4d (+%d -%d) stars %d (+%d -%d)' % (len(X), len(set(X) - set(ref)), len(set(ref) - set(X)), sum(X.values()), sum(1 for k, v in X.items() if v and not ref.get(k)), sum(1 for k, v in ref.items() if v and not X.get(k))))
    print('%-52s %-34s %-34s' % (title, *out), flush=True)
