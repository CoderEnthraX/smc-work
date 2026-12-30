from eng import *
import itertools,pickle,os
from concurrent.futures import ProcessPoolExecutor
def load(n,seed):
    import a3b;x=a3b.patched(seed);y=agg(x,n);y=y.iloc[-{1:3200,3:2600,5:2600,15:2600,60:1000}[n]:];return prep(y,n)
def run2(r,i0,K=7,Ksrc='CR',AB=1,W=1,age=0,part=50.,KT=None,rep=0,su_age=50,cap=None,ag15=1,color=None,newlow=None,KC=None,RA=1,start=0,same=0):
    """Ksrc: which ends start the pause: C cont, R main trade, W waiting order gone, A armed setup gone. AB armed blocks, W waiting blocks. KT pause after TP"""
    tsc=1.04 if r.n==15 else 1.
    N=len(r.c);su=None;armed=False;zone=True;x=None;nxt=None;free=-10**9;T=[];S={};pal=False
    sd,se,nw,h,l,o,c,HH,LL,T10=r.sd,r.se,r.nw,r.h,r.l,r.o,r.c,r.H,r.L,r.T10
    for i in range(i0,N):
        s=sd[i];hi,lo,cl,H,L=h[i],l[i],c[i],HH[i],LL[i]
        if nxt:x=dict(k='C',d=nxt[0],en=o[i],sl=nxt[1],tp=o[i]+nxt[0]*500,t=i);T.append(x);nxt=None
        if nw[i]:
            armed=False;zone=((hi-L) if s==-1 else (H-lo))>=.875*(H-L)
        now=False;e=se[i]
        if s and zone and not armed and i>e and s*(cl-(h if s==1 else l)[e])>0:
            star=(l if s==1 else h)[e];st=nice(2*T10[i]*tsc*1e-5)*1e5;q=round(star/st,6);su=dict(d=s,num=(math.floor(q)+1 if s==1 else math.ceil(q)-1)*st,star=e,sp=star,used=False);armed=now=True
            if not RA and x and x['k'] in 'RC'[:RA+2]:su['used']=True
        if x:
            d=x['d'];w,b=(lo,hi) if d==1 else(hi,lo);a=d*(w-x['sl'])<=0;tp=d*(b-x['tp'])>=0
            if x['k']=='W' and d*(w-x['en'])<=0 and d*(x['tp']-x['en'])>0:x.update(k='R',t=i);T.append(x)
            if x['k']!='W':
                if a or tp:
                    x['x']=i;x['r']='SL' if a else 'TP'
                    if x['k'] in Ksrc:free=max(free,i+((KC if KC is not None and x['k']=='C' else K) if a or KT is None else KT))
                    x=None
                elif rep and x['k']=='R' and now and s==d and d*(su['sp']-x['sp'])<0:x['x']=i;x['r']='rep';x=None
            elif x['easy'] and tp or now or i-x['star']>=50:
                x=None
                if 'W' in Ksrc:free=max(free,i+K)
            else:x['tp']=L+(H-L)*.625 if d==1 else H-(H-L)*.625
        if x is None and su and not su['used'] and su['d']*(cl-su['num'])>=0 and i-su['star']<50:
            q=su['d'];su['used']=True;tp=L+(H-L)*.625 if q==1 else H-(H-L)*.625;x=dict(k='W',d=q,en=su['num'],sl=su['sp']-q*30,tp=tp,t=i,star=su['star'],sp=su['sp'],easy=q*(tp-cl)>0)
        al=su is not None and not su['used'] and i+1-su['star']<su_age
        if pal and not al and x is None and 'A' in Ksrc:free=max(free,i+K)
        pal=al
        if (x is None or(not W and x['k']=='W')) and not(AB and al) and i>=free and i-e>=age and s and ((cl-L) if s==1 else (H-cl))<=(H-L)*part/100 and (cap is None or s*(cl-(lo if s==1 else hi))+30<=cap) and (color is None or color*s*(cl-o[i])>0):nxt=(s,(lo if s==1 else hi)-s*30);x=None
        S[i]=(x['k'],x['d'],x['en'],x['sl']) if x else ('A',su['d'],su['num'],su['sp']-su['d']*30) if al else None
    r.T=T;r.S=S;return r
tm=lambda r,s:r.t.searchsorted(pd.Timestamp('2026-12-'+s,tz='Asia/Kolkata'))
def score(r,n):
    st={(r.t[x['t']].strftime('%d %H:%M'),x['k'],x['d']) for x in r.T}
    if n==1:return [('29 13:34','C',1) in st,('30 01:15','C',1) in st]
    if n==3:return [('29 21:03','C',-1) in st]
    if n==5:
        i=tm(r,'29 23:45');s=r.S[i];last=[x for x in r.T if x['t']<=i];return [('29 18:30','C',1) in st,('29 22:10','C',1) in st,bool(s and s[0] in 'AW' and abs(s[2]-106350)<1),('30 02:15','R',1) in st,bool(last) and r.t[last[-1]['t']].strftime('%d %H:%M')=='29 22:10']
    if n==15:
        a=r.S[tm(r,'29 15:30')];b=r.S[tm(r,'29 19:30')];q=r.S[tm(r,'29 21:45')];return [bool(a and a[0] in'AW' and abs(a[2]-106800)<1),bool(b and b[0]=='R' and abs(b[2]-106800)<1),q is None,('30 01:15','C',1) in st]
    return [r.S[tm(r,'29 20:30')] is None]
def job(a):
    n,seed,Q=a;r=load(n,seed);N=len(r.c);g=np.random.default_rng(seed or 0);out=[]
    i0=N-{1:2600,3:2000,5:2000,15:2000,60:600}[n]+int(g.integers(0,300 if n<60 else 40))
    for q in Q:run2(r,i0,**q);out.append(score(r,n))
    return n,np.array(out,float)
def fit(Q,seeds=12,tf=(1,3,5,15,60)):
    A={}
    with ProcessPoolExecutor(4) as p:
        for n,v in p.map(job,[(n,s,Q) for n in tf for s in range(1,seeds+1)]):A[n]=A.get(n,0)+v/seeds
    sc=sum(np.log(A[n]+.03).sum(axis=1) for n in tf);return A,sc
if __name__=='__main__':
    import time;t=time.time()
    Q=[dict(K=K,KC=KC,Ksrc=ks,AB=ab,W=w,age=a,RA=ra,cap=cp) for K,KC in((5,5),(6,6),(7,7),(8,8),(6,7),(7,6),(5,6),(8,7),(10,6),(3,6)) for ks in('CR','CRWA') for ab in(0,1) for w in(0,1) for a in(0,1) for ra in(0,1) for cp in(None,50,56,65)]
    A,sc=fit(Q,20);print(len(Q),round(time.time()-t))
    for m in np.argsort(-sc)[:15]:print('%.1f'%sc[m],Q[m],{n:np.round(A[n][m],2).tolist() for n in A})
    for n in A:print(n,'best each',np.round(A[n].max(axis=0),2))
