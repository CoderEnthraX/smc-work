# rates2.py - how often the v2.0 strategy trades with given settings (its own Pine on real gold candles, TradingView-style
# broker, 0.13 per contract commission): trades, trades a month, wins, net, exits by type. NOT a profit study.
# python3 rates2.py cs date n '{ovr}' [name]      (IBL=0 python3 rates2.py ... = no lower-timeframe candles at all)
import sys, os, json, time, collections, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfs2run as RUN


def run(cs, date, n, ovr, name=''):
    t0 = time.time()
    ibl = os.environ.get('IBL')          # IBL=N: only the last N chart bars get lower-timeframe candles (TradingView's intrabar limit)
    RUN.LIMIT['n'] = int(ibl) if ibl not in (None, '') else None
    env, d, br = RUN.make(cs, date, n, ovr)
    n = getattr(d, 'n', len(d.Tl))
    RUN.run(env, d, br, n)
    tr = br.closed
    days = (d.Tl[n - 1] - d.Tl[0]) / 86400.0
    wins = sum(1 for t in tr if t.pnl > 0)
    kinds = collections.Counter((t.cmt or '?').split(' ')[0] for t in tr)
    ent = collections.Counter(t.eid.split('-')[0] for t in tr)
    yrs = collections.defaultdict(lambda: [0, 0.0])
    for t in tr:
        y = datetime.datetime.utcfromtimestamp(d.Tl[t.xbar]).year
        yrs[y][0] += 1; yrs[y][1] += t.pnl
    return dict(name=name, cs=cs, date=date, n=n, ib_last=RUN.LIMIT['n'], first=str(datetime.datetime.utcfromtimestamp(d.Tl[0]).date()),
                last=str(datetime.datetime.utcfromtimestamp(d.Tl[n - 1]).date()), trades=len(tr),
                per_month=round(len(tr) / days * 30.44, 2), win_pct=round(100.0 * wins / len(tr), 1) if tr else None,
                net=round(sum(t.pnl for t in tr), 2), exits=dict(kinds), entries=dict(ent),
                years={y: [v[0], round(v[1], 2)] for y, v in sorted(yrs.items())}, anom=br.anom[:3], secs=round(time.time() - t0, 1))


if __name__ == '__main__':
    cs = int(sys.argv[1]); date = sys.argv[2]; n = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    print(json.dumps(run(cs, date, n, ovr, sys.argv[5] if len(sys.argv) > 5 else '')), flush=True)
