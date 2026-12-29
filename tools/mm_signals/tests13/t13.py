import sys;from t1 import *;import mmrun as MM
CS['3M']=7889400
R1=RR['1D'];MM.DAYS=MM.Days((pd.DatetimeIndex(R1.t).as_unit('s').asi8),R1.h,R1.l)
def dat(k,n):
    if k in RR:return mk(k,n)
    import pickle
    exec(open('../mm13_arrow2.py').read().split('# tf, dir')[0].replace("sys.path.insert(0,'.')","sys.path.insert(0,'../fit')").replace("'rr2.pkl'","'../fit/rr2.pkl'"),globals())
    if k=='3M':
        g=cand('1M');i=g.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=8);q=i.year*4+(i.month-1)//3
        x=g.assign(t=g.index).groupby(q).agg(t=('t','first'),o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'));T=pd.DatetimeIndex(x.t)
    else:
        x=cand(k);T=x.index
        if T.tz is None:T=T.tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC') if k=='30m' else (T+pd.Timedelta(hours=17)).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    CS.update({'30m':1800,'2h':7200,'3h':10800});x=x.iloc[-n:] if n else x;T=T[-len(x):]
    return Data(CS[k],pd.DatetimeIndex(T).as_unit('s').asi8,x.o,x.h,x.l,x.c)
if __name__=='__main__':
  I=lambda ms:str(pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata'))[2:16]
  for k in sys.argv[1].split(','):
    d=dat(k,3000);opn=k in('1D','1W','1M','3M');now=int(pd.Timestamp('2026-12-28 20:00',tz='UTC').value//10**6)
    env=make(d,{'iMin':40} if k=='3M' else {},vis=(d.TMl[-min(150,len(d.TMl))],d.TMl[-1]),now=now if opn or d.TMl[-1]+d.cs*1000>now else None)
    run(env);g=env.g;print('=====',k,len(d.Tl))
    print('arrows',[('B' if s.d==1 else 'S')+I(s.t)+('*' if (s.sb in g['mj'] or s.sb==g['zJ'].b) else '') for s in g['sg'][-6:]])
    for (c,r),v in sorted(env.reg.objs['table'][0].d['cells'].items(),key=lambda x:(x[0][1],x[0][0])):
        if r in(1,2,3) or r>3 : print('  ',(c,r),repr(v['text']),'|',repr(v['tooltip'])[:230] if r in(1,2,3) else '')
    for o in env.reg.objs['label']:
        if not o.dead and o.d['style'] in('left','right') and not isna(o.d['x']):print('   ',o.d['text'],round(o.d['y'],2),end=';')
    print();print('   lines from',{n:I(g[n].ln.d['x1']) for n in('rEn','rTp','rPh') if not isna(g[n].ln.d['x1'])})
