# sofrun.py - runs SMC_OrderFlow_by_EnthraX_v1.0 (its own Pine, translated by p2p + the m3 bench) bar by bar on real gold
# candles, and the SMC file (fix 4) next to it. Test only. Test rewrites are equivalent in Pine (x[1] of a global ta call ->
# a helper series; math.sum -> a ta site; request.security_lower_tf -> request.sltf).
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'of12'))
sys.path.insert(0, os.path.join(HERE, '..', 'm3'))
sys.path.insert(0, os.path.join(HERE, '..', 'ob'))
import ofrun as O
import bench as B

SRC = os.path.join(HERE, 'SMC_OrderFlow_by_EnthraX_v1.0.txt')
SMC = '/home/user/smc-work/SMC_Structure_Fractal_FVG_OB_by_EnthraX_v1.0.txt'

REW = [
    ('float avV = ta.sma(vv, aLen)[1]', 'float avV0 = ta.sma(vv, aLen)\nfloat avV = avV0[1]'),
    ('float avR = ta.sma(rng, aLen)[1]', 'float avR0 = ta.sma(rng, aLen)\nfloat avR = avR0[1]'),
    ('bool nLo = low < ta.lowest(low, exLook)[1]', 'float exLo0 = ta.lowest(low, exLook)\nbool nLo = low < exLo0[1]'),
    ('bool nHi = high > ta.highest(high, exLook)[1]', 'float exHi0 = ta.highest(high, exLook)\nbool nHi = high > exHi0[1]'),
    ('ta.ema(close, hbLen)[1], lookahead = barmerge.lookahead_on)', 'ta.ema(close, hbLen), lookahead = barmerge.lookahead_on, lag = 1)'),
    ('math.sum(', 'ta.msum('),
    ('request.security_lower_tf(', 'request.sltf('),
]


def make(cs, n0, n, ovr=None, extra=(), src=SRC, live=False, data=None, **kw):
    O.REW[:] = []
    text, gh = O.rewrite(open(src, encoding='utf-8').read(), list(REW) + list(extra))
    tmp = os.path.join(HERE, '_run_src_%d.txt' % os.getpid())
    open(tmp, 'w', encoding='utf-8').write(text)
    prog = B.Prog(tmp, 'SOF')
    for it in prog.items:
        it[2] = re.sub(r'(?<![\w.])None(?![\w])', 'NAV', it[2])
        it[2] = re.sub(r'(?<![\w.])in rng \(|(?<![\w.])in rng\(', 'in __rng(', it[2])
        it[4] = compile(it[2], 'SOF:%s' % (it[3] or '')[:40], 'exec')
    os.remove(tmp)
    d = data or B.Data(cs, n0, n)
    env = O.OEnv(prog, d, ovr or {}, gh, live, **kw)
    env.g['str'].replace_all = lambda s, x, y: s.replace(x, y)
    return env, d


def make_smc(d, ovr, live=False):
    prog = B.Prog(SMC, 'SMC')
    return B.Env(prog, d, ovr, live, True)


if __name__ == '__main__':
    import time as _tm
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    n0 = O.find_index(cs, date)
    env, d = make(cs, n0, n)
    t0 = _tm.time()
    for i in range(n):
        env.step(i, n)
    print('bars', n, 'secs %.1f' % (_tm.time() - t0))
