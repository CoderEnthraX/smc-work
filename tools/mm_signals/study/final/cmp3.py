"""final design: my signals (fin.py) against the separate program's out3 files (RULE3.md)"""
import sys,csv,os
PR={'gold_2004_2011':'XK:2004-06:2011-04','gold_2021_2026':'NEW'}
from yr15 import *
from rules import rmax_,rmin_,edges
sg=lambda x:np.sign(np.nan_to_num(x))
for f,nm in PR.items():
    p=f'../indep2/out3_{f}.csv'
    if not os.path.exists(p): print('not there yet',p);continue
    R=list(csv.DictReader(open(p)));B=tf(nm,900);P,_,nd,_=parts_(nm,900);C=calm_(nm,14,250,900);y=year_(nm,900);y6=year_(nm,900,60);y12=year_(nm,900,120);d=sg(y);ok=(nd>=250)&(d!=0)
    ag=ok&(sg(y6)==d)&(sg(y12)==d);sc=score_(nm,'raw.5',RN,900);f8=np.clip(sc,-.5,.5);c=CL(nm,900);H=rmax_(c,50);L=rmin_(c,50);q=np.where(H>L,(B['c']-L)/np.maximum(H-L,1e-9)-.5,0)
    st=ag&(abs(y)>=.8)&(C<1)&(f8*d>=.37);T=walk_(nm,edges(ag&(q>=.4)&(d>0),ag&(q<=-.4)&(d<0),16),('low',100,0.),900);s=st[T['i']]
    def tt(z): z=z.strip().replace('Z','').replace('+00:00','').replace(' ','T');return int(np.datetime64(z,'s').astype('int64')) if '-' in z[1:] else int(float(z))
    A={(tt(r['t_signal']),int(float(r['side']))):r for r in R};M={(int(t),int(e)):j for j,(t,e) in enumerate(zip(B['t'][T['i']],T['d']))};both=[k for k in A if k in M]
    print(nm,'theirs',len(R),'mine',len(M),'same',len(both),'only theirs',len(set(A)-set(M)),'only mine',len(set(M)-set(A)))
    if len(set(A)^set(M)): print('  first differences',[(str(np.datetime64(k[0],'s')),k[1],'theirs' if k in A else 'mine') for k in sorted(set(A)^set(M))[:8]])
    bad={k:0 for k in('star','move60','move120','move250','pos50','score','calm','entry','stop','r1','r2','r3','cost')};g=dict.fromkeys(bad,0.)
    fl=lambda x:np.nan if x in('','nan','None') else float(x)
    for k in both:
        r=A[k];j=M[k];i=T['i'][j]
        for n,a,b,tol in(('star',fl(r['star']),float(s[j]),0),('move60',fl(r['move60']),y6[i],1e-6),('move120',fl(r['move120']),y12[i],1e-6),('move250',fl(r['move250']),y[i],1e-6),('pos50',fl(r['pos50']),q[i],1e-6),('score',fl(r['score']),sc[i],1e-6),('calm',fl(r['a14_over_a250']),C[i],1e-6),('entry',fl(r['entry']),T['x'][j],1e-6),('stop',fl(r['stop']),T['x'][j]-T['d'][j]*T['risk'][j],1e-6),('r1',fl(r['r1']),T['r'][j,0],1e-9),('r2',fl(r['r2']),T['r'][j,1],1e-9),('r3',fl(r['r3']),T['r'][j,2],1e-9),('cost',fl(r['cost_r']),T['c'][j],1e-4)):
            if np.isnan(a) and np.isnan(b): continue
            z=abs(a-b)
            if not z<=max(tol,1e-12): bad[n]+=1
            if z==z: g[n]=max(g[n],z)
    print('   different values:',bad);print('   largest gaps:',{k:float('%.2g'%v) for k,v in g.items()});print('   stars theirs',sum(int(float(A[k]['star'])) for k in both),'mine',int(sum(s[M[k]] for k in both)))
