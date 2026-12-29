import sys,datetime,zoneinfo
from c13 import *
NY=zoneinfo.ZoneInfo('America/New_York')
def one(k,D,e,K,tick,rnd):
    s=slice(max(0,e-K+1),e+1);O_,H,L,Cc=D.Ol[s],D.Hl[s],D.Ll[s],D.Cl[s];T=D.Tl[s];n=len(T)
    o,h,l,c=O_[-1],H[-1],L[-1],Cc[-1];h=round(max(o,o+(h-o)*rnd.random()),3);l=round(min(o,o-(o-l)*rnd.random()),3);c=round(l+(h-l)*rnd.random(),3)
    d=Data(D.cs,T,O_,H[:-1]+[h],L[:-1]+[l],Cc[:-1]+[c]);now=d.TMl[-1]+int(rnd.integers(1,D.cs))*1000
    env=make(d,{},tick=tick,vis=(d.TMl[-150],d.TMl[-1]),now=now);run(env);err=[]
    r=type('R',(),{})();r.o,r.h,r.l,r.c=(np.array(x[:-1]) for x in(d.Ol,d.Hl,d.Ll,d.Cl));r.t=pd.to_datetime(np.array(T[:-1]),unit='s',utc=True).as_unit('ns')
    p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);w=np.arange(1,15);f=lambda x:np.r_[np.full(13,np.nan),np.convolve(x,w[::-1],'valid')/105]
    r.atr=f(r.tr);r.s=np.r_[np.nan,np.diff(f(r.c))];z,la,hh,ll,_s10,_d,_e=ref13.states(r,k,tick)[-1]
    dec=3 if tick<.005 else 2;P=lambda x:'%.*f'%(dec,np.floor(x/tick+.5)*tick)
    cell={q:(v['text'],v['tooltip']) for q,v in env.reg.objs['table'][0].d['cells'].items()}
    def eq(nm,a,b):
        if a!=b:err.append((nm,a,b))
    pos=(r.c[-1]-ll)/(hh-ll)*100;scn='Scanning'+(' SELL zone' if pos>=87.5 else ' BUY zone' if pos<=12.5 else '');lines={}
    if z is None: eq('r1',cell[(0,1)][0],scn);kind='scan'
    else:
        dr,en,sl,tp,st,t=z;w_='BUY' if dr==1 else 'SELL';H_=dr*((h if dr==1 else l)-tp)>=-1e-9;L_=dr*((l if dr==1 else h)-sl)<=1e-9
        if st==0 and dr*((l if dr==1 else h)-en)<=1e-9 and dr*(tp-en)>0: st=3 if L_ else 2 if H_ else 1;t=d.TMl[-1]
        elif st==1: st=3 if L_ else 2 if H_ else 1
        kind={0:'wait',1:'run',2:'tp',3:'sl'}[st];g=int(np.floor(dr*(c-en)/tick+.5+1e-6))
        eq('r1',cell[(0,1)][0],'Wait MAIN %s %s'%(w_,P(en)) if st==0 else 'MAIN %s  %s'%(w_,{1:'%s%d pips'%('+' if dr*(c-en)>=0 else '',g),2:'TP hit',3:'SL hit'}[st]))
        a,b=('Plan ','WAIT ') if st==0 else('','');lines={a+'TP '+P(tp):(tp,t),a+'SL '+P(sl):(sl,t),b+w_+' '+P(en):(en,t)}
    if pos>=87.5 or pos<=12.5:
        dz=-1 if pos>=87.5 else 1;w=[x.d for x in env.g['mg']][-1:];st_=TR.nice(2*r.tr[-10:].mean());x=r.c[-1]/st_
        lv=((np.floor(x+1e-9)+1) if dz==1 else (np.ceil(x-1e-9)-1))*st_
        kind+='/break' if not w or w[0]==dz else '/next'
        eq('r2',cell[(0,2)][0],'Breakout @ '+P(lv) if not w or w[0]==dz else 'Next  %s Major'%('SELL' if dz==-1 else 'BUY'))
    else: eq('r2',cell[(0,2)][0],'Next  %s zone'%('LONG' if pos<50 else 'SHORT'))
    trl=max(h,r.c[-1])-min(l,r.c[-1]);at=(r.tr[-9:].sum()+trl)/10
    q=cell[(0,3)][0];x=q.replace('Range ','').replace('ATR ','').replace('%','').split();
    if abs(float(x[0])-pos)>.0501 or abs(float(x[1])-at/c*100)>.00501: err.append(('r3',q,pos,at/c*100))
    s_=(d.TMl[-1]+D.cs*1000-now)//1000;eq('clock',cell[(0,0)][0].split('   ')[1],'%dm %ds'%(s_//60,s_%60))
    maj=(1,4) in cell;mi=(1,5) in cell;g=env.g
    eq('rows',mi,bool(g['sg']) and not (bool(g['mg']) and g['mg'][-1].b==g['sg'][-1].b))
    stars=[o for o in env.reg.objs['label'] if not o.dead and o.d['text']=='✡' and o.d['x']==g['zJ'].t]
    if len(stars)!=1:err.append(('star of the newest Major swing',len(stars)))
    got={}
    for q in('rTp','rSl','rEn'):
        o=g[q]
        if not isna(o.lb.d['x']): got[o.lb.d['text']]=(o.ln.d['y1'],o.ln.d['x1'])
    A_=sorted((q.rsplit(' ',1)[0],v) for q,v in got.items());B_=sorted((q.rsplit(' ',1)[0],v) for q,v in lines.items())
    if [x[0] for x in A_]!=[x[0] for x in B_] or any(abs(x[1][0]-y[1][0])>tick*1.01 or x[1][1]!=y[1][1] for x,y in zip(A_,B_)): err.append(('lines',A_,B_))
    N=n-1
    for ty,ks in(('line',('x1','x2')),('label',('x',)),('box',('left','right'))):        # the 3m error: candle numbers far in the past
        for o in env.reg.objs[ty]:
            if not o.dead:
                for q in ks:
                    v=o.d.get(q)
                    if v is not None and not isna(v) and v<1e9 and v<N-300: err.append(('far x',ty,q,v))
    return err,kind,False
if __name__=='__main__':
    from collections import Counter
    p=int(sys.argv[1]);k,cs,dt=[('3m',180,'2025-02-03'),('5m',300,'2024-06-01'),('15m',900,'2022-01-03'),('1h',3600,'2021-06-01'),('4h',14400,'2021-01-04'),('1m',60,'2026-03-02'),('30m',1800,'2022-02-01'),('15m',900,'2024-06-03')][p]
    D=C.gold(cs,dt,40000);CS[k]=cs;rnd=np.random.default_rng(p);t0=time.time();b=0;n=0;ct=Counter();kk=Counter()
    K=7000 if p in(0,5) else 2500
    for e in rnd.integers(min(K,len(D.Tl)//2),len(D.Tl),400):
        er,kd,S=one(k,D,int(e),K,.01,rnd);n+=1;ct[kd]+=1;ct['watch']+=S
        if er:
            b+=1;kk.update(x[0] for x in er)
            if b<3:print(er[:3])
        if time.time()-t0>25:break
    print(k,'moments',n,'wrong',b,dict(kk),dict(ct),flush=True)
