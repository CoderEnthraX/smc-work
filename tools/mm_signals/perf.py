import numpy as np,pandas as pd; from eng import run
z=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz'); t=z['t'].astype('int64'); 
if t[0]>1e12: t=t//1000
O,H,L,C,sp=[z[k].astype(float) for k in('o','h','l','c','sp')]; print(pd.to_datetime(t[[0,-1]],unit='s'),'spread mean',sp.mean())
b=t//900; st=np.flatnonzero(np.r_[True,b[1:]!=b[:-1]]); en=np.r_[st[1:],len(t)]
h=np.maximum.reduceat(H,st);l=np.minimum.reduceat(L,st);c=C[en-1];yr=pd.to_datetime(t[st],unit='s').year.values
import sys
for n in (100,110,120):
    P,last,A=run(h,l,c,n)
    rem=sum(x[3]>0 for x in A); print('length',n,'| arrows shown live',len(A),'| later deleted',rem,'(%.0f%%)'%(100*rem/len(A)))
    kept=[x for x in A if x[3]<0]
    for nm,Q in(('all arrows',A),('only the ones that stay (what the chart shows)',kept)):
        for R in(1,2,3):
            res=[];yy=[]
            for s,i,e,rm in Q:
                if en[i]>=len(t):continue
                k=en[i];x=O[k];stp=(l[e] if s==1 else h[e])-s*0.5;rk=(x-stp)*s
                if rk<=0:continue
                tp=x+s*R*rk;cost=(sp[k]+.07)/rk
                j=k;out=None
                while j<len(t):
                    q=slice(j,j+2000)
                    a=(L[q]<=stp) if s==1 else (H[q]>=stp); g=(H[q]>=tp) if s==1 else (L[q]<=tp)
                    ia=a.argmax() if a.any() else 9999; ig=g.argmax() if g.any() else 9999
                    if min(ia,ig)<9999: out=-1 if ia<=ig else R;break
                    j+=2000
                if out is None:continue
                res.append(out-cost);yy.append(yr[i])
            r=np.array(res);yy=np.array(yy)
            print('  %-46s %dR: %d trades, win %.1f%%, avg %+.3fR'%(nm,R,len(r),100*(r>0).mean(),r.mean()),' '.join('%d %+.2f'%(y,r[yy==y].mean()) for y in range(2021,2027)))
