import sys
from score7 import *
D=fix();res=[]
grid=[dict(T=T,B=B,TF=TF,BC=BC,AO=AO) for T in('T3','T3b','T6','T7','T8') for B,TF in((1,0),(1,1)) for BC in(0,1,2) for AO in(0,1)]
part,parts=(int(v) for v in sys.argv[1:3])
for o in grid[part::parts]:
    bad={}
    for k in KS:
        r=type('R',(),{})();r.__dict__.update(D[k][0]);z,_=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,**o);b=judge(k,z[:-1] if k in('1W','1M','3M') else z)
        if b:bad[k]=b
    res.append((len(bad),o,bad))
pickle.dump(res,open('score8_%d.pkl'%part,'wb'))
