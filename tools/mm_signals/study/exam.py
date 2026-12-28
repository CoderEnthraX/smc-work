"""the final exam (see EXAM_PLAN.md). usage: exam.py dry | exam.py OPEN (needs EXAM=1)"""
from d2 import *
from entex import sim
import lib
def parts(dry):
    """label -> (data name, first second, last second) ; dry run = known years with the same machinery"""
    u=lambda s:int(np.datetime64(s,'s').astype('int64'))
    if dry: return {'13':('OLD',u('2013-01-01'),u('2014-01-01')),'14':('OLD',u('2014-01-01'),u('2015-01-01')),'21a':('EJ_XAUUSD:2021:2022',u('2021-05-01'),u('2021-12-31')),'26':('OANDA',u('2026-05-15'),u('2026-10-02'))}
    return {'15':('OLD',u('2015-01-01'),u('2016-01-01')),'16':('OLD',u('2016-01-01'),u('2017-01-01')),'17':('OLD',u('2017-01-01'),u('2018-01-01')),'18a':('OLD',u('2018-01-01'),u('2018-07-01')),
        '18b':('EJ_XAUUSD:2018:2020',u('2018-07-01'),u('2019-01-01')),'19':('EJ_XAUUSD:2018:2020',u('2019-01-01'),u('2020-01-01')),'20':('EJ_XAUUSD:2018:2020',u('2020-01-01'),u('2021-01-01')),'26q4':('OANDA',u('2026-10-02'),u('2026-12-23'))}
def runx(sec,fn,P,stop=('low',100,0.),cool=32,maxbars=1440*40):
    """run2 with borders in seconds; maxbars in rows (15m files: 15 times fewer rows)"""
    out={};ev={}
    for e,(nm,a,b) in P.items():
        if nm not in ev: c=CL(nm,sec);bu,se=fn(c);ev[nm]=(c,edges(np.asarray(bu,bool),np.asarray(se,bool),cool))
        c,s=ev[nm];i=np.flatnonzero((s!=0)&(c.B['t']>=a)&(c.B['t']<b));k0=c.B['i1'][i];ok=k0<len(c.M['t']);i=i[ok];k0=k0[ok];d=s[i].astype(np.int64);x=c.M['o'][k0];st=stops(c,i,d,x,stop);mb=maxbars if nm in('OLD','NEW') or nm[:3]=='XAG' else maxbars//15
        W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,st,0.,mb,LV);risk=(x-st)*d
        out[e]=dict(i=i,d=d,k0=k0,t=c.M['t'][k0],risk=risk,cost=(c.M['sp'][k0]+comm(nm))/np.where(risk>0,risk,np.nan),stopi=W[:,0],mfe=W[:,1],hit=W[:,2:],valid=np.isfinite(W[:,1])&(risk>0),x=x,at=c.at[i],st=st,nm=nm)
    return out
def one1(O):
    R={}
    for e,T in O.items():
        k=[];fr=-1;q=3
        for j in range(len(T['i'])):
            if not T['valid'][j] or T['k0'][j]<fr: continue
            a=T['hit'][j,q];b=T['stopi'][j];z=min([v for v in(a,b) if v>=0],default=-1)
            if z<0: continue
            k.append(j);fr=z
        k=np.array(k,int);R[e]={u:(v[k] if hasattr(v,'__len__') and not isinstance(v,str) else v) for u,v in T.items()}
    return R
