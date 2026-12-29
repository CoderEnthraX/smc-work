"""
Program A = RULE2.md written out as directly as possible (plain Python / numpy).
Every value of candle i is worked out from the lists of candles and days - nothing is carried along,
except the two 'last signal' counters that the rule itself asks for.
Section numbers in the comments = sections of RULE2.md.
"""
import csv, datetime as dt
import numpy as np
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
UTC = dt.timezone.utc
FOLDER = '/tmp/claude-0/s/626716654269/scratchpad/indep2/'
FILES = {'gold_2021_2026': 57600, 'gold_2004_2011': 3840}      # name -> most rows a trade is followed (section 7)
LEVELS = (0.37, 0.42)
RANGE_DAYS = (10, 20, 50, 100, 200)                            # ranges 4 .. 8


def load(name):
    z = np.load(FOLDER + name + '.npz')
    return {k: z[k].copy() for k in ('t', 'o', 'h', 'l', 'c', 'sp')}


# ---------------------------------------------------------------- 1. candles
def make_candles(rows):
    """a candle = all rows with the same floor(t / 900); the rows are sorted, so they stand together"""
    q = rows['t'] // 900
    first = [0]
    for r in range(1, len(q)):
        if q[r] != q[r - 1]:
            first.append(r)
    last = [f - 1 for f in first[1:]] + [len(q) - 1]
    n = len(first)
    C = {'t': np.zeros(n, np.int64), 'o': np.zeros(n), 'h': np.zeros(n), 'l': np.zeros(n), 'c': np.zeros(n),
         'first_row': np.array(first), 'last_row': np.array(last)}
    for i in range(n):
        a, b = first[i], last[i] + 1
        C['t'][i] = int(q[a]) * 900
        C['o'][i] = rows['o'][a]
        C['h'][i] = rows['h'][a:b].max()
        C['l'][i] = rows['l'][a:b].min()
        C['c'][i] = rows['c'][b - 1]
    return C


# ---------------------------------------------------------------- 2. trading days and weeks
def trading_day(unix_seconds):
    """the date (New York) on which the trading day ENDS: 17:00 on Sunday .. 16:59 on Monday -> Monday"""
    clock = dt.datetime.fromtimestamp(int(unix_seconds), NY).replace(tzinfo=None)      # what a New York clock shows
    d = clock.date()
    if clock.hour >= 17:
        d = d + dt.timedelta(days=1)
    return d


def trading_week(day):
    """the Monday of the week: the day that starts Sunday 17:00 ends on a Monday; Monday .. Sunday (end dates) = one week"""
    return day - dt.timedelta(days=day.weekday())


def make_days(C):
    """list of the trading days that have at least one candle, in order"""
    days = []
    day_no = np.zeros(len(C['t']), np.int64)                   # number of the trading day of each candle
    for i in range(len(C['t'])):
        d = trading_day(C['t'][i])
        if not days or days[-1]['date'] != d:
            days.append({'date': d, 'week': trading_week(d), 'first': i, 'last': i})
        days[-1]['last'] = i
        day_no[i] = len(days) - 1
    for x in days:
        a, b = x['first'], x['last'] + 1
        x['open'], x['high'], x['low'], x['close'] = C['o'][a], C['h'][a:b].max(), C['l'][a:b].min(), C['c'][b - 1]
    # 4. range of a day in percent
    for j, x in enumerate(days):
        if j == 0:
            tr = x['high'] - x['low']
        else:
            before = days[j - 1]['close']
            tr = max(x['high'], before) - min(x['low'], before)
        x['pct'] = 100.0 * tr / x['close']
    # first candle of the week of each day
    for j, x in enumerate(days):
        k = j
        while k > 0 and days[k - 1]['week'] == x['week']:
            k -= 1
        x['week_first'] = days[k]['first']
    return days, day_no


# ---------------------------------------------------------------- 3. places
def place(close, high, low):
    if high == low:
        p = 0.0
    else:
        p = (close - low) / (high - low) - 0.5
    return max(-0.5, min(0.5, p))


def eight_ranges(C, days, day_no, i, D):
    """[(name, high, low)] of the 8 ranges at the close of candle i"""
    k = day_no[i]
    d = days[k]
    out = [('today so far', C['h'][d['first']:i + 1].max(), C['l'][d['first']:i + 1].min()),
           ('yesterday', D['h'][k - 1], D['l'][k - 1]),
           ('this week so far', C['h'][d['week_first']:i + 1].max(), C['l'][d['week_first']:i + 1].min())]
    for n in RANGE_DAYS:
        out.append(('last %d days' % n, D['h'][k - n:k].max(), D['l'][k - n:k].min()))
    return out


# ---------------------------------------------------------------- everything for every candle
def calculate(rows, levels=LEVELS):
    C = make_candles(rows)
    days, day_no = make_days(C)
    D = {'h': np.array([x['high'] for x in days]), 'l': np.array([x['low'] for x in days]),
         'pct': np.array([x['pct'] for x in days])}
    n = len(C['t'])
    score = np.full(n, np.nan)
    calm_value = np.full(n, np.nan)
    ratio_of_day = {}
    for i in range(n):
        k = int(day_no[i])                                     # = number of closed days before the day of candle i
        if k < 250:                                            # 5. at least 250 closed days
            continue
        if k not in ratio_of_day:                              # 4. the same for all candles of a day: closed days only
            ratio_of_day[k] = (sum(D['pct'][k - 14:k]) / 14) / (sum(D['pct'][k - 250:k]) / 250)
        calm_value[i] = ratio_of_day[k]
        score[i] = sum(place(C['c'][i], hi, lo) for _, hi, lo in eight_ranges(C, days, day_no, i, D)) / 8
    result = {'C': C, 'days': days, 'day_no': day_no, 'D': D, 'score': score, 'calm_value': calm_value, 'signals': {}}
    for T in levels:
        result['signals'][T] = find_signals(score, calm_value, T)
    return result


