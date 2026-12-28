"""second and last exam (see EXAM2_PLAN.md). usage: exam2.py dry part | exam2.py OPEN part (needs EXAM=1 EXAM2=1). parts: main ctrl tf ml old day fut"""
import sys,os
from acm import *
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
DRY=sys.argv[1]!='OPEN';PART=sys.argv[2]
if DRY: NM='XK:2011-05:2025-09';YR={str(y)[2:]:(u(f'{y}-01-01' if y>2012 else '2012-06-15'),u(f'{y+1}-01-01')) for y in range(2012,2026)}
else: NM='XK:2004-06:2011-04';YR={str(y)[2:]:(u(f'{y}-01-01' if y>2005 else '2005-06-15'),u(f'{y+1}-01-01' if y<2011 else '2011-05-01')) for y in range(2005,2012)}
A0=min(v[0] for v in YR.values());A1=max(v[1] for v in YR.values())
def cut(T): g=(T['t']>=A0)&(T['t']<A1);return {k:(v[g] if hasattr(v,'__len__') else v) for k,v in T.items()}
def years(T,q,m=None):
    m=np.ones(len(T['t']),bool) if m is None else m;s=''
    for y,(a,b) in YR.items():
        k=m&(T['t']>=a)&(T['t']<b)&~np.isnan(T['r'][:,q]);s+=' %s:%d %.0f%% %+.2f'%(y,k.sum(),100*(T['r'][k,q]>0).mean() if k.any() else np.nan,(T['r'][:,q]-T['c'])[k].mean() if k.any() else np.nan)
    return s
def show(lb,T,yr=True,sides=True):
    print('%-44s'%lb,txt(T))
    if sides: print('%-44s'%'      buys',txt(T,T['d']>0));print('%-44s'%'      sells',txt(T,T['d']<0))
    if yr:
        for q in(0,1): print('      %dR by year:'%(q+1),years(T,q))
    sys.stdout.flush()
def S15(th,mode,sec=900,cool=16): return cut(walk_(NM,sig_(NM,'raw.5',RN,th,1.,mode,cool) if sec==900 else sigtf(th,mode,sec),('low',max(2,int(round(90000/sec))),0.),sec))
def sigtf(th,mode,sec):
    f=score_(NM,'raw.5',RN,sec);C=calm_(NM,sec=sec);nd=parts_(NM,sec)[2];g=(nd>=250)&((C<1) if mode==1 else (C>=1) if mode==-1 else True);return edges((f>=th)&g,(f<=-th)&g,max(1,int(14400/sec)))
def base():
    """every calm candle as a buy and as a sell (every 4th), per year"""
    C=calm_(NM);nd=parts_(NM)[2];t=tf(NM,900)['t'];g=np.flatnonzero((nd>=250)&(C<1)&(t>=A0)&(t<A1))[::4];o={}
    for d in(1,-1): s=np.zeros(len(C),np.int8);s[g]=d;o[d]=cut(walk_(NM,s))
    return o
def one_at(T,q):
    """one trade at a time; exit time from the walk"""
    c=CL(NM,900);M=c.M;W=walk(M['h'],M['l'],M['o'],M['c'],T['k0'],T['d'],T['x']-T['d']*T['risk'],0.,96*40,R3);k=[];fr=-1
    for j in range(len(T['t'])):
        if T['k0'][j]<fr or np.isnan(T['r'][j,q]): continue
        e=[v for v in(W[j,0],W[j,2+q]) if v>=0];k.append(j);fr=min(e)
    m=np.zeros(len(T['t']),bool);m[k]=True;return m
