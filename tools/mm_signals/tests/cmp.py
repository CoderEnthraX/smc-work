import sys, json, time, numpy as np
from mmrun import *; from ref import ref
def gold(cs,date,n):
    z=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz');t=z['t'].astype(np.int64);o,h,l,c=(z[k].astype(float)/100 for k in ('o','h','l','c'))
    if cs>=14400:
        ss,_,_=B.session_starts(t);key=ss+(t-ss)//cs*cs if cs<86400 else ss
    else: key=t//cs*cs
    i0=np.flatnonzero(np.r_[True,key[1:]!=key[:-1]]);i1=np.r_[i0[1:]-1,len(t)-1]
    T,O_,H,L,C=key[i0],o[i0],np.maximum.reduceat(h,i0),np.minimum.reduceat(l,i0),c[i1]
    a=int(np.searchsorted(T,int(np.datetime64(date,'s').astype(int))));s=slice(a,a+n)
    return Data(cs,T[s],O_[s],H[s],L[s],C[s])
def check(d,ov,live,tick=0.01,name=''):
    kw=dict(nmin=ov.get('iMin',100),days=ov.get('iMaj',7.0),minb=ov.get('iMajB',200),na=ov.get('iAvg',14),nt=ov.get('iAtr',14),f=ov.get('iBo',1.0),bo=ov.get('iBoOn',True),tol=tick*1e-4)
    mn,mj,R=ref(d,**kw); env=make(d,ov,live=live,tick=tick,vis=(d.TMl[-min(200,len(d.TMl))],d.TMl[-1])); g=env.g
    ev={'n':0,'mx':{'line':0,'label':0,'box':0},'auto':0,'bad':0}
    # event log of the Pine run: compare the lists after every candle
    nlog=[x for x in mn[1]]; exp=[];k=[0]; expJ=[]; kj=[0]; jlog=mj[1]; keep=ov.get('iKeep',25)
    def each(e,i):
        while k[0]<len(nlog) and nlog[k[0]][1]<=i:
            x=nlog[k[0]]; exp.append(x[2]) if x[0]=='new' else exp.pop(); k[0]+=1
        while kj[0]<len(jlog) and jlog[kj[0]][1]<=i:
            x=jlog[kj[0]]; expJ.append(x[2]) if x[0]=='new' else expJ.pop(); kj[0]+=1
        G=[(s.d,s.b,s.sb,round(s.sp,6)) for s in g['sg']]; W=[(a,b,c_,round(p,6)) for a,b,c_,p,_ in exp[-keep:]]
        # an arrow older than the kept list cannot come back after a removal: compare the common newest part
        m=min(len(G),len(W)); 
        if (G[-m:] if m else [])!=(W[-m:] if m else []) or (len(G)<min(len(exp),keep)-60): ev['bad']+=1
        GJ=[(s.d,s.b,s.sb) for s in g['mg']]; WJ=[x[:3] for x in expJ[-50:]]; m=min(len(GJ),len(WJ))
        if (GJ[-m:] if m else [])!=(WJ[-m:] if m else []): ev['bad']+=1
        if live:
            for q in ev['mx']: ev['mx'][q]=max(ev['mx'][q],e.reg.nlive[q])
            # drawn arrows = the list
            if i>0:
                ar=sorted((o.d['x'],'arrowup' if o.d['style']=='up' else 'arrowdown') for o in list(e.reg.live['label']) if not o.dead and o.d['text'] in ('🠅','🠇') and (o.d['style'],o.d['text'],o.d['size'],o.d['color'][1]) in (('up','🠅',32,100),('down','🠇',32,100)) and (o.d['textcolor'][1] if isinstance(o.d['textcolor'],tuple) else 0)==0)
                wt=sorted((d.TMl[s.b],'arrowup' if s.d==1 else 'arrowdown') for s in g['sg'])
                if ov.get('sArr',True) and ar!=wt: ev['bad']+=1
    al=run(env,each=each)
    ev['auto']=sum(1 for q in ('line','label','box') for o in env.reg.objs[q] if o.auto)
    bo=max([abs(s.bo-x[4]) for s in g['sg'] for x in mn[0] if x[1]==s.b] or [0])
    print(name,'candles',len(d.Tl),'arrows',g['nAll'],'removed',g['nBad'],'ref',sum(1 for x in mn[1] if x[0]=='new'),sum(1 for x in mn[1] if x[0]=='del'),'major',len(mj[0]),'| wrong candles',ev['bad'],'| BO diff %.1e'%bo,'| max objects',ev['mx'],'auto-deleted',ev['auto'],'| alerts',len(al),flush=True)
if __name__=='__main__':
    part=int(sys.argv[1]); t0=time.time()
    if part==0:
        for cs,dt,n in ((900,'2021-03-01',6000),(900,'2024-05-01',6000),(3600,'2022-01-03',5000)): check(gold(cs,dt,n),{},False,name='hist %ds %s'%(cs,dt))
    if part==1:
        for cs,dt,n in ((60,'2025-02-03',6000),(300,'2023-06-01',6000),(14400,'2021-01-04',4000)): check(gold(cs,dt,n),{},False,name='hist %ds %s'%(cs,dt))
    if part==4:
        for cs,dt,n in ((86400,'2021-01-04',1400),(60,'2026-03-02',7500),(300,'2024-11-01',7000)): check(gold(cs,dt,n),{},False,name='hist %ds %s'%(cs,dt))
    if part==5:
        for cs,dt,n in ((60,'2025-10-01',1500),(3600,'2023-03-01',1500),(14400,'2022-03-01',1200),(86400,'2021-01-04',900)): check(gold(cs,dt,n),{},True,name='live %ds %s'%(cs,dt))
    if part==2:
        for cs,dt,n in ((900,'2025-08-01',2500),(300,'2022-09-01',2000)): check(gold(cs,dt,n),{},True,name='live %ds %s'%(cs,dt))
    if part==3:
        for ov in ({'iMin':30,'iMaj':2.0,'iAvg':9,'iAtr':10,'iBo':0.5},{'iMin':60,'iBoOn':False,'iKeep':150,'iMaj':3.0},{'iMin':10,'iKeep':150,'sBad':True,'sCnt':True,'iMaj':0.5,'iMajB':20}): check(gold(900,'2025-01-06',1500),ov,True,name='live '+json.dumps(ov))
    print('part',part,'secs %.0f'%(time.time()-t0))