# ---------------------------------------------------------------- 5. + 6. conditions and signals
def find_signals(score, calm_value, T):
    signals = []                                               # (candle number, side)
    last = {1: None, -1: None}
    was = {1: False, -1: False}
    for i in range(len(score)):
        ready = not np.isnan(score[i])                         # 250 closed days exist
        calm = ready and calm_value[i] < 1
        now = {1: bool(calm and score[i] >= T), -1: bool(calm and score[i] <= -T)}
        for side in (1, -1):
            if now[side] and not was[side] and (last[side] is None or i - last[side] >= 16):
                signals.append((i, side))
                last[side] = i
        was = now
    return signals


def stop_at(C, i, side):
    a = max(0, i - 99)                                         # the last 100 candles, candle i included
    return C['l'][a:i + 1].min() if side == 1 else C['h'][a:i + 1].max()


# ---------------------------------------------------------------- 7. trade
def in_ticks(price):
    """prices are exact multiples of 0.005 $ in both files -> whole numbers, so that 'touches' is decided without rounding noise"""
    return np.round(np.asarray(price) * 200).astype(np.int64)


def trade(rows, ticks, C, i, side, most_rows):
    """one signal -> dict; r1 r2 r3 = k / -1 / None (open or no trade)"""
    x = {'i': i, 't_signal': int(C['t'][i]), 'side': side, 'stop': stop_at(C, i, side), 't_entry': None, 'entry': None,
         'risk': None, 'cost_r': None, 'r': {1: None, 2: None, 3: None}, 'end_row': {1: None, 2: None, 3: None},
         'why': 'trade', 'entry_row': None}
    e = int(C['last_row'][i]) + 1
    if e >= len(rows['t']):
        x['why'] = 'no row after the signal'
        return x
    x['entry_row'], x['t_entry'], x['entry'] = e, int(rows['t'][e]), rows['o'][e]
    entry_n, stop_n = int(ticks['o'][e]), int(in_ticks(x['stop']))
    risk_n = (entry_n - stop_n) * side                         # distance entry - stop in ticks of 0.005 $
    x['risk'] = risk_n / 200
    if not risk_n > 0:
        x['why'] = 'risk not above 0'
        return x
    x['cost_r'] = (rows['sp'][e] + 0.07) / x['risk']
    for k in (1, 2, 3):
        target_n = entry_n + side * k * risk_n
        for r in range(e, min(e + most_rows, len(rows['t']))):  # the entry row is row 1 of the most_rows rows
            if side == 1:
                stop_hit, target_hit = ticks['l'][r] <= stop_n, ticks['h'][r] >= target_n
            else:
                stop_hit, target_hit = ticks['h'][r] >= stop_n, ticks['l'][r] <= target_n
            if stop_hit:                                       # stop first when both happen in the same row
                x['r'][k], x['end_row'][k] = -1, r
                break
            if target_hit:
                x['r'][k], x['end_row'][k] = k, r
                break
    return x


def write_csv(path, trades, res):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['t_signal', 'side', 'score', 'a14_over_a250', 't_entry', 'entry', 'stop', 'r1', 'r2', 'r3', 'cost_r'])
        for x in trades:
            num = lambda v: '' if v is None else repr(round(float(v), 6))
            w.writerow([x['t_signal'], x['side'], '%.6f' % res['score'][x['i']], '%.6f' % res['calm_value'][x['i']],
                        '' if x['t_entry'] is None else x['t_entry'], num(x['entry']), num(x['stop'])]
                       + ['' if x['r'][k] is None else x['r'][k] for k in (1, 2, 3)]
                       + ['' if x['cost_r'] is None else '%.6f' % x['cost_r']])


if __name__ == '__main__':
    import pickle, time, sys
    for name in (sys.argv[1:] or FILES):
        t0 = time.time()
        rows = load(name)
        for k in rows:                                          # plain python lists would be slow; keep numpy
            rows[k].setflags(write=False)
        ticks = {k: in_ticks(rows[k]) for k in 'ohl'}
        res = calculate(rows)
        print(name, 'candles', len(res['C']['t']), 'days', len(res['days']), 'calculated in %.0f s' % (time.time() - t0), flush=True)
        res['trades'] = {}
        for T in LEVELS:
            res['trades'][T] = [trade(rows, ticks, res['C'], i, side, FILES[name]) for i, side in res['signals'][T]]
            path = FOLDER + 'out_%s_%s.csv' % (name, T)
            write_csv(path, res['trades'][T], res)
            print('  T', T, 'signals', len(res['trades'][T]), path, '%.0f s' % (time.time() - t0), flush=True)
        with open(FOLDER + 'work/a_%s.pkl' % name, 'wb') as f:
            pickle.dump(res, f)
