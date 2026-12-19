# swap.py - swap estimate (long 4%/yr, short 1%/yr of price, per calendar day held) for the simple 2R picks -> swap.pkl / swap.txt
import pickle, numpy as np, search as S, datetime, os
NAME = {60: '1m', 300: '5m', 900: '15m', 3600: '1h', 14400: '4h', 86400: '1D'}; out = {}; L = []
for cs in NAME:
    if not os.path.exists('combo_%d.pkl' % cs): continue
    c = pickle.load(open('combo_%d.pkl' % cs, 'rb'))['simple 2.0R']; ev = S.Ev(cs, 'base'); r = ev.r
    I = np.searchsorted(r['T'] + cs, c['t']); en = r['C'][I]; bf = c['P']['bf']
    rk = np.maximum(abs(en - np.where(c['d'] > 0, r['L'][I] - bf, r['H'][I] + bf)), 0.01)
    days = c['held'] / 1440.0; swapR = en * np.where(c['d'] > 0, 0.04, 0.01) / 365 * days * 7 / 5 / rk
    g2 = c['g'] - swapR; A = np.array([datetime.datetime.fromtimestamp(int(t), datetime.timezone.utc).year for t in c['t']]) <= 2023
    out[NAME[cs]] = dict(n=len(g2), days_med=float(np.median(days)), days_mean=float(days.mean()), swapR=float(swapR.mean()),
                         a0=float(c['g'][A].mean()), b0=float(c['g'][~A].mean()), a=float(g2[A].mean()), b=float(g2[~A].mean()))
    L.append('%s: %s' % (NAME[cs], {k: round(v, 3) for k, v in out[NAME[cs]].items()}))
print('\n'.join(L)); open('swap.txt', 'w').write('\n'.join(L)); pickle.dump(out, open('swap.pkl', 'wb'))
