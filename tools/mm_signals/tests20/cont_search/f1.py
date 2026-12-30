from a3b import *
import itertools
x=patched();vol=pd.read_csv(F);vol.index=pd.to_datetime(vol.time,utc=True).dt.tz_convert('Asia/Kolkata');vol=vol.volume
POS={1:['29 13:33','30 01:14'],3:['29 21:00'],5:['29 18:25','29 22:05'],15:['30 01:00']};DIR={3:-1}
NEG={1:['29 13:%d'%m for m in range(27,33)]+['30 01:%02d'%m for m in range(9,14)],3:['29 20:06','29 20:09','29 20:12','29 20:15','29 20:57'],5:['29 18:15','29 18:20','29 21:55','29 22:00','29 22:30','29 22:35','29 22:40','29 22:45','29 22:50'],15:[]}
rows=[]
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
    for t,s in[(t,1) for t in POS[n]]+[(t,0) for t in NEG[n]]:
        i=y.index.get_loc(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'));rows.append(dict(n=n,t=t,y=s,**G.iloc[i].to_dict()))
D=pd.DataFrame(rows);D.to_pickle('f1.pkl');P=D[D.y==1];N=D[D.y==0];cols=[q for q in D.columns if q not in('n','t','y')]
R=[]
for q in cols:
    for s in(1,-1):
        th=(s*P[q]).min();bad=set(N.index[(s*N[q])>=th-1e-9]);R.append((len(bad),q,'>=' if s>0 else '<=',round(s*th,2),bad))
R.sort(key=lambda z:z[0]);print('negatives',len(N))
for z in R[:14]:print(z[0],z[1:4],[N.t[i]+'/%d'%N.n[i] for i in z[4]] if z[0]<9 else '')
C=[]
for a,b in itertools.combinations(R,2):
    k=len(a[4]&b[4]);
    if k<=2:C.append((k,a[1:4],b[1:4]))
C.sort(key=lambda z:z[0]);print(len(C))
for z in C[:25]:print(z)
print(P[['n','t','risk','body','clv','rsi14','c-ema20','vol20','c-minc5','low-minlow5']].round(2).to_string())
