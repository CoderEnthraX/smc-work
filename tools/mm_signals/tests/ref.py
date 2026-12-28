# the rules written again in plain Python (own loops, no code shared with the Pine file)
import numpy as np
def ref(d, nmin=100, days=7.0, minb=200, na=14, nt=14, f=1.0, bo=True, tol=1e-6):
    t=np.array(d.Tl);o=np.array(d.Ol);h=np.array(d.Hl);l=np.array(d.Ll);c=np.array(d.Cl);n=len(c)
    tr=np.empty(n);tr[0]=h[0]-l[0];tr[1:]=np.maximum(h[1:],c[:-1])-np.minimum(l[1:],c[:-1])
    def wma(x,k):
        r=np.full(n,np.nan);w=np.arange(1,k+1)
        for i in range(k-1,n): r[i]=(x[i-k+1:i+1]*w).sum()/w.sum()
        return r
    A=wma(c,na);R=wma(tr,nt)
    def zig(first,start):
        dr=0;e=None;arrows=[];cur=None;log=[];swings=[]
        for i in range(start,n):
            j=first(i)
            if j is None: continue
            hh=h[j:i+1].max();ll=l[j:i+1].min();up=h[i]>=hh;dn=l[i]<=ll
            if up and not dn and dr!=1 or dn and not up and dr!=-1:
                if e is not None: swings.append(e)
                dr=1 if up else -1;e=i;cur=None;continue
            if dr==1 and h[i]>h[e] or dr==-1 and l[i]<l[e]:
                if cur is not None: log.append(('del',i,cur));arrows.pop()
                e=i;cur=None;continue
            if dr and cur is None and i>0:
                p=h[e] if dr==1 else l[e];b=p-dr*f*(R[e-1] if e>0 else np.nan)
                if (dr==-1 and A[i]-A[i-1]>tol and (not bo or c[i]>b)) or (dr==1 and A[i-1]-A[i]>tol and (not bo or c[i]<b)):
                    cur=(-dr,i,e,p,b);arrows.append(cur);log.append(('new',i,cur))
        return arrows,log,swings,(dr,e)
    minor=zig(lambda i: i-nmin+1 if i>=nmin-1 else None,0)
    major=zig(lambda i: min(int(np.searchsorted(t,t[i]-int(days*86400),'left')),max(i-minb+1,0)),minb)
    return minor,major,R
