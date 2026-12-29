"""
Program A3 = RULE3.md (sections 8 - 11) on top of my own program A (sections 1 - 4 and 7 of RULE2.md), written as directly as possible.
Every value of candle i is worked out again from the candle list and the list of closed days.
"""
import csv, math, pickle, sys, time
import numpy as np
import rule_a as A

STAR_MOVE, STAR_SCORE = 0.8, 0.37


# ---------------------------------------------------------------- 8. three moves
def three_moves(close_i, day_close, k):
    """close_i = close of candle i; day_close = closes of all trading days; k = number of closed days before the day of candle i"""
    L = lambda n: math.log(day_close[k - n])                    # n-th last closed day: n = 1 is the day just before (index k - 1)
    S = 1.2533 * (sum(abs(L(m) - L(m + 1)) for m in range(1, 61)) / 60)
    return tuple((math.log(close_i) - L(n)) / (S * math.sqrt(n)) for n in (60, 120, 250))


# ---------------------------------------------------------------- 9. trigger, in whole ticks of 0.005 $
def trigger_parts(T, i):
    a = max(0, i - 49)                                          # the last 50 candles, candle i included
    hi, lo = int(T['h'][a:i + 1].max()), int(T['l'][a:i + 1].min())
    return int(T['c'][i]) - lo, hi - lo                         # (close - L50, H50 - L50)


def calculate3(rows):
    R = A.calculate(rows, levels=())                            # candles, days, score, calm value (sections 1 - 4)
    C, days, day_no = R['C'], R['days'], R['day_no']
    n = len(C['t'])
    T = {q: A.in_ticks(C[q]) for q in 'hlc'}
    day_close = [float(x['close']) for x in days]
    mv = np.full((n, 3), np.nan)
    pos = np.full(n, np.nan)
    up, down = np.zeros(n, bool), np.zeros(n, bool)
    high, low = np.zeros(n, bool), np.zeros(n, bool)            # POS >= 0.4 / POS <= -0.4, decided in whole numbers
    high_f, low_f = np.zeros(n, bool), np.zeros(n, bool)        # the same with plain decimal (float) arithmetic
    for i in range(n):
        k = int(day_no[i])
        if k < 250:                                             # neither UP nor DOWN
            continue
        m = three_moves(float(C['c'][i]), day_close, k)
        mv[i] = m
        up[i], down[i] = m[0] > 0 and m[1] > 0 and m[2] > 0, m[0] < 0 and m[1] < 0 and m[2] < 0
        part, width = trigger_parts(T, i)
        if width == 0:
            pos[i] = 0.0
        else:
            pos[i] = part / width - 0.5
            high[i], low[i] = 10 * part >= 9 * width, 10 * part <= width      # part / width >= 0.9 , <= 0.1
        a = max(0, i - 49)
        h50, l50 = C['h'][a:i + 1].max(), C['l'][a:i + 1].min()
        pf = 0.0 if h50 == l50 else (C['c'][i] - l50) / (h50 - l50) - 0.5
        high_f[i], low_f[i] = pf >= 0.4, pf <= -0.4
    R.update(moves=mv, pos=pos, up=up, down=down)
    R['signals3'] = signals3(up & high, down & low)
    R['signals3_float'] = signals3(up & high_f, down & low_f)
    R['conditions'] = dict(buy=up & high, sell=down & low, buy_float=up & high_f, sell_float=down & low_f)
    return R


# ---------------------------------------------------------------- 10. signals
def signals3(buy, sell):
    out, last, was = [], {1: None, -1: None}, {1: False, -1: False}
    for i in range(len(buy)):
        now = {1: bool(buy[i]), -1: bool(sell[i])}
        for side in (1, -1):
            if now[side] and not was[side] and (last[side] is None or i - last[side] >= 16):
                out.append((i, side))
                last[side] = i
        was = now
    return out


def star(R, i, side):
    big = abs(R['moves'][i][2]) >= STAR_MOVE
    calm = R['calm_value'][i] < 1
    good = R['score'][i] >= STAR_SCORE if side == 1 else R['score'][i] <= -STAR_SCORE
    return int(big and calm and good)


HEAD = ['t_signal', 'side', 'star', 'move60', 'move120', 'move250', 'pos50', 'score', 'a14_over_a250', 't_entry', 'entry', 'stop', 'r1', 'r2', 'r3', 'cost_r']


def write3(path, R, trades):
    num = lambda v: '' if v is None else repr(round(float(v), 6))
    f6 = lambda v: '%.6f' % v
    with open(path, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(HEAD)
        for x in trades:
            i = x['i']
            w.writerow([x['t_signal'], x['side'], star(R, i, x['side'])] + [f6(v) for v in R['moves'][i]] + [f6(R['pos'][i]), f6(R['score'][i]), f6(R['calm_value'][i])]
                       + ['' if x['t_entry'] is None else x['t_entry'], num(x['entry']), num(x['stop'])]
                       + ['' if x['r'][k] is None else x['r'][k] for k in (1, 2, 3)] + ['' if x['cost_r'] is None else f6(x['cost_r'])])


if __name__ == '__main__':
    for name in (sys.argv[1:] or A.FILES):
        t0 = time.time()
        rows = A.load(name); ticks = {k: A.in_ticks(rows[k]) for k in 'ohl'}
        R = calculate3(rows)
        print(name, 'candles', len(R['C']['t']), 'days', len(R['days']), 'calculated %.0f s' % (time.time() - t0), flush=True)
        for key, path in (('signals3', A.FOLDER + 'out3_%s.csv' % name), ('signals3_float', A.FOLDER + 'work/out3_plainfloat_%s.csv' % name)):
            tr = [A.trade(rows, ticks, R['C'], i, s, A.FILES[name]) for i, s in R[key]]
            R['trades_' + key] = tr
            write3(path, R, tr)
            print('  ', key, 'signals', len(tr), 'stars', sum(star(R, x['i'], x['side']) for x in tr), 'buys', sum(x['side'] == 1 for x in tr), path, '%.0f s' % (time.time() - t0), flush=True)
        pickle.dump(R, open(A.FOLDER + 'work/a3_%s.pkl' % name, 'wb'))
