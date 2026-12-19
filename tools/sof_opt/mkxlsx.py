# mkxlsx.py - Excel report of the SMC OrderFlow study from research_<cs>.pkl / atr_<cs>.pkl (whatever exists)
import pickle, os, sys, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
TF = [(60, '1m'), (300, '5m'), (900, '15m'), (3600, '1h'), (14400, '4h'), (86400, '1D'), (604800, '1W'), (2592000, '1M')]
R = {cs: pickle.load(open('research_%d.pkl' % cs, 'rb')) for cs, _ in TF if os.path.exists('research_%d.pkl' % cs)}
A = {cs: pickle.load(open('atr_%d.pkl' % cs, 'rb')) for cs, _ in TF if os.path.exists('atr_%d.pkl' % cs)}
NAME = dict(TF)
wb = Workbook(); B = Font(bold=True); H = PatternFill('solid', fgColor='DDEBF7')
G = PatternFill('solid', fgColor='C6EFCE'); RD = PatternFill('solid', fgColor='FFC7CE'); WR = Alignment(wrap_text=True, vertical='top')
def sheet(title, header, rows, widths=None):
    ws = wb.create_sheet(title); ws.append(header)
    for c in ws[1]: c.font = B; c.fill = H; c.alignment = WR
    for r in rows: ws.append(list(r))
    for i, w in enumerate(widths or [18] * len(header)): ws.column_dimensions[get_column_letter(i + 1)].width = w
    ws.freeze_panes = 'A2'
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if c.value in ('USEFUL',): c.fill = G
            if c.value in ('HARMFUL',): c.fill = RD
            if isinstance(c.value, float): c.number_format = '+0.000;-0.000'
    return ws
# 1 README
ws = wb.active; ws.title = 'READ ME'
txt = """SMC OrderFlow by EnthraX v1.0 - SETTINGS STUDY (gold XAUUSD, FxPro 1-minute data 4 Jan 2021 - 2 Oct 2026)
HOW IT WAS TESTED
- The indicator's OWN Pine code was run in Python on real gold candles; every possible signal and every score part was recorded.
- Each signal = one trade: entry at the signal candle close, stop beyond the signal candle + buffer (or an ATR stop, see the ATR sheets),
  target = R x the stop distance. The result is walked minute by minute on 1-minute candles (stop first when both are hit in one minute).
  No trade is cut early except after 300 chart candles (then valued at the price).
- Costs: the real FxPro spread at entry + 0.14 USD per oz commission (about 13 per lot per side). Results are in R (1R = the stop distance) AFTER costs.
- Two halves: 2021-23 = used to CHOOSE settings. 2024-26 = used only to CHECK them (unseen data). A setting is trusted only if it holds in BOTH.
WORDS
- avg R = average result per trade in R. +0.10R with $50 risk = +$5 a trade on average. Break-even = 0.
- win % = trades that closed in profit.  lift = avg R of signals WITH the item minus avg R WITHOUT it.
- USEFUL = lift above +0.01R in BOTH halves.  HARMFUL = below -0.01R in BOTH halves.  Otherwise 'no clear effect' (it changed sign = luck).
- 'every setup (loose)' = minimum score 0, trigger 0, no repeat filter = every candidate the indicator sees (shows the raw quality).
- 'best points' = every item switched ON, then its points 0..6, the minimum total score, the order-flow trigger and the window were tuned
  one by one (2 rounds) to the best t-value on 2021-23 only; then 2024-26 shows if it really works.
- Most possible total = the biggest score a signal could get with those points (useful to set the minimum score as a %).
MAIN CONCLUSIONS (honest)
1. No setting gives a PROVEN edge. Tuned settings look very good on 2021-23 and fall to about 0R on 2024-26 (overfitting).
2. With every setup taken, the signals are about -0.03..-0.09R after costs on every timeframe = the raw idea is break-even before costs.
3. Daily / weekly / monthly: almost no signals at the defaults (1D 1 signal, 1W / 1M 0) - too few to judge anything.
4. 1h is the best-supported chart: defaults 173 signals (~30 a year), about +0.03R; with a 0.5 ATR stop from the entry and 2R
   +0.13R (2021-23) and +0.24R (2024-26) - still a small sample (95% range includes 0).
5. Items useful in both halves on most charts: HTF bias, divergences (delta / MFI / RSI), chart FVG point, strong leg, CONT type,
   main tier. Harmful in both: inner tier, PB type, HTF PB type (1h), equal highs/lows point (1h), deep point (1h), chart OB point (1h).
6. 1m: not finished (recordings need ~1 hour each and were lost to the session limit) - see tools/sof_opt/README.md.
7. Never trade real money on these numbers alone: demo first. No promise of profit.
SHEETS: Summary / Items (usefulness) / SMC parts / Best points / Best min score / ATR stop (one per chart) / ATR best."""
for line in txt.split('\n'): ws.append([line])
ws.column_dimensions['A'].width = 160; ws['A1'].font = Font(bold=True, size=13)
# 2 Summary
rows = []
for cs in R:
    for b in R[cs]['best']:
        d = b['desc']
        rows.append([NAME[cs], b['R'], b['bf'], round(b['t'], 2), b['P']['scMin'], b['P']['ofMin'], b['P']['scWin'], b['mx'], d])
