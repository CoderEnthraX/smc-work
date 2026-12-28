import sys; sys.path.insert(0,'/home/user/smc-work/tools/mm_signals/tests'); sys.path.insert(0,'/home/user/smc-work/tools/mm_signals')
import numpy as np,types
from lib import *; from ref import ref
bad=0
for nm in('NEW','OLD'):
    for sec,a,b in((60,100000,130000),(300,50000,75000),(900,20000,50000),(1800,5000,30000),(3600,0,20000),(14400,0,8000)):
        B=tf(nm,sec);s=slice(a,b);d=types.SimpleNamespace(Tl=B['t'][s],Ol=B['o'][s],Hl=B['h'][s],Ll=B['l'][s],Cl=B['c'][s])
        mn,mj,R=ref(d);log=mn[1]
        at=wma(trange(B['h'][s],B['l'][s],B['c'][s]),14);av=wma(B['c'][s],14)
        A=zig(B['h'][s],B['l'][s],B['c'][s],rmax(B['h'][s],100),rmin(B['l'][s],100),av,at,1.0,99,1e-6)
        new=[(x[2][0],x[2][1],x[2][2]) for x in log if x[0]=='new'];mine=[(int(r[0]),int(r[1]),int(r[2])) for r in A]
        dl=sorted(x[1] for x in log if x[0]=='del');dm=sorted(int(r[5]) for r in A if r[5]>=0)
        ok=new==mine and dl==dm;bad+=not ok;print(nm,sec,len(new),len(mine),'same' if ok else 'DIFFERENT')
print('different runs',bad)
