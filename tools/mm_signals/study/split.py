"""inside the setup (trend vote + rest + upper part of the 12h range): which other measurements separate winners from losers?"""
from t4 import *
def rs(c):
    """how long is the rest? the best of the windows 50, 100, 150, 200, as a share of the window"""
    return np.maximum.reduce([np.minimum(rest(c,n)/n,2.) for n in(50,100,150,200)])
def setup(lo,tr=T('v',.5),top=.25):
    def f(c):
        x=tr(c);p=rpos(c,50);q=rs(c)>=lo;return q&(x==1)&(p>top),q&(x==-1)&(p<-top)
    return f
if __name__=='__main__':
    lo=float(sys.argv[1]);tg=float(sys.argv[2]);sec=900;O=run(sec,setup(lo),('low',100,0.),32);sh(f'setup rest>={lo}',O)
    N,X,at,A=feats('NEW',sec);out=[]
    Fx={}
    for e,(nm,a,b) in ER.items():
        c=C(nm,sec);T_=O[e];r=rr(T_,tg,False);k=~np.isnan(r);Fx[e]=(c.X[T_['i'][k]],T_['d'][k],r[k]-0*T_['cost'][k])
    for j,n in enumerate(N):
        if n in('u_month','u_dom'): continue
        zz=[];sp=[]
        for e in ER:
            Q,d,r=Fx[e];x=Q[:,j].astype(float)*(1 if n.startswith('u_') else d);g=np.isfinite(x);x=x[g];y=r[g]
            if len(x)<20 or np.ptp(x)==0: zz.append(0.);sp.append((np.nan,np.nan));continue
            rk=np.argsort(np.argsort(x,kind='stable'),kind='stable');rk=(rk-rk.mean())/rk.std();ic=(rk*(y-y.mean())/y.std()).mean();zz.append(ic*np.sqrt(len(x)));h=np.median(x);sp.append((y[x>h].mean() if (x>h).any() else np.nan,y[x<=h].mean()))
        out.append((sum(zz)/6**.5,n,zz,sp))
    out.sort(key=lambda v:-abs(v[0]))
    for z,n,zz,sp in out[:34]: print('  %-10s z %+4.1f  per period %s | R upper / lower half %s'%(n,z,' '.join('%+4.1f'%q for q in zz),' '.join('%+.2f/%+.2f'%q for q in sp)))
