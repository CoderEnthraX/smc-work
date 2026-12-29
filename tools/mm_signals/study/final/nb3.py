"""neighbours of the final rule on gold 15m: length of the year move, noise window, borders, calm border, place border. usage nb3.py PERIOD"""
from yr15 import *
lb=sys.argv[1].replace('_',' ');nm,a,b=PER[lb]
def go(tag,th=.37,calm=1.,n=250,m=60,q=.8,st=('low',100,0.),cool=16):
    T=walk_(nm,sig_(nm,'raw.5',RN,th,calm,1,cool),st);g=(T['t']>=u(a))&(T['t']<u(b))&(year_(nm,900,n,m)[T['i']]*T['d']>=q);print('%-12s %-26s'%(lb,tag),txt(T,g),flush=True)
go('final dot');go('final star',.42,q=1.25)
for n in(120,180,200,220,300): go(f'year move over {n} days',n=n)
for m in(20,120,250): go(f'noise of {m} days',m=m)
for q in(.6,1.,1.2): go(f'year move >= {q}',q=q)
for c in(.9,.95,1.05,1.1,1.2): go(f'calm < {c}',calm=c)
for th in(.31,.34,.39,.45): go(f'place >= {th}',th)
for st in(('low',50,0.),('low',200,0.),('atr',6.),('atr',10.)): go(f'stop {st}',st=st)
