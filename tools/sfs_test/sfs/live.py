# live.py - the strategy with the drawing part run on EVERY bar (bar_index = last_bar_index each bar, like a live chart):
# no error, never more than 500 lines / labels / boxes, no object deleted by TradingView's limit, table cells filled.
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfsrun as S
import ofrun as O
import bench as B

def run(cs, date, n, ovr, wconv='fri'):
    t0 = time.time()
    if cs >= 14400:
        import sdata as SD
        env, d, br = SD.make(cs, date, n, ovr, wconv=wconv); n = d.n
    else:
        n0 = O.find_index(cs, date)
        env, d, br = S.make(cs, n0, n, ovr, wconv=wconv)
    env.live = True
    mx = {k: 0 for k in ('line', 'label', 'box')}
    cells = 0
    def hook(env_, i, fills):
        nonlocal cells
        for k in mx: mx[k] = max(mx[k], env.reg.nlive[k])
    S.run(env, d, br, n, hook)
    auto = {k: sum(1 for o in env.reg.objs[k] if o.auto) for k in ('line', 'label', 'box')}
    tb = env.reg.objs['table']
    ncell = len(tb[0].d.get('cells', {})) if tb and hasattr(tb[0], 'd') else 0
    return dict(cs=cs, date=date, n=n, ovr=ovr, max_live=mx, auto_deleted=auto, tables=len(tb), table_keys=sorted(tb[0].d.keys())[:8] if tb else None,
                trades=len(br.closed), anom=br.anom[:3], secs=round(time.time() - t0, 1))

if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    print(json.dumps(run(cs, date, n, ovr)))
