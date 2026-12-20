# trace.py - print every trade of a run with its reaction text, entry / stop / target and exit
import sys, json, datetime
import sfs2run as R
cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
env, d, br = R.make(cs, date, n, ovr)
txt = {}
def hook(env, i, fills):
    g = env.g
    for o in g['WO']:
        txt[o.id] = (o.txt, o.en, o.sl, o.tp, o.ty)
log = R.run(env, d, br, n, hook)
def ts(i): return datetime.datetime.utcfromtimestamp(d.Tl[i]).strftime('%Y-%m-%d %H:%M')
for t in br.closed + br.open:
    tx = txt.get(t.eid, ('?',))
    print(ts(t.bar), t.eid, 'd', t.d, 'q', t.q, 'px %.2f' % t.px, '|', tx[0], '| en %.2f sl %.2f tp %.2f' % tx[1:4] if len(tx) > 1 else '',
          '| exit', (ts(t.xbar) if t.xbar is not None else '-'), t.cmt, ('%.2f' % t.xpx) if t.xpx else '', 'pnl', ('%.2f' % t.pnl) if t.pnl is not None else '')
