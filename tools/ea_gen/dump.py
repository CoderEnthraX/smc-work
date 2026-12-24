# test data of each reference run for the C++ build: bars, smaller candles, settings
import sys; W,N=map(int,sys.argv[1:3]); sys.argv=['x']; sys.path[:0]=['../v25']
import os; here=os.getcwd(); os.chdir('../v25')
import ind25 as I
from ind25 import *
import pickle,glob,numpy as np
os.chdir(here); os.makedirs('dat',exist_ok=True)
for j,f in enumerate(sorted(glob.glob('../v25/ref/*.pkl'))):
    if j%N!=W: continue
    o='dat/'+os.path.basename(f)[:-4]
    if os.path.exists(o+'.set'): continue
    r=pickle.load(open(f,'rb')); RUN.LIMIT['n']=r['ib']
    env,d,br=RUN.make(r['cs'],r['date'],r['n'],r['ovr'],src='../v25/new25.txt'); n=r['n']; env.data=d; env.g['tpOn']=r['ovr'].get('tpOn',False)
    assert int(d.Tl[0])==r['t0']
    cs=r['cs']; g=None
    kc={60:0,300:1,900:2,3600:3,14400:4,86400:5,604800:6}[cs]; ov=r['ovr']; lt=ov.get('iLegTf','Chart')
    kG=(kc+2 if kc<=3 else kc) if ov.get('dStudy') else {'Chart':kc,'5m':1,'15m':2,'1h':3,'4h':4,'1D':5,'1W':6}[lt]
    kB=0 if kG<=2 else kG-2; nL=max(0,kc-kB); LN=np.zeros(n,np.int32); LT=[[] for _ in range(6)]
    if nL>0:
        tf=['1','5','15','60','240'][kB]
        for i in range(n):
            env.i=i; q=env.g['request'].sltf('',tf,[0,0,0,0,0,0 if ov.get('tpOn') else 0],calc_bars_count=200000); LN[i]=len(q[0])
            for a,b in zip(LT,q): a+=list(b)
            assert len(q)==6,len(q)
    tc=[env.cbar_close(i)*1000 for i in range(n)]
    B=[[x*1000 for x in d.Tl[:n]],tc,d.Ol[:n],d.Hl[:n],d.Ll[:n],d.Cl[:n],d.Vl[:n]]
    with open(o+'.bin','wb') as w:
        np.array([n,cs,len(LT[0]),0],np.int64).tofile(w)
        for b in B: np.array(b,np.float64).tofile(w)
        LN.tofile(w)
        for b in LT: np.array(b,np.float64).tofile(w)
    open(o+'.set','w').write('\n'.join('%s %s'%(k,v) for k,v in ov.items() if v!='')+'\n')
print('END')
