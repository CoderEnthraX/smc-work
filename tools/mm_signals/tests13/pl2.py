import sys,mmrun
from c13 import *
P={'a':('major 361','ta.highest(high, iMaj)','ta.highest(high, iMaj + 1)'),'b':('SL after TP running','            mt.st := sH ? 3 : tH ? 2 : 1\n        else if','            mt.st := tH ? 2 : sH ? 3 : 1\n        else if'),'c':('star missing','and not zJ.ok\n        dLb','and false\n        dLb')}
nm,x,y=P[sys.argv[1]];mmrun.EXTRA[:]=[(x,y)];print('PLANTED',nm)
for k in('4h','1D','1h','15m'):test(k,mk(k,9000),'long')
