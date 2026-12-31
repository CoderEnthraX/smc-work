# numba structure = the SMC file's own Pine (main engine), bar by bar
import sys;S='/tmp/claude-0/s/626716654269/scratchpad/';sys.path[:0]=[S+'opt2',S+'st31'];import numpy as np,b as B,steng as T
from multiprocessing import Pool
def one(j):
    cs,n0,n=j;d=B.Data(cs,n0,n);e=B.Env(B.Prog(S+'opt2/new.txt','NEW'),d,dict(i_m_fvg=False,i_m_vob=False,i_m_htf=False,tblMaster=False,armShow=False,inOn=False,nnOn=False),False,True)
    o,h,l,c=(np.array(getattr(d,k),float) for k in 'OHLC');R=T.structure(o,h,l,c);bad=0;ev=0;st=0;f=lambda x:float('nan') if x is None else x.price
    q=lambda a,b:(a!=a and b!=b) or abs(a-b)<1e-9
    for i in range(n):
        e.step(i,10**9);g=e.g;v=2 if g['evChoUp'] else 1 if g['evBosUp'] else -2 if g['evChoDn'] else -1 if g['evBosDn'] else 0
        ok=g['trendDir']==R[0][i] and v==R[1][i] and q(f(g['ceilS']),R[2][i]) and q(f(g['florS']),R[3][i]) and q(g['mRunHi'],R[4][i]) and q(g['mRunLo'],R[5][i]);ev+=v!=0
        if not ok:
            bad+=1
            if bad==1:print('first',i,g['trendDir'],v,f(g['ceilS']),f(g['florS']),g['mRunHi'],g['mRunLo'],[x[i] for x in R])
    s=sum(1 for a in e.reg.objs['label'] if a.d.get('text')=='💪');return j,'events',ev,'bad',bad,'strong',s,int((R[6]!=0).sum())
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap_unordered(one,[(60,200000,6000),(300,100000,6000),(900,20000,6000),(3600,3000,6000)]):print(r,flush=True)
