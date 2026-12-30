import rn2;from rn2 import *
class G2(G):
    def __init__(g,tol,cap=None,prev=1,sm=1.0,close=0):G.__init__(g,tol,1,sm,cap);g.prev=prev;g.cl=close
    def __call__(g,r,i,s):
        st=nice(2*r.T10[i]*g.sm*1e-5)*1e5;c=r.c[i];q=math.floor(s*c/st+1e-6)*st*s;w=r.l[i] if s==1 else r.h[i]
        if s*(w-q)>g.tol+1e-6:return False
        if g.prev==1 and s*(r.c[i-1]-q)<=1e-6:return False
        if g.prev==2 and s*(r.o[i]-q)<=1e-6:return False
        if g.cap and i+1<len(r.c) and s*(r.o[i+1]-w)+30>g.cap:return False
        return True
Q=[]
for tol in(20,23,25,27,30):
  for k in(1,2,3,4,5,6,7,8):
    for kc in(1,2,3,4,5,6,7,8):
      if kc>k:continue
      for ab in(0,1):
        for ra in(0,1):
          for pv in(0,1,2):Q.append(('tol%s K%d/%d RA%d AB%d prev%d'%(tol/10,k,kc,ra,ab,pv),dict(K=k,KC=kc,RA=ra,AB=ab,part=100.,gate=G2(tol,None,pv))))
s1.OPT[:]=[s1.OPT[0],s1.OPT[1]]+Q
if __name__=='__main__':
    t=time.time();table(seeds=2,must=(0,1),top=25);print(len(s1.OPT),round(time.time()-t))
