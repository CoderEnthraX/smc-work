# own Pine on weekly and daily EURUSD made from Coinbase USDC-EUR / USDT-EUR (2022 - 2026)
import sys,os;os.chdir('../c21');sys.path.insert(0,'.');from wk import wk
q,z=wk();sys.path.remove('.');[sys.modules.pop(x,None) for x in('ref17','ref20')];os.chdir('../mm21');sys.path.insert(0,'.')
from own21 import *
dy=z.groupby((z.index+pd.Timedelta(hours=7)).normalize()).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'))
T=lambda ix,h:(ix-pd.Timedelta(hours=h)).tz_localize('America/New_York').tz_convert('UTC').as_unit('s').asi8
MM.DAYS=MM.Days(T(dy.index,7),dy.high.values,dy.low.values)
x=lambda J:[('ta.highest(high, iMaj)','ta.highest(high, math.min(iMaj, bar_index + 1))'),('ta.lowest(low, iMaj)','ta.lowest(low, math.min(iMaj, bar_index + 1))'),('bar_index < iMaj - 1 ? 0 : f_zz','bar_index < %d ? 0 : f_zz'%J)]
for k,f,J in(('1W',q,12),('1D',dy,359)):
    d=Data(CS[k],T(f.index,7),*[f[c].values for c in('open','high','low','close')]);e=mkenv(d,{},'eur',tick=.00001,vis=(d.TMl[-150],d.TMl[-1]),extra=x(J));seen=[]
    def g(en,i):
        m=en.g['ml'];w=en.g['mt']
        a=('order','BUY' if w.d==1 else 'SELL',round(w.en,5)) if not isna(w) and w.st==0 else None
        if a!=g.p and (a or g.p):print('  ',k,f.index[i].date(),'order' if a else 'order gone / filled',a or g.p)
        g.p=a
        if not isna(m) and id(m)!=g.l:g.l=id(m);print('  ',k,'END',f.index[i].date(),'CONT' if m.co else 'MAIN','BUY' if m.d==1 else 'SELL','%.5f SL %.5f TP %.5f'%(m.en,m.sl,m.tp),'TP' if m.st==2 else 'SL','start',pd.Timestamp(m.t,unit='ms').date())
    g.p=None;g.l=0;run(e,each=g);print(k,'candles',len(f),'state',e.reg.objs['table'][0].d['cells'][(0,1)]['text'])
