# signs + MACD arrows of the file's own Pine = separate engine (study: E.events / arrows, T.structure / pulls, daily trend table)
from run2 import *
sys.path[:0]=[S_+'st31',S_+'best',S_+'acc','/home/user/smc-work/tools/smc_signals/study']
import lib,eng as EN,steng as T,trend as TR
def V(sec,a,n):
    k=lib.tf('NEW',sec);t=k['t'] if 't' in k else lib.data('NEW')['t'][k['i0']];i=int(np.searchsorted(t,pd.Timestamp(a,tz='UTC').timestamp()));return Data(sec,*[np.asarray(x)[i:i+n] for x in(t,k['o'],k['h'],k['l'],k['c'],k['v'])])
J=[(900,'2024-09-02',6000),(1800,'2023-02-01',6000),(3600,'2022-03-01',6000),(300,'2025-03-03',6000),(14400,'2021-12-01',5000),(60,'2024-05-06',6000),(7200,'2022-01-03',5000)]
def rule(d,tr,o):
    op,h,l,c,v=(np.array(x,float) for x in(d.Ol,d.Hl,d.Ll,d.Cl,d.Vl));n=len(c);pc=np.r_[c[0],c[:-1]];at=EN.wma(np.maximum(h,pc)-np.minimum(l,pc),14);q=np.diff(EN.wma(c,14),prepend=np.nan);u=q>1e-7;w=q<-1e-7;tu=u&~np.r_[False,u[:-1]];td=w&~np.r_[False,w[:-1]]
    B_,D,F=EN.events(h,l,EN.roll(h,120,1),EN.roll(l,120,-1));ar=lambda bo,tu,td:EN.arrows(B_,D,F,h,l,c,at,bo,tu,td,EN.nxt(tu),EN.nxt(td));R={};best=3. if d.cs<=1800 else 2.
    def put(i,s,tx,sl):
        if s*(c[i]-sl)>0:R.setdefault((int(i),int(s)),['',float(sl)]);R[int(i),int(s)][0]+=('+' if R[int(i),int(s)][0] else '')+tx
    for i,b,s in ar(1.,tu,td):
        s=int(np.sign(s));sl=l[b] if s==1 else h[b];rg=h[i]-l[i]
        if o.get('pSt') and i>=15 and tr[i]==s and v[i]>=v[i-15:i].mean()*o.get('pSx',1)-1e-9 and rg>0 and (h[i]-c[i] if s==1 else c[i]-l[i])<=rg*o.get('pSc',16.7)/100+1e-6:put(i,s,'STRONG',sl)
        N,M=o.get('pVn',6),o.get('pVm',150)
        if o.get('pVs') and i>=N+M-1 and v[i-N+1:i+1].mean()>=o.get('pVx',1.2)*v[i-N-M+1:i-N+1].mean()-1e-9 and (not o.get('xAf') or tr[i]==s):put(i,s,'VOLUME',sl)
    if o.get('pBa'):
        S=T.structure(op,h,l,c);A,SL=T.pulls(S[0],S[1],S[2],S[3],S[4],S[5],h,l,c,o.get('pBp',50)/100,tu,td);Z=[(int(i),0,int(np.sign(s)),l[b] if s>0 else h[b]) for i,b,s in ar(best,tu,td)]+[(int(x[0]),1,int(x[1]),SL[j]-x[1]*.1*at[x[0]]) for j,x in enumerate(A)];la=[(-9999,0)]*2
        by={}
        for z in Z:by.setdefault(z[0],[]).append(z)
        for i in sorted(by):
            for z in by[i]:la[z[1]]=(i,z[2])
            for z in sorted(by[i],key=lambda z:z[1]):
                y=la[1-z[1]]
                if y[1]==z[2] and i-y[0]<=o.get('pBn',20) and tr[i]==z[2]:
                    put(i,z[2],'BOTH',R[i,z[2]][1] if (i,z[2]) in R else z[3]);break
    m=lib.ema(c,12)-lib.ema(c,26);mu=m>lib.ema(m,9);xu=mu&~np.r_[True,mu[:-1]];xd=~mu&np.r_[False,mu[:-1]]
    return R,[(int(i),int(np.sign(s))) for i,b,s in ar(o.get('bo',1.),xu,xd)]
