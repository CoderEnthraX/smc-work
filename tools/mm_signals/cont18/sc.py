# the 18 known picture states with the options of refp.py
import sys,os
S='/tmp/claude-0/s/626716654269/scratchpad';sys.path[:0]=[S+'/c6',S+'/fix17']
import score as Q, refp
from concurrent.futures import ProcessPoolExecutor
def one(a):
    o,kw=a;Q.R=refp
    b=dict(D30=1,AGE='swing',RX2=2,OPP=1,FO=1,PS=0,WS=0,RA=1);b.update(o)
    refp.__dict__.update(b);Q.RGC={} if not hasattr(one,'c') else one.c;one.c=Q.RGC
    bad,info=Q.score(**kw);return o,kw,len(Q.T)-len(bad),len(Q.T),bad
if __name__=='__main__':
    J=[(dict(PS=p,WS=w,RA=ra,OPP=op),{}) for p in(0,1,2) for w in(0,1,2,3) for ra in(1,0) for op in(1,0)]
    with ProcessPoolExecutor(4) as p:
        for o,kw,a,b,bad in p.map(one,J,chunksize=6):print(o,kw,a,'of',b,{k:v for k,v in bad.items()} if a>=b-3 else list(bad))