sheet('Summary - tuned', ['Chart', 'Target R', 'Stop buffer $', 't on 2021-23', 'Min total score', 'Order-flow trigger', 'Item window (candles)',
      'Most possible total', 'Result (2021-23 chosen | 2024-26 check | years | signals a day)'], rows, [8, 9, 10, 10, 10, 10, 11, 10, 160])
# 3 Items usefulness
rows = []
for cs in R:
    for key, lab in (('lift_2.0_3.0', '2R buffer 3'), ('lift_3.0_3.0', '3R buffer 3'), ('lift_2.0_1.0', '2R buffer 1')):
        for n, v in R[cs].get(key, {}).items():
            rows.append([NAME[cs], lab, n, float(v[0]), float(v[1]), v[2]])
sheet('Order-flow items', ['Chart', 'Test', 'Item', 'Lift 2021-23 (R)', 'Lift 2024-26 (R)', 'Verdict'], rows, [8, 12, 24, 14, 14, 16])
rows = []
for cs in R:
    for key, lab in (('smc_2.0', '2R buffer 3'), ('smc_3.0', '3R buffer 3')):
        for n, v in R[cs].get(key, {}).items():
            rows.append([NAME[cs], lab, n, float(v[0]), float(v[1]), v[2]])
sheet('SMC parts', ['Chart', 'Test', 'Part', 'Lift 2021-23 (R)', 'Lift 2024-26 (R)', 'Verdict'], rows, [8, 12, 24, 14, 14, 16])
# 4 Verdict matrix item x chart
items = []
for cs in R:
    for key in ('lift_2.0_3.0', 'smc_2.0'):
        for n in R[cs].get(key, {}):
            if n not in items: items.append(n)
def verd(cs, n):
    vs = [R[cs][k][n][2] for k in ('lift_2.0_3.0', 'lift_3.0_3.0', 'lift_2.0_1.0', 'smc_2.0', 'smc_3.0') if n in R[cs].get(k, {})]
    if not vs: return 'too rare'
    u, h = vs.count('USEFUL'), vs.count('HARMFUL')
    return 'USEFUL' if u > len(vs) / 2 else 'HARMFUL' if h > len(vs) / 2 else 'mixed (%dU/%dH of %d)' % (u, h, len(vs))
sheet('Useful-useless map', ['Item'] + [NAME[c] for c in R], [[n] + [verd(c, n) for c in R] for n in items], [26] + [20] * len(R))
# 5 best points per item
rows = []
for cs in R:
    for b in R[cs]['best']:
        m = re.search(r'points: (.*)', 'points: ' + ', '.join([]))
    pass
import research_names as RN  # written below
for cs in R:
    for b in R[cs]['best']:
        rows.append([NAME[cs], '%sR / buffer %s' % (b['R'], b['bf'])] + [RN.get(b['P'], it) for it in RN.ITEMS] + [b['P']['scMin'], b['P']['ofMin'], b['P']['scWin'], b['mx']])
sheet('Best points per item', ['Chart', 'Pick'] + [RN.NM[it] for it in RN.ITEMS] + ['MIN TOTAL', 'OF trigger', 'Window', 'MOST POSSIBLE'], rows,
      [8, 15] + [11] * len(RN.ITEMS) + [10, 10, 9, 10])
# 6 ATR
best = []
for cs in A:
    rows = []
    for st, res in A[cs].items():
        for (mode, k, r_), (a, b, w, n, ys) in sorted(res.items()):
            rows.append([st, 'entry -/+ k ATR' if mode == 'E' else 'candle + k ATR', k, r_, n, float(a), float(b), round(100 * w, 1)] + [round(ys.get(y, float('nan')), 3) for y in range(2021, 2027)])
        q = max(res, key=lambda q: min(res[q][0], res[q][1]))
        a, b, w, n, ys = res[q]
        best.append([NAME[cs], st, 'entry -/+ k ATR' if q[0] == 'E' else 'candle + k ATR', q[1], q[2], n, float(a), float(b), round(100 * w, 1)])
    sheet('ATR stop %s' % NAME[cs], ['Signal set', 'Stop type', 'k (x ATR14)', 'Target R', 'Trades', 'Avg R 2021-23', 'Avg R 2024-26', 'Win %'] +
          [str(y) for y in range(2021, 2027)], rows, [24, 16, 10, 9, 8, 13, 13, 8] + [8] * 6)