if __name__=='__main__':
    print(('DRY RUN on known years ' if DRY else 'EXAM ')+NM,'part',PART)
    if PART=='main':
        T=S15(.37,1);show('PRIMARY  place>=.37 calm',T);print('%-44s'%'   before costs',txt(T,None,False));[print('%-44s'%f'   one trade at a time, target {q+1}R',txt(T,one_at(T,q))) for q in(0,1,2)]
        show('STAR     place>=.42 calm',S15(.42,1));B=base();print('%-44s'%'any calm candle: buys',txt(B[1]));print('%-44s'%'any calm candle: sells',txt(B[-1]))
        for q in(0,1,2):    # same side, same year, any calm candle
            e=0.;n=0
            for y,(a,b) in YR.items():
                for d in(1,-1):
                    k=(T['t']>=a)&(T['t']<b)&(T['d']==d)&~np.isnan(T['r'][:,q]);z=B[d];j=(z['t']>=a)&(z['t']<b)&~np.isnan(z['r'][:,q])
                    if k.any() and j.any(): e+=((T['r'][:,q]-T['c'])[k]-(z['r'][:,q]-z['c'])[j].mean()).sum();n+=k.sum()
            print('   better than any calm candle of the same side and year at %dR: %+.3fR'%(q+1,e/max(n,1)))
    if PART=='ctrl':
        show('CONTROL  place>=.37 NOT calm',S15(.37,-1));show('         place>=.37 without calm rule',S15(.37,0),False);s=-sig_(NM,'raw.5',RN,.37,1.,1);show('CONTROL  opposite trades (calm), stop 8 ATR',cut(walk_(NM,s,('atr',8.))),False)
        for th in(.31,.34,.40): show(f'         place>={th} calm',S15(th,1),False,False)
        a=parts_(NM)[1][14];f=score_(NM);nd=parts_(NM)[2]
        for lb,g in(('daily range < 1.4% of the price',a<1.4),('daily range >= 1.4%',a>=1.4)): g=g&(nd>=250);show('         place>=.37, '+lb,cut(walk_(NM,edges((f>=.37)&g,(f<=-.37)&g,16))),False)
        for st in(('atr',8.),('atr',4.),('low',50,0.),('low',200,0.)): show(f'         stop {st}',cut(walk_(NM,sig_(NM,'raw.5',RN,.37,1.,1),st)),False,False)
    if PART=='tf':
        for sec in(1800,3600,14400): show(f'{sec//60}m candles place>=.37 calm',S15(.37,1,sec),False);show(f'{sec//60}m candles place>=.42 calm',S15(.42,1,sec),False,False)
    if PART=='ml':
        from x17b import D,N,X,Y,ok,fit,Ridge
        Nm,Xn,at,A=feats(NM,900);assert list(Nm)==list(N);nd=parts_(NM)[2];tr=np.flatnonzero(ok)[::4]
        g,fc,q=fit(tr,D,Y['m'],dict(num_leaves=4),300);f=fc(np.asarray(Xn[:,D]))
        sg=[j for j in D if not N[j].startswith('u_')];M=np.nan_to_num(np.asarray(X[:,sg]));M=np.clip(M,-1e3,1e3);sd=np.sqrt((M[tr]**2).mean(0));r=Ridge(alpha=30000.,fit_intercept=False).fit(np.clip(M[tr]/sd,-2.5,2.5),Y['m'][tr]);p=r.predict(np.clip(M[tr]/sd,-2.5,2.5));ql=np.quantile(abs(p),[.5,.8,.9,.95,.98]);fl=r.predict(np.clip(np.clip(np.nan_to_num(Xn[:,sg]),-1e3,1e3)/sd,-2.5,2.5))
        for lb,ff,qq in(('trees',f,q),('weighted sum',fl,ql)):
            for z in(2,3): k=nd>=250;show(f'{lb} strongest {(50,20,10,5,2)[z]}%',cut(walk_(NM,edges((ff>=qq[z])&k,(ff<=-qq[z])&k,16))),z==3)
    if PART=='old':
        mine=show
        from d2 import S_
        from acm import *
        show=mine
        B=tf(NM,900);nd=parts_(NM)[2]
        for lb,N_ in(('v1.0 Minor arrows, all counted',100),('v1.0 Major arrows, all counted',644)):
            a=arrows(B,N_);i=a[:,1].astype(int);d=a[:,0].astype(np.int64);M=data(NM);k0=B['i1'][i];g=k0<len(M['t']);i,d,k0=i[g],d[g],k0[g];x=M['o'][k0];sp=a[g,3];W=walk(M['h'],M['l'],M['o'],M['c'],k0,d,sp,0.,96*40,R3);risk=(x-sp)*d;v=np.isfinite(W[:,1])&(risk>0);r=np.full((len(i),3),np.nan)
            for q in range(3): h=W[:,2+q];s=W[:,0];r[:,q]=np.where(v,np.where((h>=0)&((s<0)|(h<s)),q+1.,np.where(s>=0,-1.,np.nan)),np.nan)
            show(lb,cut(dict(i=i,d=d,t=M['t'][k0],r=r,c=np.where(v,(M['sp'][k0]+.07)/np.where(risk>0,risk,np.nan),np.nan))),False)
        c=CL(NM,900)
        for lb,q in(('first new rule (failed), strong',1.),('first new rule (failed), normal',.6)): b,s=S_(q)(c);show(lb,cut(walk_(NM,edges(np.asarray(b,bool),np.asarray(s,bool),32))),False)
    if PART in('day','fut'):
        from fut import *
        from futall import GR,get
        a,b=('2011-05-01','2025-01-01') if DRY else ('1900-01-01','2011-05-01')
        if PART=='day':
            t,r,raw=fut('GOLD',a,b);f,c,sd,p=facts(r);d=np.sign(np.nan_to_num(f));k=~np.isnan(f)&~np.isnan(c);print('gold futures, daily closes',t[k][0],'to',t[-1],k.sum(),'days');CALM=k&(abs(f)>=.36)&(c<1);NC_=k&(abs(f)>=.36)&(c>=1)
            table('PRIMARY 2  place>=.36 calm',t,d,CALM,p,sd);table('control    place>=.36 not calm',t,d,NC_,p,sd);table('   buys calm',t,d,CALM&(d>0),p,sd);table('   sells calm',t,d,CALM&(d<0),p,sd);table('   place>=.42 calm',t,d,CALM&(abs(f)>=.42),p,sd);table('   place<.36 calm',t,d,k&(abs(f)<.36)&(c<1),p,sd);table('   every day as a buy',t,np.ones(len(t)),k,p,sd)
            y=t.astype('datetime64[Y]').astype(int)+1970;e=(1976,1980,1985,1990,1995,2000,2005,2012) if not DRY else (2012,2014,2016,2018,2020,2022,2025)
            for x0,x1 in zip(e[:-1],e[1:]): table(f'   {x0}-{x1-1} calm',t,d,CALM&(y>=x0)&(y<x1),p,sd)
        else:
            for h in(1,5):
                print('--- next %d days'%h)
                for g_ in list(GR)+['ALL']:
                    ns=(GR[g_] if g_!='ALL' else ' '.join(v for v in GR.values())).split();ns=[n for n in ns if n!='GOLD'];O={}
                    for n in ns:
                        z=get(n,a=a,b=b)
                        if z is None: continue
                        t,r,f,c,sd,p=z;d=np.sign(np.nan_to_num(f));y=np.clip(fwd(p,sd,h)*d,-4,4);k=~np.isnan(f)&~np.isnan(c)&~np.isnan(y)&(sd>0)&(abs(f)>=.36)
                        for lb,q in(('calm',c<1),('not calm',c>=1)): O.setdefault(lb,[]).append((t[k&q],y[k&q]))
                    s='  %-11s'%g_
                    for lb,v in O.items():
                        T_=np.concatenate([q[0] for q in v]);Y_=np.concatenate([q[1] for q in v]);o=np.argsort(T_,kind='stable');m,tt=bt(Y_[o],T_[o],14);w=[q[1].mean()>0 for q in v if len(q[1])>30];s+=' | %-8s days %6d with-signal %.1f%% mean %+.3f (t %+.1f) plus in %d of %d'%(lb,len(Y_),100*(Y_>0).mean(),m,tt,sum(w),len(w))
                    print(s,flush=True)
