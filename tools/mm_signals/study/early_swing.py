# arrow at the swing candle or later? gold FxPro 1m path. zigzag + BO + turning average = rule of v1.12, written new
import numpy as np,sys,numba as nb
z=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz');print(z.files) if len(sys.argv)<2 else None
k=[x for x in z.files];t=z[[x for x in k if x in('t','time','ts')][0]].astype(np.int64);O,H,L,C,S=[z[x].astype(float) for x in('o','h','l','c','sp')]
if t[0]>1e11:t=t//1000
sec=int(sys.argv[1])*60;g=t//sec;st=np.r_[0,np.nonzero(np.diff(g))[0]+1];en=np.r_[st[1:],len(t)]
o=O[st];h=np.maximum.reduceat(H,st);l=np.minimum.reduceat(L,st);c=C[en-1];n=len(c)
pc=np.r_[c[0],c[:-1]];tr=np.maximum(h,pc)-np.minimum(l,pc);w=np.arange(1,15)/105.
wm=lambda x:np.r_[np.full(13,np.nan),np.convolve(x,w[::-1],'valid')]
wt=wm(tr);av=wm(c);up=np.r_[False,np.diff(av)>1e-7];dn=np.r_[False,np.diff(av)<-1e-7]
tu=up&~np.r_[False,up[:-1]];td=dn&~np.r_[False,dn[:-1]]
@nb.njit
def zig(h,l,c,wt,tu,td,N):
    n=len(c);d=0;e=0;ar=False;bo=np.nan;A=[];E=[]     # A: (bar,swing,side) E: (bar,side,new swing?)
    for i in range(N-1,n):
        a=i-N+1;hi=h[a:i+1].max();lo=l[a:i+1].min();u=h[i]>=hi;v=l[i]<=lo;nd=d
        if u and not v:nd=1
        if v and not u:nd=-1
        if nd!=0 and(nd!=d or(d==1 and h[i]>h[e])or(d==-1 and l[i]<l[e])):
            x=h[i]-wt[i-1] if nd==1 else l[i]+wt[i-1]
            if nd!=d or np.isnan(bo):bo=x
            elif nd==1:bo=max(bo,x)
            else:bo=min(bo,x)
            d=nd;e=i;ar=False;E.append((i,-d))
        if d!=0 and not ar and i>=15:
            if d==-1 and c[i]>bo and tu[i]:ar=True;A.append((i,e,1))
            elif d==1 and c[i]<bo and td[i]:ar=True;A.append((i,e,-1))
    return A,E
@nb.njit
def walk(H,L,O,S,p,side,stop,k,mx):
    ent=O[p];r=side*(ent-stop)
    if r<=0:return np.nan,np.nan
    cost=(S[p]+.07)/r;tp=ent+side*k*r
    for j in range(p,min(len(H),p+mx)):
        if (L[j]<=stop if side==1 else H[j]>=stop):return -1.,cost
        if (H[j]>=tp if side==1 else L[j]<=tp):return float(k),cost
    return np.nan,cost
def res(nm,B,D,X):
    yr=t[st[np.array(B)]] if len(B) else np.array([]);out=[];y=(t[-1]-t[0])/31557600
    R=[]
    for k in(1,2,3):
        q=np.array([walk(H,L,O,S,en[b],s,x,k,60000) if en[b]<len(t) else (np.nan,np.nan) for b,s,x in zip(B,D,X)]);m=~np.isnan(q[:,0]);R.append(q)
        hf=[ (q[m&(yr<1704067200),0]>0).mean()*100,(q[m&(yr>=1704067200),0]>0).mean()*100]
        out.append('%dR %.1f%% (%.0f/%.0f) %+.2fR'%(k,(q[m,0]>0).mean()*100,*hf,(q[m,0]-q[m,1]).mean()))
    print('%-46s n %6d %5.0f/y | '%(nm,len(B),len(B)/y)+' | '.join(out),flush=True)
for nm,N in(('MINOR',120),('MAJOR',360)):
    A,E=zig(h,l,c,wt,tu,td,N);ab=[a[0] for a in A];dl=np.array([a[0]-a[1] for a in A]);print(nm,int(sys.argv[1]),'min: arrows',len(A),'delay candles: 0:%.0f%% 1-2:%.0f%% 3-5:%.0f%% 6-10:%.0f%% >10:%.0f%% median %d'%(*[100*((dl>=a)&(dl<=b)).mean() for a,b in((0,0),(1,2),(3,5),(6,10),(11,9999))],np.median(dl)))
    ext=lambda i,s:l[i] if s==1 else h[i]
    res('arrow, all',ab,[a[2] for a in A],[ext(a[1],a[2]) for a in A])
    for a,b in((0,2),(3,5),(6,10),(11,9999)):
        q=[x for x in A if a<=x[0]-x[1]<=b];res('  arrow %d-%d candles after the swing'%(a,b),[x[0] for x in q],[x[2] for x in q],[ext(x[1],x[2]) for x in q])
    nx=np.array([E[i+1][1]!=E[i][1] if i+1<len(E) else True for i in range(len(E))]);print('  new extreme candles',len(E),'of them the LAST one of the swing: %.1f%%'%(100*nx.mean()))
    b=np.array([x[0] for x in E]);s=np.array([x[1] for x in E]);rg=np.maximum(h[b]-l[b],1e-9);cl=np.where(s==1,(c[b]-l[b]),(h[b]-c[b]))/rg;sz=rg/wt[b-1];X=np.where(s==1,l[b],h[b])
    body=np.where(s==1,c[b]>o[b],c[b]<o[b])
    tk=np.array([True]*len(b))
    for q,m in(('every new extreme candle',tk),('closes in the good half',cl>=.5),('closes in the best 30%',cl>=.7),('best 30% + own colour',(cl>=.7)&body),('best 30% + candle > 1.5 ATR',(cl>=.7)&(sz>1.5)),('best 20% + candle > 2 ATR',(cl>=.8)&(sz>2))):
        res('EARLY '+q+' (last %.0f%%)'%(100*nx[m].mean()),b[m],s[m],X[m])
