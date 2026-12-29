from c17 import *
import mmrun
a=np.load('../eu/btcd.npy');a=a[np.argsort(a[:,0])];D=pd.DataFrame(a[:,1:5],columns=list('lhoc'),index=pd.to_datetime(a[:,0],unit='s'))
print(D.iloc[[0,-1]])
for k,f in(('1W','W-SUN'),('1M','MS')):
    g=D.resample(f,label='left',closed='right' if k=='1W' else 'left').agg({'o':'first','h':'max','l':'min','c':'last'})
    if k=='1W':g.index=g.index+pd.Timedelta(days=1)
    CS.setdefault(k,604800);T=g.index.as_unit('s').asi8;d=Data(CS[k],T,g.o.values,g.h.values,g.l.values,g.c.values)
    MM.DAYS=MM.Days(D.index.as_unit('s').asi8,D.h.values,D.l.values)
    env=mkenv(d,{},'btc',tick=.01,vis=(d.TMl[-100],d.TMl[-1]));run(env);c=env.reg.objs['table'][0].d['cells']
    print(k,len(g),'candles, last',g.index[-1])
    for q in sorted(c,key=lambda x:(x[1],x[0])):print('   ',q,repr(c[q]['text']),'|',repr(c[q].get('tooltip','')) if q in((0,1),(1,4)) else '')
    print('    entry lines',[env.g[x].lb.d['text'] for x in('rTp','rSl','rEn','rJh','rJl') if not isna(env.g[x].lb.d['x'])])
