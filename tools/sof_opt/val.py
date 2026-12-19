import sys; sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/opt')
import record as R, replay as P, numpy as np
from multiprocessing import Pool
def job(a):
    cs,date,n,ovr,pset=a
    rb=R.record(cs,date,n,ovr=ovr)            # bits run
    o=dict(R.BASE); 
    for k in list(R.BASE): o.pop(k,None)
    o2=dict(ovr); o2.update(pset.get('ovr',{}))
    rd=R.record(cs,date,n,ovr=dict(DEFS, **o2),bits=False,check=True)
    pp=P.prep(rb); Q=dict(P.DEF); Q.update(pset.get('Q',{}))
    s=P.signals(rb,pp,Q)
    got=sorted((i,d) for i,d,*_ in s)
    ref=sorted([(i,1) for i,(b,_) in enumerate(rd['sig']) if b]+[(i,-1) for i,(_,x) in enumerate(rd['sig']) if x])
    return cs,date,pset.get('name'),len(ref),len(got),got==ref
# real-run defaults: undo BASE (record() applies BASE first, then ovr)
DEFS=dict(uM=True,uI=False,uN=False,hpEarly=False,grMode='A and B',ofMin=4,scMin=15,nrOn=True,p0Pt=2,p1Pt=1,p2Pt=3,p3Pt=2,p4Pt=3,p5Pt=2,dpPt=2,haPt=2,sgPt=1,ctPt=2,pbPt=0,hpPt=3)
sets=[dict(name='default'),
      dict(name='alltiers lower',ovr={'uI':True,'uN':True,'scMin':11,'ofMin':2},Q={'uI':1,'uN':1,'scMin':11,'ofMin':2}),
      dict(name='Aonly early',ovr={'grMode':'A only','hpEarly':True,'scMin':12},Q={'aOnly':1,'hpEarly':1,'scMin':12})]
if __name__=='__main__':
    jobs=[]
    for cs,date,n in [(60,'2025-03-03',6000),(300,'2024-01-08',6000),(900,'2021-01-11',5000)]:
        for ps in sets:
            d2=dict(DEFS); d2.update(ps.get('ovr',{})); ps2=dict(ps); ps2['ovr']={}
            jobs.append((cs,date,n,{},dict(ps, ovr=ps.get('ovr',{}))))
    with Pool(4) as p:
        for r in p.imap(job,jobs): print(r)
