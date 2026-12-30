import s1;from s1 import *
from srch3 import nice
class G:
    def __init__(g,tol,body=1,sm=1.0,cap=None):g.tol,g.body,g.sm,g.cap=tol,body,sm,cap
    def __call__(g,r,i,s):
        st=nice(2*r.T10[i]*g.sm*1e-5)*1e5;c=r.c[i];q=math.floor(s*c/st+1e-6)*st*s   # nearest RN on the far side of the close
        w=r.l[i] if s==1 else r.h[i]
        if s*(w-q)>g.tol+1e-6:return False
        if g.cap and i+1<len(r.c) and s*(r.o[i+1]-w)+30>g.cap:return False
        return True
S1=[]
for tol in(0,10,15,20,25,30,40):
  for cap in(None,200,250):
    for k,kc in((1,1),(2,2),(3,3),(4,4),(5,5),(6,6),(7,7),(8,8),(10,5),(10,10)):
      for ra in(0,1):
        for part in(50.,100.):
          for ab in(0,1):S1.append(('tol%s cap%s K%d/%d RA%d AB%d part%d'%(tol/10,cap,k,kc,ra,ab,part),dict(K=k,KC=kc,RA=ra,AB=ab,part=part,gate=G(tol,cap=cap))))
s1.OPT[:]=[s1.OPT[0],s1.OPT[1]]+S1
if __name__=='__main__':
    t=time.time();table(seeds=2,must=(0,1),top=30);print(len(s1.OPT),round(time.time()-t))
