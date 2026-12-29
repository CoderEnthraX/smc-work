import sys
from score7 import *
D=fix();res=[]
grid=[dict(T=T,B=1,TF=TF,BC=0,AO=1,ARMB=AB) for T in('T1','T2','T3','T3b','T6','T7','T8') for TF in(0,1) for AB in(0,1)]
part,parts=(int(v) for v in sys.argv[1:3])
for o in grid[part::parts]:
    bad={};tot=0
    for k in KS:
        r=type('R',(),{})();r.__dict__.update(D[k][0]);z,tr=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,**o);tot+=len(tr);b=judge(k,z[:-1] if k in('1W','1M','3M') else z)
        if b:bad[k]=b
    res.append((len(bad),o,bad,tot))
pickle.dump(res,open('score9_%d.pkl'%part,'wb'))
