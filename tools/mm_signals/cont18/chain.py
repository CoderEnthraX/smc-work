# list of all CONT / MAIN trades of one rule on the plain candles (no noise)
from t3 import *
def chain(n,sp,q,frm,to='2026-12-29 23:50',seed=0):
    if n==240:b=load240(seed);p=b.p;N=len(b.c);sd,se,fr=major(b.h,b.l);i0=119
    else:b=engm.load(CH[n](),seed,FX.get(n),RGL[n]);p=b.p;N=len(b.c);sd,se,fr=p[0],p[1],p[6];i0=max(400,b.idx.searchsorted(T('2026-12-29 18:00'))-5000)
    ex=np.zeros(N);mx=np.zeros(N);ax=np.zeros(N);nx=np.zeros(N);ar=arrows(b.o,b.h,b.l,b.c,p[5],120,1);al=allow(b,sp);run2(b.o,b.h,b.l,b.c,sd,se,p[2],p[3],p[4],fr,i0,N-1,tuple(float(x) for x in q),al,ex,mx,ax,nx,ar)
    out=[];pe=0;pm=0;f=lambda i:b.idx[i].strftime('%d %H:%M')
    for i in range(b.idx.searchsorted(T(frm)),min(N,b.idx.searchsorted(T(to))+1)):
        if ex[i]!=pe:
            out.append((f(i),('CONT '+('BUY' if ex[i]>0 else 'SELL')+' from '+f(int(abs(ex[i]))-1)) if ex[i] else 'CONT ends'));pe=ex[i]
        if mx[i]!=pm:out.append((f(i),'MAIN %+d'%mx[i]));pm=mx[i]
    return out,b,ex,mx,ax,al,se,sd
if __name__=='__main__':
    q=(2,2,0,0,50,0,1,7,0,1,0,0,0)
    for n,frm in((5,'2026-12-28 09:00'),(3,'2026-12-29 07:00'),(1,'2026-12-29 08:00')):
        for nm,s in(('08:30-15:30',W('08:30','15:30','18:30','22:30')),('12:30-15:30',W('12:30','15:30','18:30','22:30')),('09:15-15:30',W('09:15','15:30','18:30','22:30'))):
            print(n,'m',nm,' | '.join(a+' '+b for a,b in chain(n,s,q,frm)[0]))
