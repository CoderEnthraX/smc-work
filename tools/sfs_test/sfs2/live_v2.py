# live_v2.py - the v2.0 strategy with the drawing part run on EVERY bar (bar_index = last_bar_index each bar, like a live
# chart): no error, never more than 500 lines / labels / boxes, no object deleted by TradingView's limit, table filled.
# python3 live_v2.py cs date n '{ovr}'      (or no arguments = the built-in list, one JSON line each)
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfs2run as RUN

ALL = dict(iEA=True, iEB=True, iEC=True, iED=True, iEE=True, iEF=True, iEG0=True, iEG1=True, iEG2=True)
LIST = [
    (900, '2024-05-06', 6000, dict(ALL, iSg1=False, iSg2=False, iMulti=True, iBeOn=True, iPcOn=True, iTrOn=True)),
    (900, '2025-01-06', 6000, {}),
    (300, '2025-03-03', 8000, dict(ALL, iSg1=False)),
    (60, '2025-03-03', 20000, dict(ALL, iSg1=False, iLegTf='15m', iPcOn=True)),
    (3600, '2023-06-05', 3000, dict(ALL, iLegTf='4h')),
    (14400, '2021-03-01', 2500, dict(ALL)),
    (86400, '2021-01-11', 1200, dict(ALL, iSg1=False)),
]


def run(cs, date, n, ovr):
    t0 = time.time()
    env, d, br = RUN.make(cs, date, n, ovr)
    n = getattr(d, 'n', len(d.Tl))
    env.live = True
    mx = {k: 0 for k in ('line', 'label', 'box')}

    def hook(env_, i, fills):
        for k in mx: mx[k] = max(mx[k], env.reg.nlive[k])
    RUN.run(env, d, br, n, hook)
    auto = {k: sum(1 for o in env.reg.objs[k] if o.auto) for k in ('line', 'label', 'box')}
    tb = env.reg.objs['table']
    cells = tb[0].d.get('cells', {}) if tb and hasattr(tb[0], 'd') else {}
    return dict(cs=cs, date=date, n=n, ovr=ovr, max_live=mx, auto_deleted=auto, tables=len(tb), cells=len(cells),
                trades=len(br.closed), anom=br.anom[:3], secs=round(time.time() - t0, 1))


if __name__ == '__main__':
    if len(sys.argv) > 3:
        cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
        ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
        print(json.dumps(run(cs, date, n, ovr)))
    else:
        for cs, date, n, ovr in LIST:
            try:
                print(json.dumps(run(cs, date, n, ovr)), flush=True)
            except Exception as e:
                import traceback
                traceback.print_exc()
                print(json.dumps(dict(cs=cs, date=date, error=repr(e)[:300])), flush=True)