S=dict(pSt=True,pBa=True,pVs=True,pAl=True)
P=[S,dict(pBa=True,pAl=True,pBp=62,pBn=8),dict(S,xAf=True,pSx=1.3,pSc=30.,pVn=3,pVm=40,pVx=1.5),dict(S,pMa=True,nBo='Best'),dict(pMa=True),dict(pBa=True,pAl=True,pBp=30,pBn=60)]
def go(j,p):
    sec,a,n=J[j];d=V(sec,a,n);n=len(d.Tl);rq=Req(cand(86400));o=P[p];e=make2(d,o,rq,vis=(d.TMl[-150],d.TMl[-1]));tr=[];al=[(i,x[0] if isinstance(x,(tuple,list)) else str(x)) for i,x in run(e,each=lambda e,i:tr.append(e.g['tNw']))]
    M=TR.table(sec);mt=dict(zip(d.Tl,tr));bo=(3. if sec<=1800 else 2. if sec<86400 else 1.) if o.get('nBo')=='Best' else 1.
    b0=0
    try:
        q=rq.dv;dy=(nyw(d.T)//pd.Timedelta(days=1)).values;jx=np.searchsorted(rq.dk,dy);c=np.array(d.Cl);k=np.array([[rq.dv[x][z] for z in(0,1,2)] for x in jx],float);t2=np.where((c[:,None]>k).all(1),1,np.where((c[:,None]<k).all(1),-1,0));b0=int((t2!=np.array(tr)).sum()) if (o.get('pSt') or o.get('pBa') or o.get('xAf')) else 0
    except Exception as x:b0=repr(x);t2=np.array(tr)
    R,m=rule(d,t2,dict(o,bo=bo));g={}
    for i,x in al:
        if x.split(' ')[0] in('STRONG','VOLUME','BOTH'):w=x.split(' BUY ' if ' BUY ' in x else ' SELL ');g[i,1 if ' BUY ' in x else -1]=(w[0].replace(' + ','+'),x.split('SL ')[1].split(' ')[0])
    ex={k:(v[0],'%.3f'%v[1]) for k,v in R.items()};bad=[k for k in set(g)|set(ex) if g.get(k,('',))[0]!=ex.get(k,('',))[0] or abs(float(g[k][1])-float(ex[k][1]))>.0011]
    msg=''
    if o.get('pMa'):
        # minor arrows (a candle with a Major signal says 'Major')
        z=[(i,1 if 'BUY' in x else -1) for i,x in al if x.startswith(('Minor ','Major '))];zz=[q for q in m if q[0]>400];y=[q for q in z if q[0]>400];msg='MACD arrows %d rule %d missing %d extra %d %s'%(len(y),len(zz),len(set(zz)-set(y)),len(set(y)-set(zz)),[x.split()[0] for i,x in al if (i,1 if 'BUY' in x else -1) in set(y)-set(zz)])
        bad+=list(set(zz)-set(y))
    from collections import Counter
    lb=sum(any(w in str(x.d.get('text')) for w in('STRONG','VOLUME','BOTH')) for x in e.reg.objs['label'] if not x.dead)
    print(sec,o,dict(Counter(v[0] for v in g.values())),'labels',lb,'trend diff',b0,'WRONG',len(bad),[(k,g.get(k),ex.get(k)) for k in bad[:3]],msg,flush=True);return len(bad)
def both(js):return sum(go(j,5) for j in js)
if __name__=='__main__':
    for x in sys.argv[1].split(','):go(int(x[0]),int(x[1]))
