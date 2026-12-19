#!/usr/bin/env python3
"""Build SMC_OrderFlow_by_EnthraX_v1.0.txt from OrderFlow Signals v1.0 / v1.1 blocks + the new parts."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
R = '/home/user/smc-work/'
V0 = open(R + 'OrderFlow_Signals_by_EnthraX_v1.0.txt').read().split('\n')
V1 = open(R + 'OrderFlow_Signals_by_EnthraX_v1.1.txt').read().split('\n')
SCMIN = int(os.environ.get('SCMIN', '15'))


def L0(a, b):
    return V0[a - 1:b]


def find(lines, start, pred_start, pred_end):
    i = next(k for k in range(start, len(lines)) if pred_start(lines[k]))
    j = next(k for k in range(i, len(lines)) if pred_end(lines[k]))
    return i, j


def part(name):
    return open(os.path.join(D, name)).read().rstrip('\n').split('\n')


def sub1(lines, old, new):
    hits = [k for k, s in enumerate(lines) if old in s]
    assert len(hits) == 1, (old, hits)
    lines[hits[0]] = lines[hits[0]].replace(old, new)


out = []
out += [
    '//@version=6',
    '// SMC OrderFlow by EnthraX - v1.0 (Dec 2026): the SMC structure engine of \'SMC Structure + Fractal FVG + OB by EnthraX\' '
    '(main / internal / inner BOS / CHOCH, pullback rule 3 fixed ON, nothing drawn) + its Fractal FVG / OB zones (chart + HTF) '
    'and liquidity sweeps as supply / demand points + the order flow of OrderFlow Signals v1.0 (A, E-G, H, I, J, K). '
    'Signals: CONT (with the leg after a pullback), PB (the pullback trade, only at a supply / demand point), HTF PB (the chart '
    'turns back with the HTF at an HTF zone); grade A / B; entry / stop / TP1-TP4 box, table, alerts.',
    'indicator("SMC OrderFlow by EnthraX v1.0", "SMC OF", overlay = true, max_labels_count = 500, max_lines_count = 500, '
    'max_boxes_count = 500, dynamic_requests = true)',
    '',
    '// =====================================================================',
    '// SETTINGS (the SMC structure itself is fixed at the SMC file\'s defaults)',
    '// =====================================================================',
]
out += part('p_set.pine')
out.append('')

# A + E22 .. G36 settings
st = L0(8, 118)
st = [s for s in st if not s.startswith('pnMod')]
sub1(st, ' For now on ANY candle (zones come in part C).', ' On any candle.')
sub1(st, ' For now on ANY candle.', ' On any candle.')
out += st

# H37 kill zones: New York clock, both IST times
out += [
    'g37 = "H37. Kill zones (New York clock)"',
    'kzOn   = input.bool(false, "Signals only inside the ticked kill zones", group = g37, tooltip = "New York times, so they '
    'follow US summer / winter time by themselves (now: winter). IST in the names: winter / summer.")',
    'kzA    = input.bool(false, "Asia 20:00-24:00 NY (IST 06:30-10:30 winter, 05:30-09:30 summer)", group = g37)',
    'kzL    = input.bool(true, "London 02:00-05:00 NY (IST 12:30-15:30 winter, 11:30-14:30 summer)", group = g37)',
    'kzN    = input.bool(true, "New York 07:00-10:00 NY (IST 17:30-20:30 winter, 16:30-19:30 summer)", group = g37)',
    'kzC    = input.bool(false, "London close 10:00-12:00 NY (IST 20:30-22:30 winter, 19:30-21:30 summer)", group = g37)',
    'kzDraw = input.bool(false, "Shade the ticked kill zones on the price chart", group = g37)',
    '',
]
out += L0(127, 154)

si = L0(155, 163)
sub1(si, 'scMin  = input.int(5, "Minimum points for a signal", minval = 1, maxval = 100, group = gI, tooltip = "Example: absorption 2 + delta flip 1 + RSI divergence 1 + HTF bias 1 = 5 -> BUY.")',
     'scMin  = input.int(%d, "Minimum points for a signal (order flow + SMC context)", minval = 1, maxval = 100, group = gI, tooltip = '
     '"Example: CONT 2 + deep 2 + HTF trend agrees 2 + chart order block 2 + HTF zone 3 = 11 SMC points, absorption 2 + delta flip 1 + '
     'strong delta 1 = 4 order flow points -> 15 -> CONT BUY A. A signal also needs an SMC setup (S2) and the order flow trigger (S2). '
     'Gold test 2021-26, all hours, trigger 4: 1m about 14 signals a day (16 -> 10, 18 -> 4), 5m about 2 (13 -> 3), 15m about 0.4 (12 -> 1).")' % SCMIN)
sub1(si, 'scStr  = input.bool(true, "Show strength (BUY 6/14)", group = gI, tooltip = "6 = points now, 14 = the most possible with the switched-on conditions.")',
     'scStr  = input.bool(true, "Show strength (CONT BUY A (M) 15/38)", group = gI, tooltip = "15 = points now, 38 = the most possible with the switched-on items.")')
out += si
out += L0(164, 170)
out += L0(171, 185)
sk = L0(186, 208)
sub1(sk, 'tooltip = "The table sits in this indicator\'s pane (TradingView cannot move a table to the price chart). Make the pane taller if rows are cut.")',
     'tooltip = "On the price chart: data, the HTF trend and pullback, the legs of the ticked structures with their pullback %, the last candle\'s delta, the CVD, the last signal and the points of each side now.")')
sub1(sk, 'tooltip = "Hover a label: entry, stop, targets and every condition that fired with its points.")',
     'tooltip = "Hover a label: entry, stop, targets, the SMC context and the order flow conditions with their points. Grade A = big label, B = small, lighter label.")')
# labels: the box rings can hold 50 x 6 (SL + 4 TPs + the PB line) = 300 labels -> at most 200 signal labels (500 in all)
sub1(sk, 'lbKeep = input.int(200, "Keep the last N labels", minval = 1, maxval = 250, group = gK)',
     'lbKeep = input.int(200, "Keep the last N labels", minval = 1, maxval = 200, group = gK)')
out += sk
out.append('')

# A. data engine (keeps int cs)
a0 = L0(209, 255)
out += a0
out.append('')
# the SMC engine (cs already declared)
eng = part('p_engine.pine')
eng = [s for s in eng if s != 'int cs = timeframe.in_seconds()']
out += eng
out.append('')

# shared values with the v1.1 CVD reset (New York day / week)
sh = L0(256, 283)
i = next(k for k, s in enumerate(sh) if s.startswith('int dKey'))
assert sh[i + 1].startswith('bool cvRst')
sh[i:i + 2] = V1[376:381]
out += sh

# E / F / G conditions + I42 (htf = the pair)
efg = L0(284, 467)
sub1(efg, 'string htf = hbTf == "" ? (cs <= 60 ? "15" : cs <= 300 ? "60" : cs <= 900 ? "240" : cs <= 3600 ? "D" : cs <= 14400 ? "W" : "M") : hbTf',
     'string htf = hbTf == "" ? HTF : hbTf')
out += efg
out.append('')

# H filters (v1.1)
h0 = next(k for k, s in enumerate(V1) if s == '// H. FILTERS') - 1
h1 = next(k for k, s in enumerate(V1) if s.startswith('bool fOk'))
out += V1[h0:h1 + 1]
out.append('')

out += part('p_sig.pine')
out.append('')
out += part('p_tail.pine')

txt = '\n'.join(out).rstrip('\n') + '\n'
dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'SMC_OrderFlow_by_EnthraX_v1.0.txt')
open(dst, 'w').write(txt)
print(dst, len(out), 'lines')
