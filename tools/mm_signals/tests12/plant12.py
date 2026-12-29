import sys,mmrun
from c12 import *
PL=[('minor 121','ta.highest(high, iMin)','ta.highest(high, iMin + 1)'),('major 361','ta.highest(high, iMaj)','ta.highest(high, iMaj + 1)'),('no signal on swing candle','bool gN = f_go(zN)','bool gN = eN == 0 and f_go(zN)'),
('major same','bool gJ = f_go(zJ)','bool gJ = eJ == 0 and f_go(zJ)'),('step 1.9 atr','atS * 2,','atS * 1.9,'),('no zone cancel','0.125 : wL','0.0 : wL'),('fill with target','mt.en) <= 0 and not tH','mt.en) <= 0'),
('old breakout counts','and wt.d * (clP - lv) <= 0',''),('sl after tp','sH ? 3 : tH ? 2 : 1\n','tH ? 2 : sH ? 3 : 1\n'),('range one candle','q.first().t < wS','q.first().t <= wS'),('waiting stays after removal','            if mt.st == 0\n                mt := na\n','            if mt.st == 0\n                mt := mt\n'),('TP not checked','if nw.d * (nw.tp - nw.en) > 0','if true')]
p=int(sys.argv[1])
D=C.gold(300,'2024-11-01',9000);D2=C.gold(60,'2026-03-02',9000);D3=C.gold(900,'2022-03-01',9000)
for j in range(p,len(PL),4):
    nm,a,b=PL[j];mmrun.EXTRA[:]=[(a,b)];print('PLANTED',nm)
    for k,d in(('5m',D),('1m',D2),('15m',D3)):CS[k]=d.cs;test(k,d,'  ',tick=.01)
