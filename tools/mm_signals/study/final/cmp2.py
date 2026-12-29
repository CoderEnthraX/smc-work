"""my signals of the exam rule (Sunday week, repaired clock) against the separate program's files"""
from yr15 import *
import csv
def rd(p): 
    R=list(csv.DictReader(open(p)));return R
for nm,f in(('XK:2004-06:2011-04','gold_2004_2011'),('NEW','gold_2021_2026')):
    for th in(.37,.42):
        R=rd(f'../indep2/out_{f}_{th:.2f}.csv');T=walk_(nm,sig_(nm,'raw.5',RN,th,1.,1));B=tf(nm,900)
        def tt(s): return int(np.datetime64(s.replace('Z','').replace('+00:00','').strip().replace(' ','T'),'s').astype('int64')) if not s.replace('.','').lstrip('-').isdigit() else int(float(s))
        A={(tt(r['t_signal']),int(float(r['side']))):r for r in R};M={(int(t),int(d)):j for j,(t,d) in enumerate(zip(B['t'][T['i']],T['d']))}
        sh=0
        if not set(A)&set(M):
            for sh in(900,-900): 
                if set((a+sh,b) for a,b in A)&set(M): break
            A={(a+sh,b):r for (a,b),r in A.items()}
        both=set(A)&set(M);print(nm,th,'theirs',len(A),'mine',len(M),'same',len(both),'only theirs',len(set(A)-set(M)),'only mine',len(set(M)-set(A)),'shift',sh)
        bad=dict(entry=0,stop=0,r1=0,r2=0,r3=0,cost=0);mx=dict(entry=0.,stop=0.,cost=0.)
        for k in both:
            r=A[k];j=M[k];e=float(r['entry']);s=float(r['stop']);ms=T['x'][j]-T['d'][j]*T['risk'][j]
            bad['entry']+=abs(e-T['x'][j])>.011;mx['entry']=max(mx['entry'],abs(e-T['x'][j]));bad['stop']+=abs(s-ms)>.011;mx['stop']=max(mx['stop'],abs(s-ms));c=float(r['cost_r']) if r['cost_r'] not in('','nan') else np.nan
            if c==c: bad['cost']+=abs(c-T['c'][j])>2e-3;mx['cost']=max(mx['cost'],abs(c-T['c'][j]))
            for q,n in enumerate(('r1','r2','r3')):
                a=float(r[n]) if r[n] not in('','nan','None') else np.nan;b=T['r'][j,q];bad[n]+=not((np.isnan(a) and np.isnan(b)) or (not np.isnan(a) and not np.isnan(b) and np.sign(a)==np.sign(b)))
        print('   different values in the same signals:',bad,'largest price gaps',{k:round(float(v),4) for k,v in mx.items()})
        for lab,S_ in(('only theirs',sorted(set(A)-set(M))),('only mine',sorted(set(M)-set(A)))):
            for t,d in S_[:6]: print('     ',lab,np.datetime64(t,'s'),d,A.get((t,d),{}).get('score'))
