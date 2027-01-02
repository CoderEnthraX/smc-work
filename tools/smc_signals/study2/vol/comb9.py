import sys,pickle;from grid import *;from scipy.ndimage import uniform_filter
P='/tmp/claude-0/s/626716654269/scratchpad/st31/rt/';SEC=[60,180,300,900,1800,3600,7200,10800,14400];NM=['1m','3m','5m','15m','30m','1h','2h','3h','4h']
ED=[2010,2013,2016,2021,2024,2099]
def load(s):
    f=pd.read_pickle(P+'rg%d.pkl'%s);y=pd.to_datetime(f.t,unit='s').dt.year.values;f['b']=np.searchsorted(ED,y,side='right');G=(.5,1,1.5,2)
    for j,g in enumerate(G):f['r%d'%j]=f['w%d'%(j+1)]*(1+g)-1-f.cost
    f['a']=f[['r0','r1','r2','r3']].mean(axis=1);return f,np.load(P+'rg%d.npy'%s)
def mark(g,cv,n,m,l):
    e=np.maximum(g.i.values+1,n+m);u=(cv[e]-cv[e-n])/n;v=(cv[e-n]-cv[e-n-m])/m
    with np.errstate(all='ignore'):return np.nan_to_num(u/v)>=l-1e-7
def smooth(t):
    ok=t>-50;return np.where(ok,uniform_filter(np.where(ok,t,0.),(3,31,5),mode='nearest'),-99)
def types(f):
    for k in('Minor BO1','Minor BO2','Minor BO3'):
        for n,m in(('',np.ones(len(f),bool)),(' +trend',f.big.values==1)):yield k+n,f[(f.k.values==k)&m]
if __name__=='__main__':
    ty=int(sys.argv[1]);S=[]
    for s in SEC:
        f,cv=load(s);nm,g=list(types(f))[ty];z=np.zeros(len(g));C,A,Q,W=fill(cv,g.i.values,g.b.values,g.a.values,z,z,z,NS,MS,NL,6);S.append((C,A,np.bincount(g.b,minlength=6).astype(float),np.bincount(g.b,g.a,6),g.a.std(),len(g)))
    def comb(ex):
        t=0;bad=False
        for C,A,N,Su,sd,n in S:
            c,a=C.sum(3),A.sum(3);nn,ss=N.sum(),Su.sum()
            if ex is not None:c=c-C[...,ex];a=a-A[...,ex];nn-=N[ex];ss-=Su[ex]
            x=tv(c,a,nn,ss,sd,max(15,.05*nn));bad=bad|(x<-8);t=t+x
        return np.where(bad,-99,t/3)
    t=comb(None);s=smooth(t);p=np.unravel_index(np.argmax(s),s.shape);hid=[];pk=[]
    for b in range(6):
        q=np.unravel_index(np.argmax(x:=smooth(comb(b))),x.shape);pk.append((int(NS[q[0]]),int(MS[q[1]]),float(LM[q[2]])));hid.append([(C[q+(b,)],A[q+(b,)],N[b]-C[q+(b,)],Su[b]-A[q+(b,)]) for C,A,N,Su,_,_ in S])
    pickle.dump(dict(nm=nm,p=(int(NS[p[0]]),int(MS[p[1]]),float(LM[p[2]])),t=float(t[p]),pk=pk,hid=hid,pos=float((t[t>-50]>0).mean())),open(P+'c%d.pk'%ty,'wb'));print(nm,p and pk,NS[p[0]],MS[p[1]],LM[p[2]],t[p],flush=True)
