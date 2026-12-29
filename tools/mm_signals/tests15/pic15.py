# v1.5's own table + lines at the end of the candles we have, against the original's pictures
import sys;from c15 import *
import t13
I=lambda ms:str(pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata'))[2:16]
WT={'15m':('MAIN BUY',3580,3567.927,3667.158,''),'30m':('MAIN BUY',3600,3567.927,3667.158,''),'1h':('MAIN BUY',3600,3567.927,3746.958,''),'2h':('Scanning',None,None,None,'BUY 3600.000 SL 3502.987 TP 3906.565 SL HIT'),
'3h':('MAIN BUY',3600,3426.802,3877.996,''),'4h':('MAIN BUY',3600,3426.802,3877.996,''),'1D':('Scanning',None,None,None,'SELL 4400.000 SL 4550.153 TP 4093.447 SL HIT'),'1W':('Wait MAIN SELL',5000,5602.228,3745.0,'SELL 4500.000 SL 4550.153 TP 4133.878 SL HIT'),
'1M':('Wait MAIN SELL',4000,5602.228,3833.352,'SELL 2000.000 SL 2075.285 TP 1836.101 TP HIT'),'3M':('Wait MAIN SELL',4000,None,None,'SELL 2000.000 SL 2075.285 TP 1795.171 TP HIT'),
'B30m':('MAIN BUY',45000,40810.63,53700.94,''),'B1h':('MAIN SELL',50000,50681.36,45536.75,''),'B4h':('MAIN BUY',50000,40810.63,62459.62,'')}
def one(k):
    if k[0]=='B':d=btc(k[1:]);sym='btc';now=None;t=k[1:]
    else:
        d=t13.dat(k,4500);sym='gold';t=k
        if k in('1M','3M'):                       # FxPro high of May 2023 is 2081.78, OANDA stayed about 2067
            for j in range(len(d.Hl)):
                if abs(d.Hl[j]-2081.78)<.2 and d.Cl[j]<2075:d.Hl[j]=2067.0;print('   (May 2023 high set to 2067)')
        MM.DAYS=D1 if k in('1W','1M','3M') else None
        n0=int(pd.Timestamp('2026-12-28 20:00',tz='UTC').value//10**6);now=n0 if k in('1D','1W','1M','3M') or d.TMl[-1]+d.cs*1000>n0 else None
    env=mkenv(d,{'iMin':40} if k=='3M' else {},sym,vis=(d.TMl[-min(150,len(d.TMl))],d.TMl[-1]),now=now,tick=SYM[sym][4]);run(env);g=env.g
    cell={q:(v['text'],v['tooltip']) for q,v in env.reg.objs['table'][0].d['cells'].items()}
    ln={o.d['text']:(o.d['x'],o.d['y']) for o in env.reg.objs['label'] if not o.dead and o.d['style'] in('left','right') and not isna(o.d['x'])}
    print('=====',k,'last candle',I(d.TMl[-1]));print('  original:',WT[k]);print('  v1.5    :',cell[(0,1)][0],'|',cell[(0,2)][0],'|',cell[(0,3)][0]);print('   hover  :',repr(cell[(0,1)][1]))
    print('   lines  :',{a:round(b[1],3) for a,b in ln.items()},{n:I(g[n].ln.d['x1']) for n in('rEn','rTp','rSl') if not isna(g[n].ln.d['x1'])},'SL style',g['rSl'].ln.d['style'],'band',not isna(g['bTp'].d['left']))
for k in sys.argv[1].split(','):one(k)
