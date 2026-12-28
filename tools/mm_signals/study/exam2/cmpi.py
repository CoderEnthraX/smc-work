"""my signals and results against the independent agent's lists"""
from exam import *
import pandas as pd
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
tot=0
for f,nm,a,b in(('gold_2011_2014','OLD','2011-01-01','2015-01-01'),('gold_2021_2026','NEW','2021-01-01','2027-01-01')):
    for lo,ln in((0.,'0'),(.6,'0.6'),(1.,'1.0')):
        T=runx(900,S_(lo),{'x':(nm,u(a),u(b))})['x'];v=T['valid'];B=tf(nm,900);t=B['t'][T['i']][v];R=np.c_[[rr(T,q,False)[v] for q in(1.,2.,3.)]].T
        d=pd.read_csv(f'../indep/out_{f}_{ln}.csv');A={(int(x.candle_open),int(x.side)):x for x in d.itertuples()};M={(int(t[j]),int(T['d'][v][j])):j for j in range(len(t))}
        both=set(A)&set(M);e=r=c=0;bad=[]
        for k in both:
            j=M[k];x=A[k]
            if abs(x.entry-T['x'][v][j])>1e-6 or abs(x.stop-T['st'][v][j])>1e-6: e+=1
            q=[x.res1,x.res2,x.res3]
            for z in range(3):
                g=np.isnan(q[z]);h=np.isnan(R[j,z])
                if g!=h or (not g and q[z]!=R[j,z]): r+=1;bad.append((k,z+1,q[z],R[j,z]))
            if abs(x.cost-T['cost'][v][j])>1e-9: c+=1
        print(f,'level',ln,'mine',len(M),'agent',len(A),'same signals',len(both),'only mine',len(set(M)-set(A)),'only agent',len(set(A)-set(M)),'| entry or stop different',e,'result different',r,'cost different',c,bad[:3]);tot+=len(set(M)^set(A))+e+r+c
print('total differences',tot)
