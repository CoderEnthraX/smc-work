"""simple rules on every 15m candle: average move of the next 32 candles (8 h) in the rule's direction, in 0.01 of its normal size, t by 5-day blocks"""
from ic import *
from use1 import show,LV,walk,rr
sec=int(sys.argv[1]) if len(sys.argv)>1 else 900
D={}
for e,(nm,a,b) in ER.items():
    N,X,at,A=feats(nm,sec);B=tf(nm,sec);y=yr(B['t']);m=np.flatnonzero((y>=a)&(y<=b));m=m[m+65<len(B['o'])]
    f=sum(np.clip((B['o'][m+1+K]-B['o'][m+1])/(at[m]*np.sqrt(K)),-3,3)/3 for K in(16,32,64));bl=B['day'][m]//7
    D[e]=(X[m],f,np.flatnonzero(np.r_[True,bl[1:]!=bl[:-1]]),nm,m,at)
ix={n:j for j,n in enumerate(N)}
def col(e,n): return D[e][0][:,ix[n]]
def rule(sg,un=()):
    """sg: list of (measurement, threshold): buy when all > thr, sell when all < -thr; un: list of (unsigned measurement, lo, hi)"""
    out=[]
    for e in ER:
        s=None
        for n,t in sg:
            x=col(e,n);q=np.where(x>t,1,np.where(x<-t,-1,0));s=q if s is None else np.where(s==q,s,0)
        for n,lo,hi in un:
            x=col(e,n);s=np.where((x>=lo)&(x<=hi),s,0)
        r=s*D[e][1];w=np.add.reduceat(r,D[e][2]);k=(s!=0).sum();out.append((100*r.sum()/max(k,1),w.sum()/max(np.sqrt((w**2).sum()),1e-9),100*k/len(s)))
    return out
def pr(nm,o): t=[v[1] for v in o];print('%-62s z %+4.1f | '%(nm,sum(t)/np.sqrt(6))+' '.join('%+5.1f(%+.1f,%2.0f%%)'%v for v in o))
if __name__=='__main__':
    L=np.log1p
    print('rule'+' '*66,' '.join(ER))
    for n,t in(('mopen',0),('mopen',1),('mom610',0),('mom610',.5),('rng500',0),('rng500',.25),('emas800',0),('rng50',0),('rng50',.25),('mom55',0),('emx20_50',0),('h4e200',0),('rng1000',.25),('rng100',0),('rng200',0),('asia',0),('dclv',.3),('dvw',0),('wvw',0),('wpos',0),('pwpos',.3)): pr(f'{n} > {t}',rule([(n,t)]))
    pr('month + week + 12h',rule([('mopen',0),('mom610',0),('rng50',0)]));pr('month>1 + week>.5 + 12h>.1',rule([('mopen',1),('mom610',.5),('rng50',.1)]))
    for a in(8,20,32,48,64,90): pr(f'month + week + 12h + no new 100-extreme for {a} candles',rule([('mopen',0),('mom610',0),('rng50',0)],[('u_za100',L(a),99)]))
    for a in(8,20,32,48,64,90): pr(f'month + week + 12h + new 100-extreme within {a} candles',rule([('mopen',0),('mom610',0),('rng50',0)],[('u_za100',0,L(a))]))
    pr('month + week + 12h + rest 32 + low daily volatility',rule([('mopen',0),('mom610',0),('rng50',0)],[('u_za100',L(32),99),('u_dvol',-9,-4.3)]))
    pr('month + week + 12h + rest 32 + high daily volatility',rule([('mopen',0),('mom610',0),('rng50',0)],[('u_za100',L(32),99),('u_dvol',-4.3,0)]))
    pr('week + 12h + rest 32',rule([('mom610',0),('rng50',0)],[('u_za100',L(32),99)]));pr('month + 12h + rest 32',rule([('mopen',0),('rng50',0)],[('u_za100',L(32),99)]));pr('12h + rest 32',rule([('rng50',0)],[('u_za100',L(32),99)]))
    pr('week>.5 + 12h>.1 + rest 32',rule([('mom610',.5),('rng50',.1)],[('u_za100',L(32),99)]));pr('month>1 + week>.5 + 12h>.1 + rest 32',rule([('mopen',1),('mom610',.5),('rng50',.1)],[('u_za100',L(32),99)]))
