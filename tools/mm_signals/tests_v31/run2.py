# runs v2.0 (its own Pine) on given candles; the two extra requests get the file's own f_tc / f_dd, run on 15m and daily candles. Work folder: scratchpad/mmv2
import sys,os,pandas as pd,numpy as np
S_='/tmp/claude-0/s/626716654269/scratchpad/';sys.path.insert(0,S_+'mm31');os.chdir(S_+'mm31')
import mmrun as MM;from mmrun import *
B=MM.B;V2='/home/user/smc-work/Major_Minor_Signals_by_EnthraX_v3.1.txt';V1=V2.replace('v3.1','v2.2')
ALL=dict(xSr=os.environ.get('LV','Strict'),xEw=True,xTr=True,xSt=True,xTl=True,xTb=True,xTa=True,xMr=True,xMc=True,xOp=True,xBo=True,xAc=True)
XT=[]                                         # planted mistakes (text pairs)
def nyw(t):return (pd.DatetimeIndex(pd.to_datetime(np.asarray(t),unit='s',utc=True)).tz_convert('America/New_York').tz_localize(None)-pd.Timestamp('1970-01-04 17:00'))
def agg(t,o,h,l,c,sec):                       # candles; 4h and 1D from 17:00 New York
    t=np.asarray(t)
    if sec<=3600:k=t//sec;T=k*sec
    else:
        w=(nyw(t).total_seconds().values).astype(np.int64);k=w//sec;T=None
    i0=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]);e=np.r_[i0[1:],len(k)]-1
    if T is None:T=t-(w-k*sec)
    return T[i0],np.asarray(o)[i0],np.maximum.reduceat(h,i0),np.minimum.reduceat(l,i0),np.asarray(c)[e]
def week(env):
    env.g['timeframe'].main_period='X';env.g['label'].style_circle='circle';env.g['str'].replace_all=lambda a,b,c:a.replace(b,c)
    d=env.data
    if not hasattr(d,'wk'):d.wk=(nyw(d.T)//pd.Timedelta(days=7)).tolist();d.dy=(nyw(d.T)//pd.Timedelta(days=1)).tolist()
    import math as _q;env.g['math'].log=lambda x:NAN if isna(x) or x<=0 else _q.log(x);env.g['math'].sqrt=_q.sqrt
    env.g['timeframe'].change=lambda x:env.i>0 and ((d.wk[env.i]!=d.wk[env.i-1]) if x=='1W' else (d.dy[env.i]!=d.dy[env.i-1]))
def src2():
    s=open(V2,encoding='utf-8').read()
    for a,b in XT:
        assert s.count(a)>=1,a;s=s.replace(a,b)
    return s
def mini(fn,cs,t,o,h,l,c,names,mp=None):              # one function of the file on its own candles: values after every candle
    s=src2();i=s.index(fn+'() =>');body=(s[s.index('f_fz(float'):s.index('// the closed days')]+'\n' if fn=='f_dd' else '')+s[i:s.index('\n\n',i)]
    f=S_+'mm31/_mini_%d.txt'%os.getpid();open(f,'w').write('//@version=6\nindicator("x")\n'+body+'\n\n['+', '.join(names)+'] = '+fn+'()\n')
    d=Data(cs,t,o,h,l,c);env=MM._make(d,{},src=f);os.remove(f);week(env)
    if mp:env.g['timeframe'].main_period=mp;env.g['timeframe'].in_seconds=lambda *a:604800 if a else cs
    out=[]
    MM.run(env,each=lambda e,k:out.append([e.g[x] for x in names]));return out
NT=['cT','cC','c5h','c5l','cSh','cSl','cDh','cDl','cWh','cWl'];ND0=['k60','k12','k25','kS','kCa','kAh','kAl','kBh','kBl','kCh','kCl','kDh','kDl','kEh','kEl','kFh','kFl'];ND=ND0+['kWh','kWl']
class Req:                                    # values of the two requests for a chart; days / m15 = (t,o,h,l,c)
    def __init__(s,days,m15=None,mp=None):
        s.dk=(nyw(days[0])//pd.Timedelta(days=1)).values;s.dv=mini('f_dd',86400,*days,ND,mp)
def make2(d,ov=None,rq=None,extra=(),src=V2,**k):
    a1='request.security(syminfo.tickerid, sTf, f_tc(), lookahead = barmerge.lookahead_on)';a2='request.security(syminfo.tickerid, sDf, f_dd(), lookahead = barmerge.lookahead_on)'
    x=[(a1,'f_tc()'),(a2,'f_dd()' if rq is None else 'ddq()')] if src.endswith('v2.0.txt') else [] if 'v1.' in src else (list(XT) if src==V2 else [])+[(a2,'f_dd()' if rq is None else 'ddq()')]
    env=MM.make(d,ov,src=src,extra=x+list(extra),**k);week(env);env.g['str'].upper=lambda q:q.upper();env.g['label'].style_diamond='diamond'
    if rq is not None:
        dy=(nyw(d.T)//pd.Timedelta(days=1)).values;j=np.searchsorted(rq.dk,dy)
        n_=17 if src.endswith('v2.0.txt') else 19;env.g['ddq']=lambda:rq.dv[j[env.i]][:n_]
    return env
_G={}
def rows():
    if 'r' not in _G:
        z=np.load(S_+'indep2/gold_2021_2026.npz');_G['r']={k:z[k] for k in 'tohlc'}
    return _G['r']
def cand(sec):
    if sec not in _G:q=rows();_G[sec]=agg(*(q[x] for x in 'tohlc'),sec)
    return _G[sec]
def win(sec,a,n):
    c=cand(sec);i=int(np.searchsorted(c[0],pd.Timestamp(a,tz='UTC').timestamp()));return Data(sec,*[x[i:i+n] for x in c]),i