def sidecut(O,s): return {e:{u:(v[T['d']==s] if hasattr(v,'__len__') and not isinstance(v,str) else v) for u,v in T.items()} for e,T in O.items()}
def plan(O):
    """half at 1R, stop to entry, rest 3R"""
    x=[];w=[]
    for e,T in O.items():
        M=data(T['nm']);mb=1440*40 if T['nm']=='OLD' else 96*40;R,W,g=sim(M['h'],M['l'],M['o'],M['c'],T['k0'],T['x'],T['d'],T['st'],3.,1.,.5,True,mb,None,np.zeros(1,np.int64) if False else np.zeros(len(M['t']),np.int64),False);v=~np.isnan(R)&T['valid'];x.append((R-T['cost'])[v]);w.append((T['t']//604800)[v])
    per=[q.mean() if len(q) else np.nan for q in x];x=np.concatenate(x);w=np.concatenate(w);o=np.argsort(w,kind='stable');q=x[o];v=w[o];b=np.add.reduceat(q,np.flatnonzero(np.r_[True,v[1:]!=v[:-1]]))
    return len(x),100*(x>0).mean(),x.mean(),b.sum()/np.sqrt((b**2).sum()),x.sum(),per
def won(O,tg=1.):
    w=[];y=[]
    for j,(e,T) in enumerate(O.items()): r=rr(T,tg,False);k=~np.isnan(r);w.append(r[k]>0);y.append(np.full(k.sum(),j))
    return np.concatenate(w),np.concatenate(y)
def shuffle(A,B,n=20000,seed=1):
    a,ya=won(A);b,yb=won(B);x=np.r_[a,b].astype(float);y=np.r_[ya,yb];g=np.r_[np.ones(len(a),bool),np.zeros(len(b),bool)]
    def stat(g): return sum((x[(y==q)&g].mean()-x[(y==q)&~g].mean())*(((y==q)&g).sum()) for q in np.unique(y) if ((y==q)&g).any() and ((y==q)&~g).any())/max(1,g.sum())
    s0=stat(g);rng=np.random.default_rng(seed);k=0
    for _ in range(n):
        h=g.copy()
        for q in np.unique(y): w=np.flatnonzero(y==q);h[w]=g[w][rng.permutation(len(w))]
        k+=stat(h)>=s0-1e-12
    return s0,(k+1)/(n+1)
def old_arrows(P,N=100,sec=900):
    out={}
    for e,(nm,a,b) in P.items():
        B=tf(nm,sec);A=arrows(B,N);t=B['t'][A[:,1].astype(int)];A=A[(t>=a)&(t<b)];T=trades(nm,B,A,maxbars=1440*40 if nm=='OLD' else 96*40);T['i']=A[:,1].astype(int);T['cost']=(data(nm)['sp'][np.minimum(T['k0'],len(data(nm)['t'])-1)]+comm(nm))/np.where(T['risk']>0,T['risk'],np.nan);out[e]=T
    return out
def main(dry):
    P=parts(dry);print('parts',{k:(v[0],str(np.datetime64(v[1],'s'))[:10],str(np.datetime64(v[2],'s'))[:10]) for k,v in P.items()})
    st=runx(900,S_(1.),P);no=runx(900,S_(.6),P);lo=runx(900,S_(0.,.6),P);al=runx(900,S_(0.),P);ag=runx(900,gen2(900,0.,9.,side=-1,lastq=0)[0],P)
    print('--- questions 1 - 4');sc('1 STRONG rest>=1',st);sc('2 NORMAL rest>=.6',no);sc('  trend, rest<.6',lo);sc('  trend, all',al);sc('4 against the trend (mirror)',ag)
    s0,p=shuffle(st,lo);print('3 quiet time: strong minus rest<.6 inside every year: %+.1f points at 1R, luck chance %.4f'%(100*s0,p))
    print('--- report only');sc('all six agree, rest>=1',runx(900,lambda c:S_(1.,v0=1.)(c),P))
    for n,O in(('strong',st),('normal',no)):
        sc(f'{n} buys',sidecut(O,1));sc(f'{n} sells',sidecut(O,-1));sc(f'{n} one trade at a time',one1(O));q=plan(O);print('%-46s %4d | win %.1f%% %+.3f t%+.1f total %+.1fR | '%(f'{n} half at 1R, stop to entry, rest 3R',q[0],q[1],q[2],q[3],q[4])+' '.join('%+.2f'%z for z in q[5]))
        for a,b in((.6,.8),(.8,1.),(1.,1.25),(1.25,9.)) if n=='normal' else (): sc(f'  rest {a}-{b}',runx(900,S_(a,b),P))
    for n,ex_ in(('250-day side agrees',lt(250,True)),('250-day side against',lt(250,False)),('calm (range 14d / 60d < 0.9)',cal(14,60,0,.9)),('not calm (> 1.1)',cal(14,60,1.1,9))): sc(f'strong, {n}',runx(900,S_(1.,extra=ex_),P));sc(f'normal, {n}',runx(900,S_(.6,extra=ex_),P))
    for h,n in((3600,'1h'),(14400,'4h')):
        for l in(.6,1.): sc(f'{n} own candles rest>={l}',runx(h,S_(l),P,maxbars=1440*200))
    A=old_arrows(P);sc('OLD v1.0 arrows N100, all counted',A)
    if not dry:
        X={str(y)[2:]:('XAG:2014:2018',int(np.datetime64(f'{y}-01-01','s').astype('int64')),int(np.datetime64(f'{y+1}-01-01','s').astype('int64'))) for y in(2015,2016,2017,2018)}
        sc('silver strong',runx(900,S_(1.),X));sc('silver normal',runx(900,S_(.6),X));sc('silver trend, all',runx(900,S_(0.),X));sc('silver against the trend',runx(900,gen2(900,0.,9.,side=-1,lastq=0)[0],X))
    return st,no
if __name__=='__main__':
    if sys.argv[1]=='dry': main(True)
    elif sys.argv[1]=='OPEN' and os.environ.get('EXAM')=='1': main(False)
    else: print('closed')
