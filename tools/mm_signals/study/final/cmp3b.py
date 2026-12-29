import csv
from yr15 import *
from rules import rmax_,rmin_,edges
sg=lambda x:np.sign(np.nan_to_num(x));nm='XK:2004-06:2011-04'
R=list(csv.DictReader(open('../indep2/out3_gold_2004_2011.csv')));B=tf(nm,900);P,_,nd,_=parts_(nm,900);C=calm_(nm,14,250,900);y=year_(nm,900);y6=year_(nm,900,60);y12=year_(nm,900,120);d=sg(y);ok=(nd>=250)&(d!=0)
ag=ok&(sg(y6)==d)&(sg(y12)==d);c=CL(nm,900);H=rmax_(c,50);L=rmin_(c,50)
def run(eps):
    q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0);T=walk_(nm,edges(ag&(q>=.4-eps)&(d>0),ag&(q<=-.4+eps)&(d<0),16),('low',100,0.),900);return q,T
A={(int(r['t_signal']),int(r['side'])):r for r in R}
for eps in(0,1e-9,-1e-9):
    q,T=run(eps);M={(int(t),int(e)):j for j,(t,e) in enumerate(zip(B['t'][T['i']],T['d']))};print('border moved by',eps,'mine',len(M),'only theirs',len(set(A)-set(M)),'only mine',len(set(M)-set(A)))
q,T=run(0);M={(int(t),int(e)):j for j,(t,e) in enumerate(zip(B['t'][T['i']],T['d']))};ix={int(t):i for i,t in enumerate(B['t'])}
print('candles whose place is exactly 90 / 10 %% (to 1e-9): %d of %d'%((abs(abs(q)-.4)<1e-9).sum(),len(q)))
for k in sorted(set(A)^set(M))[:12]:
    i=ix[k[0]];print(np.datetime64(k[0],'s'),k[1],'theirs' if k in A else 'mine','q now %.17f before %.17f'%(q[i],q[i-1]),'c %.2f H %.2f L %.2f'%(B['c'][i],H[i],L[i]))
for k in A:
    if k in M:
        r=A[k];j=M[k]
        for n in(0,1,2):
            a=r[f'r{n+1}'];a=np.nan if a=='' else float(a);b=T['r'][j,n]
            if not(a==b or (a!=a and b!=b)): print('result differs',np.datetime64(k[0],'s'),k[1],n+1,'theirs',a,'mine',b,'entry',T['x'][j],'risk',repr(T['risk'][j]),r)
