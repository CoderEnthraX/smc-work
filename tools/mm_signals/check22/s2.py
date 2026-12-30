import s1
from s1 import *
def F(r):
    if hasattr(r,'FF'):return r.FF
    if not hasattr(r,'at'):r.at=pd.Series(r.tr).rolling(14).mean().values
    S=pd.Series;o,h,l,c=r.o,r.h,r.l,r.c;m=S(c).shift().rolling(14).mean().values;D={}
    N=np.arange(len(c));near=np.abs(np.where(r.sd==1,l-l[r.se],h[r.se]-h));age=N-r.se;ps=np.r_[r.se[0],r.se[:-1]];pp=np.where(r.sd==1,l[ps],h[ps])
    for d in(1,-1):
        A=d*(c-m)<0;w=(l,h)[d==-1]
        for nm,v in dict(n3=near<=3,n6=near<=6,n10=near<=10,a3=near<=.3*r.at,a6=near<=.6*r.at,f0=age==0,f1=age<=1,f2=age<=2,f3=age<=3,all=age>=0).items():
            for x,q in dict(z=True,avg=A,adv=d*(c-o)<0,shut=d*(c-(o+0))<0).items():
                if x!='shut':D.setdefault(nm+'+'+x,{})[d]=v&q
            D.setdefault(nm+'|half1',{})[d]=v|((r.H-r.L>0)&(age>8)&(near<=.05*(r.H-r.L)))
        for W in(8,10,14,20,30,50):
            q=(S(l).rolling(W).min().values if d==1 else S(h).rolling(W).max().values);t0=np.abs(w-q)
            for nm,v in dict(p0=t0<=1,p3=t0<=3,p6=t0<=6,a3=t0<=.3*r.at,a6=t0<=.6*r.at).items():
                D.setdefault('L%d_%s'%(W,nm),{})[d]=v;D.setdefault('L%d_%s+avg'%(W,nm),{})[d]=v&A
            rec=S((t0<=1).astype(float)).rolling(2).max().values>0;D.setdefault('L%d_last2'%W,{})[d]=rec
    r.FF=D;return D
class G:
    def __init__(s,k):s.k=k
    def __call__(s,r,i,d):return bool(F(r)[s.k][d][i])
names=list(F(load2(240,1)))
OPT=s1.OPT;OPT[:]=[('v1.10',dict(K=7,KC=7,RA=0)),('K10 KC6 n6',dict(K=10,KC=6,RA=0,AB=0,npip=.6))]+[('K%d KC%d AB%d %s'%(k,kc,ab,a),dict(K=k,KC=kc,RA=0,AB=ab,gate=G(a))) for k in(5,10) for kc in(5,6,8) for ab in(0,1) for a in names]
if __name__=='__main__':
    t=time.time();M=table(seeds=2,top=14,must=(0,1));q=M.sum(1)
    print(len(OPT),round(time.time()-t));b=M.max(0);print('never right by any rule:',[ST[i][:3]+ST[i][4:] for i in np.where(b<.5)[0]])
