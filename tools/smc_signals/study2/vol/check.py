"""1 separate recount from raw candles (pandas rolling); 2 do two volume feeds mark the same arrows; 3 one setting for all timeframes"""
import os,sys;os.environ['EXAM2']='1';from final import *;sys.path[:0]=['/tmp/claude-0/s/626716654269/scratchpad/acc'];import lib
def ser(nm,sec):d=lib.tf(nm,sec);return pd.Series(d['v'].astype(float),index=d['t'])
for sec,A in((300,('OLD','NEW')),(900,('XK:2004-06:2020-12','NEW')),(14400,('XK:2004-06:2020-12','NEW'))):
    v=pd.concat([ser(a,sec) for a in A]);o=pickle.load(open(SP+'gr%d.pk'%sec,'rb'));f,_=load(sec);bad=0
    for k,nm,g in pops(f):
        if (k,nm) not in o:continue
        for n,m,l in((5,50,1.3),(1,20,2.),(30,100,1.2),(12,137,1.7)):
            x=v.rolling(n).mean()/v.shift(n).rolling(m).mean();q=np.nan_to_num(x.values[g.i.values])>=l-1e-6;p=(n-1,m-20,int(round((l-1.2)*10)));z=o[k,nm];bad+=(q.sum()!=z['cnt'][p])|(abs(g.a.values[q].sum()-z['R'][p])>1e-6)|(g.w2.values[q].sum()!=z['W'][1][p])
    print('recount',sec,'wrong:',int(bad))
for sec in(900,3600,14400):
    a,b=ser('OLD',sec),ser('XK:2004-06:2020-12',sec)
    for n,m,l in((5,50,1.3),(2,50,1.5),(1,50,2.)):
        x,y=[(s.rolling(n).mean()/s.shift(n).rolling(m).mean()>=l) for s in(a,b)];j=a.index.intersection(b.index);x,y=x[j],y[j];print('feeds',sec,(n,m,l),'candles',len(j),'marked A %.1f%% B %.1f%%, of the A marks also B: %.0f%%'%(100*x.mean(),100*y.mean(),100*(x&y).sum()/x.sum()))
T={}
for s in(300,900,1800,3600,7200,10800,14400):
    O=pickle.load(open(SP+'gr%d.pk'%s,'rb'))
    for key in(('Minor BO1','all'),('Minor BO3','all'),('Major BO1','all'),('Pullback','all'),('Minor BO3','big trend with')):
        if key in O:
            o=O[key];ok=(o['cnt']>=o['mn'])&(o['N']-o['cnt']>=o['mn']);T.setdefault(key,{})[s]=(np.where(ok,o['t'],0),o)
for key,d in T.items():
    S=[s for s in d if s<=3600];tt=smooth(sum(d[s][0] for s in S)/len(S)**.5,np.ones(d[900][0].shape,bool));p=np.unravel_index(np.argmax(tt),tt.shape);print('ONE setting 5m-1h',key,int(NS[p[0]]),int(MS[p[1]]),LM[p[2]],'|',' '.join('%dm %d %+.2f/%+.2f'%(s//60,d[s][1]['cnt'][p],d[s][1]['R'][p]/max(1,d[s][1]['cnt'][p]),d[s][1]['base'][3]) for s in d))
    for s in S:                                       # chosen on the other timeframes only
        o=[x for x in S if x!=s];t2=smooth(sum(d[x][0] for x in o),np.ones(tt.shape,bool));q=np.unravel_index(np.argmax(t2),t2.shape);print('   without %dm: %d %d %.1f -> %+.2f against %+.2f'%(s//60,NS[q[0]],MS[q[1]],LM[q[2]],d[s][1]['R'][q]/d[s][1]['cnt'][q],d[s][1]['base'][3]))
