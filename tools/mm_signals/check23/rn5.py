import s1;from s1 import *
from srch3 import nice
def ser(r,k):
    if not hasattr(r,'SV'):r.SV={}
    if k in r.SV:return r.SV[k]
    kind,L,off,m=k;t=pd.Series(r.tr)
    v=t.rolling(L).mean() if kind=='sma' else t.ewm(alpha=1/L,adjust=False).mean() if kind=='rma' else t.ewm(span=L,adjust=False).mean()
    v=(v.shift(off)*m).values;r.SV[k]=np.array([nice(x*1e-5)*1e5 if x==x and x>0 else 1e9 for x in v]);return r.SV[k]
class G5:
    def __init__(g,tol,k,cap=None):g.tol,g.k,g.cap=tol,k,cap
    def __call__(g,r,i,s):
        st=ser(r,g.k)[i];c=r.c[i];q=math.floor(s*c/st+1e-6)*st*s;w=r.l[i] if s==1 else r.h[i]
        if s*(w-q)>g.tol+1e-6 or s*(r.c[i-1]-q)<=1e-6:return False
        return not(g.cap and s*(c-w)+30>g.cap)
VA=(('sma',10,0,2),('rma',7,1,2),('rma',7,0,2),('ema',14,0,2),('ema',14,1,2),('sma',14,1,1.5),('rma',14,1,2),('rma',10,0,2))
def mk(vs,tols=(23,25),ks=(1,2,3,4,5,6,7,8),kcs=(1,2,3,4,5,6,7),caps=(None,),W=(1,)):
    return [('%s%d-%d x%s tol%s K%d/%d RA%d AB%d W%d c%s'%(*v,t/10,k,kc,ra,ab,w,cp),dict(K=k,KC=kc,RA=ra,AB=ab,W=w,part=100.,gate=G5(t,v,cp))) for v in vs for t in tols for k in ks for kc in kcs if kc<=k for ab in(0,1) for ra in(0,1) for w in W for cp in caps]
if __name__=='__main__':
    s1.OPT[:]=[s1.OPT[0],s1.OPT[1]]+mk(VA,tols=(23,),ks=(3,4,5,6,7,8),kcs=(3,4,5,6))
    t=time.time();table(seeds=2,must=(0,1),top=30);print(len(s1.OPT),round(time.time()-t))
