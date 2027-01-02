"""signal tables with ~45 readings of the signal candle. python3 ev.py sec  -> ev<sec>.pkl ; signals: smc = pullback (v2.1), mm = Minor arrow (v1.12+), rnd = random candle in the structure trend"""
import os,sys;os.environ['EXAM2']='1';SP='/tmp/claude-0/s/626716654269/scratchpad/';sys.path[:0]=[SP+'st31',SP+'best',SP+'acc']
import numpy as np,pandas as pd,lib,eng as E,steng as T,study as Y
MK=None
def series(sec):
    r=[]
    for nm in([MK] if MK else ['OLD','NEW'] if sec<900 else ['XK:2004-06:2020-12','NEW']):
        b=dict(lib.data(nm));d=dict(lib.tf(nm,sec));DD=None
        if MK:       # other market: prices scaled to about 1000, cost = its spread + commission
            k=1e3/np.median(b['c']);com=lib.EJS[nm[3:].split(':')[0]][2];b.update({q:b[q]*k for q in 'ohlc'});d.update({q:d[q]*k for q in 'ohlc'});b['sp']=(b['sp']+com)*k-.07;e=Y._lo(b['t']);x=np.r_[np.flatnonzero(np.diff(e)),len(e)-1];DD=(e[x],b['c'][x])
        d['DD']=DD;r.append(((b['t'],*(b[k].astype(float) for k in('o','h','l')),b['sp'].astype(float),d['i0'],d['i1'],d['o'],d['h'],d['l'],d['c']),d))
    return r
