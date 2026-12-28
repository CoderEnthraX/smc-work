from sig import *
def summ(O,tg):
    """win % and net R per period; total; t by weeks"""
    per=[];R=[];W=[]
    for e,T in O.items():
        r=rr(T,tg,False);k=~np.isnan(r);x=(r-T['cost'])[k];per.append((k.sum(),100*(r[k]>0).mean() if k.any() else np.nan,x.mean() if k.any() else np.nan));R.append(x);W.append((T['t'][k]//604800))
    x=np.concatenate(R);w=np.concatenate(W);o=np.argsort(w,kind='stable');x=x[o];w=w[o]
    if len(x)<10: return per,len(x),np.nan,np.nan,np.nan
    b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));wr=sum(p[0]*p[1] for p in per if p[0])/sum(p[0] for p in per)
    return per,len(x),wr,x.mean(),b.sum()/np.sqrt((b**2).sum())
def sh(nm,O,tgs=(1.,2.,3.)):
    n='/'.join(str(int(T['valid'].sum())) for T in O.values());s='%-52s %5d (%s)'%(nm,sum(int(T['valid'].sum()) for T in O.values()),n)
    for t in tgs:
        p,N,wr,m,tt=summ(O,t);s+=' | %gR %4.1f%% %+.3f t%+.1f ['%(t,wr,m,tt)+' '.join('%+.2f'%a[2] for a in p)+']'
    print(s,flush=True)
D6=(10,15,20,30,40,60)
def T(kind,a):
    f=vote if kind=='v' else strength
    return lambda c:np.where(f(c,*D6)>=a,1,np.where(f(c,*D6)<=-a,-1,0))
def rule(tr,R,trig,N=100,m=50):
    def f(c):
        x=tr(c);k=rest(c,N)>=R
        if trig=='12h': g=np.sign(rpos(c,m))
        elif trig=='wma': w=wma(c.B['c'],14);g=np.sign(np.nan_to_num(w-lag(w,1)))
        elif trig=='12h+wma': w=wma(c.B['c'],14);a=np.sign(np.nan_to_num(w-lag(w,1)));b=np.sign(rpos(c,m));g=np.where(a==b,a,0)
        elif trig=='brk20': H=lag(rmax_(c,20),1);L=lag(rmin_(c,20),1);g=np.where(c.B['c']>H,1,np.where(c.B['c']<L,-1,0))
        elif trig=='brk50': H=lag(rmax_(c,50),1);L=lag(rmin_(c,50),1);g=np.where(c.B['c']>H,1,np.where(c.B['c']<L,-1,0))
        elif trig=='top25': p=rpos(c,m);g=np.where(p>.25,1,np.where(p<-.25,-1,0))
        elif trig=='low25': p=rpos(c,m);g=np.where(p>.25,-1,np.where(p<-.25,1,0))   # buy the lower quarter of the range
        else: g=x
        return k&(x==1)&(g==1),k&(x==-1)&(g==-1)
    return f
if __name__=='__main__':
    p=int(sys.argv[1]);J=[]
    for tn,tr in(('vote>=.5',T('v',.5)),('str>=.2',T('s',.2))):
        for R in(32,48,64,80,90,100,120):
            for trg in('12h','none','low25','top25','wma','12h+wma','brk20'): J.append((f'{tn} rest {R} {trg}',rule(tr,R,trg)))
    for n,f in J[p::4]: sh(n,run(900,f,('low',100,0.),32))
