import time, numpy as np
from mmrun import *
A, d = user_candles()
t0 = time.time()
N = len(d.Tl); K = 5000                       # the Basic plan shows about 5,000 candles
dd = Data(900, d.Tl[-K:], d.Ol[-K:], d.Hl[-K:], d.Ll[-K:], d.Cl[-K:]); off = N - K
ist = lambda b: str(np.datetime64(int(dd.Tl[b]) + 19800, 's'))[:16]
env = make(dd, vis=(dd.TMl[-200], dd.TMl[-1]), now=dd.TMl[-1] + 2 * 60000 + 29000)
al = run(env)
g = env.g; print('secs %.1f' % (time.time() - t0), 'last candle', ist(K - 1), {k: env.reg.nlive[k] for k in ('line', 'label', 'box')})
from base import S23
want = [(s, i) for s, i in S23] + [(-1, A.i24), (1, A.i25)]
sg = g['sg']; got = [(s.d, s.b + off) for s in sg]
print('signals kept', len(got), 'match the 25:', got == want, 'missing', [x for x in want if x not in got], 'extra', [x for x in got if x not in want])
for s in sg: print(g['f_sd'](s.d), ist(s.b), 'swing', ist(s.sb)[5:], '%.3f' % s.sp, 'BO %.3f' % s.bo, 'STAR' if s.sb == g['zJ'].b or s.sb in g['mj'] else '')
print('all', g['nAll'], 'removed', g['nBad'])
mt = g['mt']; print('main', mt.d, mt.en, mt.sl, mt.tp, mt.hit, ist(mt.b))
print('--- table')
for o in env.reg.objs['table']:
    for k, c in sorted(o.d['cells'].items(), key=lambda x: (x[0][1], x[0][0])): print(k, repr(c['text']), '|', repr(c['tooltip']))
print('--- line texts')
for o in env.reg.objs['label']:
    if not o.dead and o.d['style'] in ('left', 'right') and not isna(o.d['x']): print(o.d['text'], '| x', o.d['x'], '(last', K - 1, ') y %.3f' % o.d['y'], '|', repr(o.d['tooltip']))
print('--- newest arrow / dot'); 
for o in [o for o in env.reg.objs['label'] if not o.dead and o.d['style'] not in ('left', 'right')][-4:]: print(o.d['style'], o.d['text'], ist(dd.TMl.index(o.d['x'])), '%.3f' % o.d['y'], repr(o.d['tooltip']))
