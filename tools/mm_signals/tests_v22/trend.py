# trend signals of the file's own Pine against the study: the saved signal list (15m) or the rule written with pandas (other charts)
from run2 import *
import time
LV={'Strict':(1.,.37),'Medium':(1.2,.37),'Loose':(1.2,.2)};MO=['Strict']
_D=cand(86400);MM.DAYS=MM.Days(np.asarray(_D[0]),np.asarray(_D[2]),np.asarray(_D[3]))
def table(sec):
    q=rows();src=open('/home/user/smc-work/tools/mm_signals/study/final/separate_program/rule_b.py').read();t=q['t']
    if sec>3600:                              # 4h candles start 17:00 New York
        w=nyw(t).total_seconds().values.astype(np.int64);k=t-w%sec if sec<=86400 else pd.Series(t).groupby(w//sec).transform('first').values;src=src.replace("df['q'] = df['t'] // 900","df['q'] = KEY").replace("c['t'] = c['q'] * 900","c['t'] = c['q']")
    else:k=None;src=src.replace('900',str(sec))
    G=dict(KEY=k,__name__='x');exec(src,G);c,d=G['table'](q);lc=np.log(d['close']);ch=lc.diff().abs();s=1.2533*ch.rolling(60).mean().shift(1);x=np.log(c['c'])
    for n in(60,120,250):c['m%d'%n]=((x-c['day'].map(lc.shift(n)))/(c['day'].map(s)*n**.5)).where(c['closed']>=250)
    H=c['h'].rolling(50).max();L=c['l'].rolling(50).min();c['pos']=np.where(H>L,(c['c']-L)/(H-L)-.5,0);M=c[['m60','m120','m250']]
    c['B']=M.gt(0).all(axis=1)&(c['pos']>=.4-1e-9);c['S']=M.lt(0).all(axis=1)&(c['pos']<=-.4+1e-9)
    for sd,nm in((1,'SB'),(-1,'SS')):c[nm]=(c.m250.abs()>=.8)&(c.calm<LV[MO[0]][0])&(c.score*sd>=LV[MO[0]][1])
    return c
def signals(c,f,e):                           # from candle f on (the state of f itself makes no signal)
    out=[]
    for sd,nm in((1,'B'),(-1,'S')):
        on=c[nm].values;last=None
        for i in range(f+1,e):
            if on[i] and not on[i-1] and (last is None or i-last>=16):out.append((i,sd));last=i
    return sorted(out)
def go(sec,a,n,rq,ov=None):
    st=sec;c=table(st);d,i0=win(sec,a,n);env=make2(d,dict(xTr=True,xSt=True,xTa=True,xTb=True,xSr=MO[0],**(ov or {})),rq);first=[];ok=[0,0];T=c['t'].values
    def each(e,i):
        g=e.g
        if g['vOk'] and not first:first.append(int(np.searchsorted(T,int(g['cT'])//1000)))
        if g['vOk']:                          # every value after every candle
            j=int(np.searchsorted(T,int(g['cT'])//1000));q=c.iloc[j] if ok[0]%37==0 or not first else None;ok[0]+=1
            if q is not None and (abs(g['vM']-q.m250)>1e-6 or abs(g['vC']-q.calm)>1e-6 or abs(g['vS']-q.score)>1e-6 or abs(g['vP']-q['pos'])>1e-6):ok[1]+=1;ok[1]<4 and print('VAL',i,g['vM'],q.m250,g['vC'],q.calm,g['vS'],q.score,g['vP'],q['pos'])
    got=[]
    def each2(e,i):
        n0=len(got);each(e,i)
        if e.g['tg'] and (not got or e.g['tg'][-1].t!=got[-1][3]):
            x=e.g['tg'][-1];got.append((int(e.g['cT'])//1000,x.d,bool(x.st),x.t,x.r.en,x.r.sl))
    al=run(env,each=each2);last=int(np.searchsorted(T,int(env.g['cT'])//1000));sg=signals(c,first[0],last+1);W=[]
    for i,sd in sg:
        lo=c.l.values[max(0,i-99):i+1].min();hi=c.h.values[max(0,i-99):i+1].max();W.append((int(T[i]),sd,bool(c['SB' if sd==1 else 'SS'].values[i]),lo if sd==1 else hi))
    nx={int(x):k for k,x in enumerate(d.Tl)};bad=0
    if len(W)!=len(got):bad+=abs(len(W)-len(got));print('COUNT',len(W),len(got),W[:2],got[:2])
    for w,g_ in zip(W,got):
        k=int(np.searchsorted(d.T,w[0]))+1
        if w[:3]!=g_[:3] or abs(w[3]-g_[5])>1e-6 or d.TMl[k]!=g_[3] or abs(d.Ol[k]-g_[4])>1e-6:bad+=1;bad<4 and print('SIG',w,g_,d.TMl[k])
    lb=[o for o in env.reg.objs['label'] if o.d['yloc'] in('below','above')];na_=[a for _,a in al if 'TREND' in str(a)]
    m15=0;hv=[o for o in lb if o.d.get('text')=='Strong'];tt=0
    for o in lb:
        x=str(o.d['tooltip']);k=d.TMl.index(o.d['x']);j=int(np.searchsorted(T,d.T[k]));sd=1 if o.d['yloc']=='below' else -1;q=c.iloc[j];st=abs(q.m250)>=.8;p=q.score*sd
        w=None if o.d.get('text')!='Strong' else 'passes Strict' if q.calm<1 and p>=.37 else 'passes Medium, not Strict' if p>=.37 else 'passes only Loose'
        if (w is None and 'Strong rule' in x) or (w and not x.endswith('Strong rule: '+w)):tt+=1
    cl=env.reg.objs['table'][0].d['cells'];q=c.iloc[last];dr=1 if (q[['m60','m120','m250']]>0).all() else -1 if (q[['m60','m120','m250']]<0).all() else 1 if q.m250>=0 else -1
    miss=('' if (q[['m60','m120','m250']]*dr>0).all() else ' Trend')+('' if dr*q['pos']>=.4-1e-9 else ' Timing')+('' if dr*q.m250>=.8 else ' Year')+('' if q.calm<LV[MO[0]][0] else ' Calm')+('' if dr*q.score>=LV[MO[0]][1] else ' Place');h=cl[(0,7)]['text']
    if (miss and not h.endswith('Missing:'+miss)) or (not miss and 'All 5' not in h) or MO[0] not in cl[(0,11)]['tooltip'] or ('below %.2f'%LV[MO[0]][0]) not in cl[(0,11)]['tooltip'] or ('at least %d%%. SELL: at most %d%%'%((87,13) if LV[MO[0]][1]==.37 else (70,30))) not in cl[(0,12)]['tooltip']:tt+=1;print('TABLE',h,miss,cl[(0,11)]['tooltip'],cl[(0,12)]['tooltip'])
    bad+=tt
    if sec==900 and MO[0]=='Strict':                              # and the study's own list
        z=pd.read_csv(S_+'indep2/out3_gold_2021_2026.csv');z=z[(z.t_signal>W[0][0])&(z.t_signal<=W[-1][0])] if W else z[:0];sset={x[0]:x for x in got};q=[(int(a),int(b),bool(s_),en,sl) for a,b,s_,en,sl in z[['t_signal','side','star','entry','stop']].values]
        mis=[x for x in q if x[0] not in sset or sset[x[0]][1]!=x[1] or sset[x[0]][2]!=x[2] or abs(sset[x[0]][4]-x[3])>1e-6 or abs(sset[x[0]][5]-x[4])>1e-6];m15='study list %d, missing / different %d %s'%(len(q),len(mis),mis[:2])
    print(MO[0],'texts wrong',tt,'%5ds %s %d candles: signals %d (strong %d, sells %d) wrong %d | value checks %d wrong %d | marks %d alerts %d | %s'%(sec,a,n,len(W),sum(w[2] for w in W),sum(w[1]<0 for w in W),bad,ok[0]//37+1,ok[1],len(lb),len(na_),m15),flush=True)
    return bad+ok[1],env
R_=[(900,'2022-05-02',6000),(900,'2023-11-01',6000),(900,'2025-01-20',7000),(900,'2026-01-05',7000),(300,'2024-03-01',7000),(60,'2024-04-01',9000),(60,'2022-06-27',9000),(1800,'2024-01-01',7000),(3600,'2022-03-01',7000),(14400,'2022-02-01',6500),(300,'2022-09-01',7000),(180,'2025-04-07',8000),(86400,'2021-02-01',1450),(604800,'2021-01-10',298),(300,'2025-01-20',9000),(180,'2024-03-01',9000),(7200,'2023-01-02',7000)]
if __name__=='__main__':
    MO[0]=sys.argv[2]
    for j in map(int,sys.argv[1].split(',')):
        t0=time.time();rq=Req(cand(86400),None,'1W' if R_[j][0]>86400 else None);go(*R_[j],rq);print('  secs %.0f'%(time.time()-t0))
