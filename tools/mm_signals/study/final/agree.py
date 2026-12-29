"""does the agreement of 60 / 120 / 250 days help inside the state? 57 other markets, then gold daily"""
from sells import cell,M,G,sg,ER
import numpy as np
def base(F): d=sg(F['m250']);return d,(np.abs(F['m250'])>=.8)&(F['u_v14_250']<0)&(F['p20']*d>=.1)
def mk(ks,want=True):
    def f(F):
        d,k=base(F);a=np.all([sg(F[f'm{q}'])==d for q in ks],0);return d,k&(a if want else ~a)
    return f
def mk1(ks,want=True):
    def f(F):
        d=sg(F['m250']);a=np.all([sg(F[f'm{q}'])==d for q in ks],0);return d,(d!=0)&(a if want else ~a)
    return f
for who,ms in(('others',M),('gold',[G])):
    for lb,f in(('STATE',base),('STATE + 60 + 120 agree',mk((60,120))),('STATE, 60 / 120 not agree',mk((60,120),False)),('STATE + 60 agree',mk((60,))),('STATE + 120 agree',mk((120,))),('STATE + 40 + 60 + 120 agree',mk((40,60,120))),('any day, 60 agree',mk1((60,))),('any day, 60 not agree',mk1((60,),False)),('any day, 120 agree',mk1((120,))),('any day, 120 not agree',mk1((120,),False)),('any day, 40+60+120 agree',mk1((40,60,120))),('any day, 20+60+120 agree',mk1((20,60,120)))):
        print('%-7s %-30s'%(who,lb),' '.join('| %2dd %6d %+.3f (%+.1f)'%(h,*cell(f,h,ms)) for h in(1,5,10)),'| 5d eras',' '.join('%+.3f'%cell(f,5,ms,0,e)[1] for e in ER),flush=True)
