# engine against the bar-by-bar copy of the file's f_zz / f_go (teach/sig.py) on gold 15m 2021-26
import sys,os;os.chdir('/tmp/claude-0/s/626716654269/scratchpad');sys.path.insert(0,'teach');from sig import *;sys.path.insert(0,'best');import eng
for N,kv,ka,x in((120,14,14,1.),(360,14,14,1.),(30,5,28,2.),(60,28,7,0.),(20,8,14,3.),(540,40,28,4.)):
    a=run(N,kv,ka,x)[0];at=eng.wma(TR,ka);d=np.diff(eng.wma(C,kv),prepend=np.nan);u=d>1e-6;v=d<-1e-6;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
    B,D,F=eng.events(H,L,eng.roll(H,N,1),eng.roll(L,N,-1));A=eng.arrows(B,D,F,H,L,C,at,x,tu,td,eng.nxt(tu),eng.nxt(td))
    p={(r[0],r[2],r[1]*(2 if r[5] else 1)) for r in a if r[0]>1500};q={(int(r[0]),int(r[1]),int(r[2])) for r in A if r[0]>1500};print(N,kv,ka,x,len(p),len(q),'different',len(p^q))
