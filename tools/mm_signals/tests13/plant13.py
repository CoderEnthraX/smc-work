import sys,mmrun
from c13 import *
PL=[('minor 121','ta.highest(high, iMin)','ta.highest(high, iMin + 1)'),('major 361','ta.highest(high, iMaj)','ta.highest(high, iMaj + 1)'),('step 1.9 atr','atS * 2,','atS * 1.9,'),('no cancel','iCan and mt.ck and tH','false'),
('cancel always','iCan and mt.ck and tH','tH'),('two orders per swing','dnJ := true','dnJ := false'),('swing candle too','z.b < bar_index and','true and'),('old break counts','d * (v - clP) > 0 and',''),
('beyond swing not asked',' and d * (v - z.p) > 0 ? v',' ? v'),('TP frozen','mt.tp := f_tp(mt.d, wH, wL) ','mt.tp := mt.tp '),('SL after TP','mt.st := sH ? 3 : tH ? 2 : 1\n        else','mt.st := tH ? 2 : sH ? 3 : 1\n        else'),('range one candle','q.first().t < s\n','q.first().t <= s\n'),
('old order stays','cancelled: new Major swing"\n                mt := na','cancelled: new Major swing"\n                mt := mt'),('month window 1h','tfS <= 3600 ? timestamp','tfS <= 1800 ? timestamp')]
p=int(sys.argv[1])
D=C.gold(300,'2024-11-01',9000);D2=C.gold(60,'2026-03-02',9000);D3=C.gold(900,'2022-03-01',9000);D4=C.gold(3600,'2023-01-03',5000)
for j in range(p,len(PL),4):
    nm,a,b=PL[j];mmrun.EXTRA[:]=[(a,b)];print('PLANTED',nm)
    for k,d in(('5m',D),('1m',D2),('15m',D3),('1h',D4)):CS[k]=d.cs;test(k,d,'  ',tick=.01)
