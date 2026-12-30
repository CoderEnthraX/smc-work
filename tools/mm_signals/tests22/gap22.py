# made-up price jumps between candles (about 22 pips, 35% of the candles): own Pine against the separate rules
import sys
from own22 import *
k,m,sd=[('5m',4000,1),('15m',4000,2),('1h',1500,3),('3m',4000,4)][int(sys.argv[1])];d=eur(k,m);g=np.random.default_rng(sd);n=len(d.Tl)
j=np.where(g.random(n)<.35,g.normal(0,.0022,n),0);o=np.round(np.array(d.Ol)+j,5);h=np.maximum(d.Hl,o);l=np.minimum(d.Ll,o)
q=Data(d.cs,d.Tl,o,h,l,d.Cl);print(test(k,q,'gaps',sym='eur')[0])
