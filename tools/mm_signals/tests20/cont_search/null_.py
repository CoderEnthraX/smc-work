from a3b import *
import itertools
x=patched();vol=pd.read_csv(F);vol.index=pd.to_datetime(vol.time,utc=True).dt.tz_convert('Asia/Kolkata');vol=vol.volume
POS={1:['29 13:33','30 01:14'],3:['29 21:00'],5:['29 18:25','29 22:05'],15:['30 01:00']};DIR={3:-1}
NEG={1:['29 13:31','29 13:32','30 01:13'],3:[],5:['29 21:50','29 21:55','29 22:00','29 22:50'],15:['30 00:45']}
rows=[];GG={}
for n in(1,3,5,15):
    y=agg(x,n).iloc[-3000:];d=DIR.get(n,1);V=vol.groupby(vol.index.floor(f'{n}min')).sum().reindex(y.index).fillna(0) if n>1 else vol.reindex(y.index).fillna(0)
    o,h,l,c=[(y[q]*1e5).round() for q in('open','high','low','close')]
    if d<0:o,h,l,c=-o,-l,-h,-c
    pc=c.shift();tr=pd.concat([h,pc],axis=1).max(axis=1)-pd.concat([l,pc],axis=1).min(axis=1);atr=tr.rolling(14).mean();G={}
    G['risk']=c-l+30;G['body']=(c-o)/atr;G['rng']=(h-l)/atr;G['clv']=(c-l)/(h-l).clip(lower=1);G['lowwick']=(np.minimum(o,c)-l)/atr;G['upwick']=(h-np.maximum(o,c))/atr;G['tr/atr']=tr/atr;G['atr']=atr
    for k in(1,2,3,5,8,13,20,50):G['chg%d'%k]=(c-c.shift(k))/atr;G['low-minlow%d'%k]=(l-l.shift().rolling(k).min())/atr;G['c-minc%d'%k]=(c-c.shift().rolling(k).min())/atr;G['h-maxh%d'%k]=(h-h.shift().rolling(k).max())/atr;G['c-prevlow%d'%k]=(c-l.shift().rolling(k).min())/atr
    for k in(2,3,5,7,9,14,21):
        dd=c.diff();u=dd.clip(lower=0).ewm(alpha=1/k,adjust=False).mean();w=(-dd).clip(lower=0).ewm(alpha=1/k,adjust=False).mean();G['rsi%d'%k]=100-100/(1+u/w);G['drsi%d'%k]=G['rsi%d'%k].diff()
        G['stoch%d'%k]=(c-l.rolling(k).min())/(h.rolling(k).max()-l.rolling(k).min()).clip(lower=1)
    for k in(5,8,9,10,13,14,20,21,34,50,100,200):
        for q,m in(('ema',c.ewm(span=k,adjust=False).mean()),('sma',c.rolling(k).mean())):G[f'c-{q}{k}']=(c-m)/atr;G[f'{q}{k}slope']=m.diff()/atr
    for k in(5,10,20,50):G['vol%d'%k]=V/V.rolling(k).mean()
    for k in(5,10,20,50):G['atr/%d'%k]=atr/tr.rolling(k*3).mean();G['dn%d'%k]=(c<o).rolling(k).sum()
    G['streak']=(np.sign(c-o)).rolling(3).sum();G['hod']=pd.Series(y.index.minute,index=y.index);G=pd.DataFrame(G)
    GG[n]=G
    for t,s in[(t,1) for t in POS[n]]+[(t,0) for t in NEG[n]]:
        i=y.index.get_loc(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'));rows.append(dict(n=n,t=t,y=s,**G.iloc[i].to_dict()))

g=np.random.default_rng(1);cnt=[]
for k in range(300):
    P=[];N=[]
    for n,np_,nn in((1,2,[2,1]),(3,1,[0]),(5,2,[0,4]),(15,1,[1])):
        A=GG[n].values
        for q in range(np_):
            i=g.integers(300,len(A));P.append(A[i])
            for z in range(nn[q]):N.append(A[i-1-z])
    P=np.array(P);N=np.array(N);a=((N>=P.min(axis=0)-1e-9).sum(axis=0));b=((N<=P.max(axis=0)+1e-9).sum(axis=0));cnt.append(((a==0).sum()+(b==0).sum(),(a<=1).sum()+(b<=1).sum()))
cnt=np.array(cnt);print('random triggers: runs with a perfect single feature %.0f%%, mean number %.1f; <=1 miss %.0f%% mean %.1f'%((cnt[:,0]>0).mean()*100,cnt[:,0].mean(),(cnt[:,1]>0).mean()*100,cnt[:,1].mean()))