sheet('ATR best', ['Chart', 'Signal set', 'Stop type', 'k (x ATR14)', 'Target R', 'Trades', 'Avg R 2021-23', 'Avg R 2024-26', 'Win %'], best,
      [8, 24, 16, 10, 9, 8, 13, 13, 8])

# 7 robustness / simple / combined / swap
RB = {cs: pickle.load(open('robust_%d.pkl' % cs, 'rb')) for cs, _ in TF if os.path.exists('robust_%d.pkl' % cs)}
rows = []
for cs in RB:
    for p in RB[cs].get('picks', []):
        s_ = p['s']; nb = p['nb']
        bpos = 100.0 * sum(1 for x in nb if x[2] > 0) / max(1, len(nb)); apos = 100.0 * sum(1 for x in nb if x[1] > 0) / max(1, len(nb))
        rows.append([NAME[cs], 'tuned %sR / buffer %s' % (p['R'], p['bf']), s_['nA'], s_['a'], s_['nB'], s_['b'], s_['ciB'][0], s_['ciB'][1],
                     len(nb), round(apos), round(bpos), 'HOLDS' if s_['b'] > 0 and bpos >= 80 else 'FAILS on 2024-26' if s_['b'] <= 0 or bpos < 50 else 'weak'])
sheet('Robustness of tuned', ['Chart', 'Pick', 'Trades 21-23', 'Avg R 21-23', 'Trades 24-26', 'Avg R 24-26', '24-26 95% low', '24-26 95% high',
      'Neighbours tested', '% neighbours + 21-23', '% neighbours + 24-26', 'Verdict'], rows, [8, 20, 10, 11, 10, 11, 11, 11, 10, 12, 12, 18])
rows = []
for cs in RB:
    for p in RB[cs].get('simple', []):
        s_ = p['s']
        rows.append([NAME[cs], p['R'], p['bf'], p['scMin'], p['ofMin'], s_['nA'], s_['a'], s_['nB'], s_['b'], s_['ciB'][0], s_['ciB'][1],
                     round(100 * s_['win'], 1), round(s_['perday'], 2)] + [round(s_['years'].get(y, float('nan')), 3) for y in range(2021, 2027)])
sheet('Simple picks', ['Chart', 'Target R', 'Buffer $', 'MIN TOTAL SCORE', 'OF TRIGGER', 'Trades 21-23', 'Avg R 21-23', 'Trades 24-26', 'Avg R 24-26',
      '24-26 95% low', '24-26 95% high', 'Win %', 'Signals a day'] + [str(y) for y in range(2021, 2027)], rows, [8, 8, 8, 10, 10, 9, 10, 9, 10, 10, 10, 7, 9] + [7] * 6)
if os.path.exists('combo_rows.pkl'):
    rows = []
    for r in pickle.load(open('combo_rows.pkl', 'rb')):
        rows.append([r['name'], r['n'], r['a'], r['b'], round(r['sumR'], 1), round(r['dd'], 1), str(r['parts'])] +
                    ['%d tr %+.1fR' % r['years'][y] if y in r['years'] else '' for y in range(2021, 2027)])
    sheet('Combined charts', ['Portfolio (1 trade = 1R risk)', 'Trades', 'Avg R 21-23', 'Avg R 24-26', 'Total R 2021-26', 'Worst drop R', 'Trades per chart'] +
          [str(y) for y in range(2021, 2027)], rows, [36, 8, 11, 11, 12, 11, 40] + [14] * 6)
if os.path.exists('swap.pkl'):
    rows = [[k, v['n'], round(v['days_med'], 2), round(v['days_mean'], 2), v['swapR'], v['a0'], v['a'], v['b0'], v['b']] for k, v in pickle.load(open('swap.pkl', 'rb')).items()]
    sheet('Swap estimate', ['Chart (simple 2R)', 'Trades', 'Days held median', 'Days held average', 'Swap cost R / trade', 'Avg R 21-23 before', 'after swap',
          'Avg R 24-26 before', 'after swap'], rows, [16, 8, 12, 12, 14, 14, 11, 14, 11])
if os.path.exists('final.txt'):
    ws2 = wb.create_sheet('FINAL ANSWER', 1)
    for line in open('final.txt').read().split('\n'): ws2.append([line])
    ws2.column_dimensions['A'].width = 160; ws2['A1'].font = Font(bold=True, size=13)
out = sys.argv[1] if len(sys.argv) > 1 else 'SMC_OrderFlow_Settings_Study.xlsx'
wb.save(out); print('saved', out, 'charts', [NAME[c] for c in R], 'atr', [NAME[c] for c in A])
