# fcchk2.py - force close / Friday close check of the v2.0 strategy: run it alone, record the Pine's xFc / Friday flags per
# bar, and the trades closed by 'Time flat' / 'Weekend' with their exit bar times (copy of ../sfs/fcchk.py for v2)
# python3 fcchk2.py cs date n '{ovr}'
import sys, json, datetime, collections
from zoneinfo import ZoneInfo
import sfs2run as S
UTC = datetime.timezone.utc; IST = ZoneInfo('Asia/Kolkata'); NY = ZoneInfo('America/New_York')
cs, date, n = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); ovr = json.loads(sys.argv[4])
env, d, br = S.make(cs, date, n, ovr)
n = getattr(d, 'n', len(d.Tl))
g = env.g; fc = []; fr = []
def hook(env_, i, fills):
    if g['xFc']: fc.append(i)
    if g['xFri']: fr.append(i)
S.run(env, d, br, n, hook)
u = lambda t: datetime.datetime.fromtimestamp(t, UTC)
print('force-close bars', len(fc), 'friday-flag bars', len(fr))
# one force bar per force moment: the moment lies in (previous close, this close]
fm = ovr.get('xFcT', '02:00'); h, m = map(int, fm.split(':'))
bad = 0; days = collections.Counter()
for i in fc:
    t1 = d.Tl[i] + cs; t0 = d.Tl[i - 1] + cs if i > 0 else d.Tl[i]
    lc = datetime.datetime.fromtimestamp(t1, IST)
    f1 = datetime.datetime(lc.year, lc.month, lc.day, h, m, tzinfo=IST).timestamp()
    f0 = f1 - 86400 if f1 > t1 else f1
    if not (t0 < f0 <= t1): bad += 1
    days[datetime.datetime.fromtimestamp(f0, IST).date()] += 1
print('force bars not holding a moment:', bad, '| days with 2+ force bars:', sum(1 for v in days.values() if v > 1))
# every force moment inside the data is caught by some bar (moments falling in a gap are caught by the next bar)
t_first = d.Tl[1] + cs; t_last = d.Tl[n - 1] + cs
day = datetime.datetime.fromtimestamp(t_first, IST).date(); miss = 0; tot = 0; gap = 0
while True:
    f = datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=IST).timestamp()
    if f > t_last: break
    if f > t_first:
        tot += 1
        caught = [i for i in fc if (d.Tl[i - 1] + cs) < f <= d.Tl[i] + cs]
        if not caught: miss += 1
        elif d.Tl[caught[0]] + cs != f: gap += 1
    day += datetime.timedelta(days=1)
print('force moments', tot, 'missed', miss, 'caught on a later candle (no candle closes at the moment):', gap)
cm = collections.Counter(t.cmt for t in br.closed)
print('closed trades by comment', dict(cm))
for t in br.closed:
    if t.cmt in ('Time flat', 'Weekend'):
        print('  %-9s %-8s exit bar %s UTC = %s IST / %s NY' % (t.cmt, t.eid, u(d.Tl[t.xbar]).strftime('%a %Y-%m-%d %H:%M'),
              datetime.datetime.fromtimestamp(d.Tl[t.xbar], IST).strftime('%H:%M'), datetime.datetime.fromtimestamp(d.Tl[t.xbar], NY).strftime('%a %H:%M')))
