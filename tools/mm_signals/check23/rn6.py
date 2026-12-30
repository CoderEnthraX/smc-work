from rn5 import *
class G6(G5):
    def __call__(g,r,i,s):
        g.k=('sma',10,0,2*{1:.95,15:1.04}.get(r.n,1.));return G5.__call__(g,r,i,s)
Q=[('tol%s K%d/%d RA%d AB%d W%d'%(t/10,k,kc,ra,ab,w),dict(K=k,KC=kc,RA=ra,AB=ab,W=w,part=100.,gate=G6(t,None))) for t in(21,23,25,27,29) for k in range(1,9) for kc in range(1,8) for ab in(0,1) for ra in(0,1) for w in(0,1)]
if __name__=='__main__':
    s1.OPT[:]=[s1.OPT[0],s1.OPT[1]]+Q;t=time.time();table(seeds=2,must=(0,1),top=30);print(len(s1.OPT),round(time.time()-t))
