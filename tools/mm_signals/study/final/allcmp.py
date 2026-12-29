"""all my signals June 2005 - Dec 2026 against the independent program (seven parts, each counted only where it has its 250 days before)"""
import csv,numpy as np
Z=np.load('m17/mine_all.npz');u=lambda s:int(np.datetime64(s,'s').astype('int64'));f=lambda v:np.nan if v=='' else float(v)
n0=n1=0;sd=0;bad=[]
for n,a,b in(('gold_2004_2011','2005-06-01','2011-04-20'),('gold_p1','2011-05-01','2014-06-01'),('gold_p2','2014-06-01','2017-09-01'),('gold_p3','2017-09-01','2020-11-20'),('gold_p4','2020-11-20','2022-02-01'),('gold_2021_2026','2022-02-01','2026-10-02'),('gold_p5','2026-10-01','2026-12-30')):
    R=[r for r in csv.DictReader(open('../indep2/out3_%s.csv'%n)) if u(a)<=int(r['t_signal'])<u(b)];k=np.flatnonzero((Z['ts']>=u(a))&(Z['ts']<u(b)))
    his={int(r['t_signal']):r for r in R};mine={int(Z['ts'][i]):i for i in k};both=sorted(set(his)&set(mine));print(n,'mine',len(mine),'other',len(his),'same candle',len(both),'only mine',len(set(mine)-set(his)),'only other',len(set(his)-set(mine)))
    dif=dict(side=0,star=0,stop=0,entry=0,moves=0,score=0,calm=0,r1=0,r2=0,r3=0)
    for t in both:
        r=his[t];i=mine[t];side=1 if str(r['side']).upper() in('1','BUY') else -1
        dif['side']+=side!=Z['d'][i];dif['star']+=int(r['star'])!=int(Z['s'][i]);dif['stop']+=not abs(f(r['stop'])-Z['stop'][i])<1e-6;dif['entry']+=not abs(f(r['entry'])-Z['x'][i])<1e-6
        dif['moves']+=max(abs(f(r['move60'])-Z['y6'][i]),abs(f(r['move120'])-Z['y12'][i]),abs(f(r['move250'])-Z['y'][i]))>2e-6;dif['score']+=abs(f(r['score'])-Z['f'][i])>2e-6;dif['calm']+=abs(f(r['a14_over_a250'])-Z['C'][i])>2e-6
        for q in range(3):
            x=f(r['r%d'%(q+1)]);y=Z['r'][i][q]
            if not(np.isnan(x) and np.isnan(y)) and x!=y: dif['r%d'%(q+1)]+=1;bad.append((n,np.datetime64(t,'s'),side,q+1,x,y,f(r['entry']),f(r['stop'])))
    ss=[t for t in both if int(his[t]['star'])==1];print('   differences',dif,'| stars',len(ss),'sell stars',sum(Z['d'][mine[t]]<0 for t in ss),'won 1R',sum(Z['r'][mine[t]][0]>0 for t in ss if Z['d'][mine[t]]<0));n0+=len(both);sd+=sum(Z['d'][mine[t]]<0 for t in ss)
    for t in sorted(set(mine)^set(his))[:6]: print('   only one:',np.datetime64(t,'s'),'mine' if t in mine else 'other')
print('together',n0,'signals, sell stars',sd);[print('  result differs',*b) for b in bad[:8]]
