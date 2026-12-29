# why does "02-05 + 08-12 without a day end" fail? all CONT / MAIN trades of the last days in many noisy versions, counted
from eng4 import *
from t5 import W
from collections import Counter
def runs(n,sp,q,DE=0,PM=0,seeds=range(1,41)):
    out=[]
    for s in seeds:
        if n==240:b=load240(s);p=b.p;N=len(b.c);sd,se,fr=major(b.h,b.l);i0=119
        else:b=engm.load(CH[n](),s,FX.get(n),RGL[n]);p=b.p;N=len(b.c);sd,se,fr=p[0],p[1],p[6];i0=max(400,N-5600)
        ex=np.zeros(N);mx=np.zeros(N);ax=np.zeros(N);nx=np.zeros(N);ar=arrows(b.o,b.h,b.l,b.c,p[5],120,1);al=allow(b,sp);run3(b.o,b.h,b.l,b.c,sd,se,p[2],p[3],p[4],fr,i0,N-1,tuple(float(x) for x in q),al,ex,mx,ax,nx,ar,newday(b),DE,PM);out.append((b,ex,mx))
    return out
def trades(b,ex,mx,frm):
    f=lambda i:b.idx[i].strftime('%d %H:%M');T_=[];i=b.idx.searchsorted(T(frm));N=len(ex)
    while i<N:
        if ex[i]!=0:
            j=i
            while j+1<N and ex[j+1]==ex[i]:j+=1
            T_.append(('CONT %+d'%np.sign(ex[i]),f(int(abs(ex[i]))-1),f(j)));i=j+1
        elif abs(mx[i])==2:
            j=i
            while j+1<N and mx[j+1]==mx[i]:j+=1
            T_.append(('MAIN %+d'%np.sign(mx[i]),f(i),f(j)));i=j+1
        else:i+=1
    return T_
if __name__=='__main__':
    q=(2,2,0,1,50,0,1,7,0,1,0,0,0)
    for n,frm in((5,'2026-12-24 12:00'),(3,'2026-12-24 12:00'),(1,'2026-12-28 12:00')):
        for DE in(0,1):
            R=runs(n,W('02:00','05:00','08:00','12:00'),q,DE);C=Counter(t for r in R for t in set(trades(*r,frm)))
            print('=====',n,'m day end',DE);print('  '+' | '.join('%s %s..%s: %d'%(*k,v) for k,v in sorted(C.items(),key=lambda x:x[0][1]) if v>=6))
