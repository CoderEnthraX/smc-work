import e as E,c as C,numpy as np,types,pandas as pd
R=C.R
r5=E.D['5m'][0]
def agg(rule,off=None):
    d=pd.DataFrame(dict(o=r5.o,h=r5.h,l=r5.l,c=r5.c),index=r5.t.tz_convert('America/New_York').tz_localize(None))
    d=d.resample(rule,offset=off).agg(dict(o='first',h='max',l='min',c='last')).dropna()
    r=types.SimpleNamespace(t=pd.DatetimeIndex(d.index.tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')),**{k:d[k].values for k in 'ohlc'})
    pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc);r.ist=r.t.tz_convert('Asia/Kolkata').strftime('%d %b %H:%M');return r
if __name__=='__main__':
    for k,ru,of in(('15m','15min',None),('30m','30min',None),('1h','1h',None),('2h','2h','1h'),('4h','4h','1h')):
        r=agg(ru,of);S=R.states(r,k,tick=1e-5,pip=10);E.D[k]=(r,S);E.ATR[k]=np.array([r.tr[max(0,i-13):i+1].mean() for i in range(len(r.c))]);i=len(S)-1
        s=S[i];print(k,len(S),r.ist[i],'z',s['z'],'arm',s['arm'] and (*s['arm'][:2],r.ist[s['arm'][2]]),'maj',s['maj'][0],r.ist[s['maj'][1]],s['maj'][2],'min',s['mi'][0],r.ist[s['mi'][1]],s['mi'][2],'tp',s['ll']+.625*(s['hh']-s['ll']),'hh/ll',s['hh'],s['ll'],'last',s['last'])
        ev=[(r.ist[j],'BUY' if x['ar']+x['aj']>0 else 'SELL') for j,x in enumerate(S) if x['ar'] or x['aj']];print('   ',ev[-5:])
    # 15m state at 15:43 IST = last closed 15:15 candle
    r,S=E.D['15m'];
    for j in range(len(S)-16,len(S)):print('15m',r.ist[j],r.c[j],S[j]['z'],S[j]['arm'] and S[j]['arm'][:2],'tp %.5f'%(S[j]['ll']+.625*(S[j]['hh']-S[j]['ll'])))
    print('\nCONT: variants, all trades')
    V=[(7,.2,'atr'),(7,.35,'atr'),(7,.5,'atr'),(7,.5,'pip'),(7,1,'pip'),(7,2,'pip'),(6,.25,'atr')]
    for k in('1m','5m','15m','30m','1h'):
        for v in V:
            q=E.run(k,*v,'wick',1);cl=[z for z in q if z['res']!='open'];tp=sum(z['res']=='TP' for z in cl);sl=np.mean([abs(z['en']-z['sl'])*1e4 for z in cl]) if cl else 0
            pip=sum(z['d']*((z['tp'] if z['res']=='TP' else z['sl'])-z['en'])*1e4-1.0 for z in cl)
            print(k,v,'n',len(cl),'TP',tp,'win%% %.0f'%(100*tp/max(1,len(cl))),'avgSL %.1f'%sl,'net pips %.0f'%pip,'open',[(z['t'],z['d'],round(z['en'],5),round(z['sl'],5),round(z['tp'],5)) for z in q if z['res']=='open'])
