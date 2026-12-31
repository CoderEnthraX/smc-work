# the same signals on 11 currency pairs (15m data 2004+; charts 15m 30m 1h 4h), pooled
import os,sys;os.environ['EXAM']='1';import study as Y;from study import *;import lib
def ser(name,sec):
    p=lib.data('EJ_%s:2000:2100'%name);com=lib.EJS[name][2];t=p['t'].astype(np.int64);k=1e3/np.median(p['c']);g=group(sec,t);s=np.r_[0,np.flatnonzero(np.diff(g))+1];e=np.r_[s[1:],len(t)]
    o,h,l,c=[p[x]*k for x in 'ohlc'];sp=(p['sp']+com)*k-.07;d=Y._lo(t);x=np.r_[np.flatnonzero(np.diff(d)),len(d)-1]
    return (t,o,h,l,sp,s,e,o[s],np.maximum.reduceat(h,s),np.minimum.reduceat(l,s),c[e-1]),(d[x],c[x])
sec=int(sys.argv[1]);nms=[n for n in lib.EJS if n!='XAUUSD' and os.path.exists(SP+'acc/ej/%s.npz'%n)];Ds=[piece(sec,*ser(n,sec)) for n in nms];print('=====',sec//60,'min',len(nms),'pairs');rng=np.random.default_rng(1)
f=pd.concat([random_(D,sec,'w50',rng) for D in Ds]);print('RANDOM  H0 same',line(f[f.h0==1]));print('RANDOM  H0 -   ',line(f[f.h0==-1]));print('RANDOM  H0+big ',line(f[(f.h0==1)&(f.big==1)]))
for st in('pull','leg'):
    for cf in('wma','prev','mm20_1','mm50_1','mm120_1'):
        f=pd.concat([run(D,cf,.5,st,sec).assign(p=n) for D,n in zip(Ds,nms)])
        for nm,m in(('H0 same',f.h0==1),('H0 -',f.h0==-1),('H0+H1',(f.h0==1)&(f.h1==1)),('H0+big',(f.h0==1)&(f.big==1))):print('%-5s%-8s%-8s'%(st,cf,nm),line(f[m]))
        a=f.assign(r=f.w2*3-1-f.cost).dropna(subset='r').groupby(['p','h0']).r.mean().unstack();print('      pairs where H0 same > H0 -:',int((a[1]>a[-1]).sum()),'of',len(a))