roll=lambda x,n:pd.Series(x).rolling(n).mean().values
def readings(D,d):
    """direction free or signed (name ends with _s: multiplied with the trade direction)"""
    o,h,l,c=D['P'][7:];v=d['v'];n=len(c);at=D['at'];F={};S=pd.Series;r=h-l+1e-9
    F['vol now / 14']=v/np.r_[np.nan,roll(v,14)[:-1]]
    F['vol last 5 / 50']=roll(v,5)/np.roll(roll(v,50),5)
    F['vol biggest of 5 / 50']=S(v).rolling(5).max().values/np.roll(roll(v,50),5)
    sl=(d['ny']%86400)//d['sec'];F['vol now / same hour 20 days']=v/S(v).groupby(sl).transform(lambda x:x.shift().rolling(20).mean()).values
    F['vol z-score 50']=((S(v)-S(v).rolling(50).mean())/S(v).rolling(50).std()).values
    clv=(2*c-h-l)/r;F['buy/sell volume 1_s']=clv*v/np.maximum(roll(v,14),1);F['buy/sell volume 5_s']=S(clv*v).rolling(5).sum().values/S(v).rolling(5).sum().values
    F['buy/sell volume 14_s']=S(clv*v).rolling(14).sum().values/S(v).rolling(14).sum().values
    F['OBV 20 slope_s']=S(np.sign(np.diff(c,prepend=c[0]))*v).rolling(20).sum().values/S(v).rolling(20).sum().values
    F['body / ATR_s']=(c-o)/at;F['candle size / ATR']=r/at;F['close place in candle_s']=clv;F['wick of rejection_s']=np.where(1,((np.minimum(o,c)-l)-(h-np.maximum(o,c)))/r,0)
    F['green candles of 3_s']=S(np.sign(c-o)).rolling(3).sum().values;F['move 3 candles / ATR_s']=(c-np.roll(c,3))/at;F['move 14 / ATR_s']=(c-np.roll(c,14))/at;F['move 50 / ATR_s']=(c-np.roll(c,50))/at;F['move 200 / ATR_s']=(c-np.roll(c,200))/at
    a100=roll(at,100);F['ATR 14 / 100 (fast market)']=at/a100;F['ATR 5 / 50']=E.wma(r,5)/roll(r,50);F['ATR / price year rank']=S(at/c).rolling(5000,min_periods=1000).rank(pct=True).values
    sd=S(c).rolling(20).std().values;F['Bollinger width / 100']=sd/roll(sd,100);F['Bollinger place_s']=(c-roll(c,20))/sd
    for k in(2,14):
        u=np.diff(c,prepend=c[0]);up=lib.rma(np.maximum(u,0),k);dn=lib.rma(np.maximum(-u,0),k);F['RSI %d_s'%k]=100*up/(up+dn+1e-12)-50
    F['MACD / ATR_s']=(lib.ema(c,12)-lib.ema(c,26))/at;m=lib.ema(c,12)-lib.ema(c,26);F['MACD histogram_s']=(m-lib.ema(m,9))/at
    F['EMA 50 distance_s']=(c-lib.ema(c,50))/at;e=lib.ema(c,200);F['EMA 200 distance_s']=(c-e)/at;F['EMA 200 slope_s']=(e-np.roll(e,20))/at
    F['straight move 20']=abs(c-np.roll(c,20))/S(abs(np.diff(c,prepend=c[0]))).rolling(20).sum().values;F['straight move 100']=abs(c-np.roll(c,100))/S(abs(np.diff(c,prepend=c[0]))).rolling(100).sum().values
    pu=np.diff(h,prepend=h[0]);pd_=-np.diff(l,prepend=l[0]);tr=lib.trange(h,l,c);A=lib.rma(tr,14);p=100*lib.rma(np.where((pu>pd_)&(pu>0),pu,0),14)/A;q=100*lib.rma(np.where((pd_>pu)&(pd_>0),pd_,0),14)/A;F['ADX 14']=lib.rma(np.nan_to_num(100*abs(p-q)/(p+q+1e-9)),14)
    g=S(d['day']);tp=(h+l+c)/3;F['daily VWAP distance_s']=(c-(S(tp*v).groupby(g).cumsum()/S(v).groupby(g).cumsum()).values)/at
    F['from day open_s']=(c-S(o).groupby(g).transform('first').values)/at
    dh=S(h).groupby(g).max().shift();dl=S(l).groupby(g).min().shift();PH=g.map(dh).values;PL=g.map(dl).values;F['place in yesterday range_s']=(c-(PH+PL)/2)/(PH-PL+1e-9)
    F['day range used / 14 days']=(S(h).groupby(g).cummax()-S(l).groupby(g).cummin()).values/g.map((dh-dl).rolling(14).mean()).values
    for k in(50,200):
        a,b=S(h).rolling(k).max().values,S(l).rolling(k).min().values;F['place in %d candles_s'%k]=(2*c-a-b)/(a-b+1e-9)
    lr=np.diff(np.log(c),prepend=np.log(c[0]));L_=S(lr)
    F['variance ratio 5/1 (100)']=(S(np.log(c)).diff(5).rolling(100).var()/(5*L_.rolling(100).var()+1e-18)).values;F['autocorrelation 100']=L_.rolling(100).corr(L_.shift()).values;F['skew 100_s']=L_.rolling(100).skew().values
    x=np.arange(50.)-24.5;b=np.convolve(c,x[::-1]/(x**2).sum(),'full')[:n];F['trend line slope 50_s']=b/at*50;F['trend line fit 50']=b**2*(x**2).sum()/(S(c).rolling(50).var(ddof=0).values*50+1e-12);F['distance from trend line 50_s']=(c-(roll(c,50)+b*24.5))/at
    for k in(3,8):F['MFI %d_s'%k]=100*(S(np.where(np.diff(tp:=(h+l+c)/3,prepend=tp[0])>0,tp*v,0)).rolling(k).sum()/(S(tp*v).rolling(k).sum()+1e-9)).values-50
    F['effort: volume per range']=(v/r)/roll(v/r,50);F['volume trend 20 / 100']=roll(v,20)/roll(v,100)
    up=S(np.where(c>o,v,0)).rolling(10).sum().values;F['volume on candles our way 10_s']=2*up/S(v).rolling(10).sum().values-1
    hi5=S(h).rolling(5).max().values;lo5=S(l).rolling(5).min().values;rs=F['RSI 14_s'];F['RSI divergence 20_s']=np.where((lo5<=S(l).rolling(20).min().values)&(S(rs).rolling(5).min().values>S(rs).rolling(20).min().values+5),1.,0)-np.where((hi5>=S(h).rolling(20).max().values)&(S(rs).rolling(5).max().values<S(rs).rolling(20).max().values-5),1.,0)
    F['FVG in last 5_s']=S((l>np.roll(h,2))*1.-(h<np.roll(l,2))*1.).rolling(5).sum().values
    F['distance to round number']=abs(c/50-np.round(c/50))*50/at;F['weekday']=((d['ny']-61200)//86400+4)%7*1.
    hr=(d['ny']%86400)/3600;F['hour Asia 18-02 NY']=((hr>=18)|(hr<2))*1.;F['hour London 02-08']=((hr>=2)&(hr<8))*1.;F['hour New York 08-12']=((hr>=8)&(hr<12))*1.;F['hour late 12-17']=((hr>=12)&(hr<17))*1.
    return F
def make(sec):
    out=[]
    for P,d in series(sec):
        D=Y.piece(sec,P,d['DD']);o,h,l,c=P[7:];n=len(c);at=D['at'];F=readings(D,d);TR=D['S'][0]
        tu,td=T.turn(c);one=np.ones(n,bool)
        X={};S=pd.Series;xs=lambda q:(q&~np.r_[False,q[:-1]],~q&np.r_[False,q[:-1]])
        X['average 7']=T.turn(c,7);X['average 28']=T.turn(c,28);X['Hull 14']=T.turn(E.wma(np.nan_to_num(2*E.wma(c,7)-E.wma(c,14),nan=c[0]),4),1)
        X['EMA 9/21 cross']=xs(lib.ema(c,9)>lib.ema(c,21));m=lib.ema(c,12)-lib.ema(c,26);X['MACD cross']=xs(m>lib.ema(m,9));X['RSI 50 cross']=xs(F['RSI 14_s']>0)
        X['break of 10 candles']=(c>S(h).shift().rolling(10).max().values,c<S(l).shift().rolling(10).min().values);X['break of 3 candles']=(c>S(h).shift().rolling(3).max().values,c<S(l).shift().rolling(3).min().values)
        vv=F['vol now / 14'];clv=F['close place in candle_s'];X['volume candle 1.5x']=((vv>1.5)&(clv>.4),(vv>1.5)&(clv<-.4));X['big body candle']=(F['body / ATR_s']>.8,F['body / ATR_s']<-.8)
        X['engulfing']=((c>np.roll(np.maximum(o,c),1))&(o<=np.roll(np.minimum(o,c),1)+.02)&(c>o)&(np.roll(c,1)<np.roll(o,1)),(c<np.roll(np.minimum(o,c),1))&(o>=np.roll(np.maximum(o,c),1)-.02)&(c<o)&(np.roll(c,1)>np.roll(o,1)))
        X['average 14 + volume 1.3x']=(tu&(vv>1.3),td&(vv>1.3));X['average 14, any time up']=(np.diff(E.wma(c,14),prepend=np.nan)>0,np.diff(E.wma(c,14),prepend=np.nan)<0)
        def add(nm,i,dr,sl,extra={}):
            ok=(i>1100)&((c[i]-sl)*dr>0);i,dr,sl=i[ok],dr[ok],sl[ok];R=T.outcome(i,dr.astype(np.int64),sl,*P[1:5],P[6],60000 if sec<900 else 10**9)
            f=dict(sig=nm,i=i,t=D['t'][i],d=dr,w1=R[:,0],w2=R[:,1],w3=R[:,2],cost=R[:,3],risk=R[:,4]/at[i],h0=D['H0'][0][i]*dr,big=D['big'][i]*dr,tr=TR[i]*dr)
            f.update({k:x[ok] for k,x in extra.items()})
            for k,x in F.items():f['F '+k.replace('_s','')]=x[i]*dr if k.endswith('_s') else x[i]
            f=pd.DataFrame(f);out.append(f[f.risk>0])
        TR,EV,CP,FP,HI,LO,_=D['S']
        for cf in('wma','touch','prev','rej'):
            u,w=D['c_'+cf];A,SL=T.pulls(TR,EV,CP,FP,HI,LO,h,l,c,.5,u,w);i,dr,q=A[:,0],A[:,1],A[:,2];x=np.where(dr==1,HI[i],LO[i]);V=np.r_[0,np.cumsum(d['v'])]
            ex={'F pullback depth':np.where(dr==1,(x-l[q])/(x-SL),(h[q]-x)/(SL-x)),'F pullback candles':(i-A[:,4]).astype(float),'F BOS number':A[:,5].astype(float),'F leg size / ATR':abs(x-SL)/at[i],'F vol pullback / before':((V[i+1]-V[A[:,4]+1])/np.maximum(i-A[:,4],1))/((V[A[:,4]+1]-V[np.maximum(A[:,4]-13,0)])/14)}
            add('smc' if cf=='wma' else 'smc '+cf,i,dr,SL-dr*.1*at[i],ex)
        B_,F1,F2=E.events(h,l,E.roll(h,120,1),E.roll(l,120,-1))
        for nm,u,w in(('',tu,td),(' noavg',one,one)):
            nu,nd=E.nxt(u),E.nxt(w)
            for bo in(0.,1.,2.,3.):
                A=E.arrows(B_,F1,F2,h,l,c,at,bo,u,w,nu,nd);i,q=A[:,0],A[:,1];dr=np.sign(A[:,2]);add('mm bo%d%s'%(bo,nm),i,dr,np.where(dr==1,l[q],h[q]),{'F swing age':(i-q).astype(float)})
        for nm,(u,w) in X.items():
            nu,nd=E.nxt(u),E.nxt(w)
            for bo in(1.,3.):
                A=E.arrows(B_,F1,F2,h,l,c,at,bo,u,w,nu,nd);i,q=A[:,0],A[:,1];dr=np.sign(A[:,2]);add('T%d %s'%(bo,nm),i,dr,np.where(dr==1,l[q],h[q]))
        rg=np.random.default_rng(sec);i=np.arange(1100+rg.integers(9),n-1,9);i=i[TR[i]!=0];dr=TR[i].astype(np.int64);S_=np.where(dr==1,FP[i],CP[i]);ok=~np.isnan(S_);i,dr,S_=i[ok],dr[ok],S_[ok];add('rnd',i,dr,S_-dr*.1*at[i])
    f=pd.concat(out,ignore_index=True);f.to_pickle(SP+'st31/ev%d%s.pkl'%(sec,MK[3:9] if MK else ''));print(sec,f.groupby('sig').size().to_dict(),flush=True)
if __name__=='__main__':
    if len(sys.argv)>2:os.environ['EXAM']='1';MK='EJ_%s:2000:2100'%sys.argv[2]
    for s in map(int,sys.argv[1].split(',')):make(s)
