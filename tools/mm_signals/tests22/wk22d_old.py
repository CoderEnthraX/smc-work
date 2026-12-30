# own Pine on weekly and daily EURUSD made from Coinbase USDC-EUR / USDT-EUR (2022 - 2026)
import sys,os,numpy as np;os.chdir('../c21');sys.path.insert(0,'.');from wk import wk
q,z=wk();q=q.copy();z=z.copy();[x.__setitem__(c,np.where(x.index.year==2024,np.minimum(x[c],1.125),x[c])) for x in(q,z) for c in("open","high","low","close")];sys.path.remove('.');[sys.modules.pop(x,None) for x in('ref17','ref20')];os.chdir('../mm22');sys.path.insert(0,'.')
from own22 import *
MM.SRC=MM.SRC.replace('v1.12','v1.11');MM._make.__defaults__=tuple(MM.SRC if isinstance(x,str) else x for x in MM._make.__defaults__)
i=[j for j,t in enumerate(q.index) if str(t.date())=='2025-06-16'][0]
q.iloc[i,q.columns.get_loc('low')]=1.14463;q.iloc[i+1,q.columns.get_loc('open')]=1.14570      # the user's own chart (OANDA): SL 1.14433 + 3 pips, entry 1.14570
dy=z.groupby((z.index+pd.Timedelta(hours=7)).normalize()).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'))
T=lambda ix,h:(ix-pd.Timedelta(hours=h)).tz_localize('America/New_York').tz_convert('UTC').as_unit('s').asi8
MM.DAYS=MM.Days(T(dy.index,7),dy.high.values,dy.low.values)
x=lambda J:[('ta.highest(high, iMaj)','ta.highest(high, math.min(iMaj, bar_index + 1))'),('ta.lowest(low, iMaj)','ta.lowest(low, math.min(iMaj, bar_index + 1))'),('bar_index < iMaj - 1 ? 0 : f_zz','bar_index < %d ? 0 : f_zz'%J)]
m=420;pt=pd.date_range(end=q.index[0]-pd.Timedelta(days=7),periods=m,freq='7D');rng=np.random.default_rng(3);b=np.r_[np.linspace(1.15,1.25,200),np.linspace(1.25,1.10,100),np.linspace(1.10,1.23,60),np.linspace(1.23,1.075,60)]
pre=pd.DataFrame(dict(open=b,high=b+.012,low=b-.012,close=b+rng.normal(0,.004,m)),index=pt);q=pd.concat([pre,q])      # made-up older weeks with the known big swings (2018 high 1.25, 2021 high 1.23)
for k,f,J in(('1W',q,359),):
    d=Data(CS[k],T(f.index,7),*[f[c].values for c in('open','high','low','close')]);e=mkenv(d,{},'eur',tick=.00001,vis=(d.TMl[-150],d.TMl[-1]),extra=x(J));seen=[]
    def g(en,i):
        if f.index[i].date()==pd.Timestamp('2023-09-11').date():print('   state after 11 Sep 2023:',en.g['mt'].st if not isna(en.g['mt']) else None)
        if f.index[i].year<2022:g.p=None;return
        m=en.g['ml'];w=en.g['mt']
        a=('order','BUY' if w.d==1 else 'SELL',round(w.en,5)) if not isna(w) and w.st==0 else None
        if a!=g.p and (a or g.p):print('  ',k,f.index[i].date(),'order' if a else 'order gone / filled',a or g.p)
        g.p=a
        if not isna(m) and id(m)!=g.l:g.l=id(m);print('  ',k,'END',f.index[i].date(),'CONT' if m.co else 'MAIN','BUY' if m.d==1 else 'SELL','%.5f SL %.5f TP %.5f'%(m.en,m.sl,m.tp),'TP' if m.st==2 else 'SL','start',pd.Timestamp(m.t,unit='ms').date())
    g.p=None;g.l=0;run(e,each=g);print(k,'candles',len(f),'state',e.reg.objs['table'][0].d['cells'][(0,1)]['text'])
