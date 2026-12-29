"""the same rules on other markets: light context (no 176 measurements)"""
from t8 import *
import rules
_L={}
class CL:
    def __init__(s,nm,sec):
        k=(nm,sec)
        if k not in _L:
            B=tf(nm,sec);tr=trange(B['h'],B['l'],B['c']);at=rma(tr,14);at=np.where(np.isnan(at),np.nanmean(tr[:14]),at)
            D,ix=daily(B);dtr=trange(D['h'],D['l'],D['c']);da=lag(sma(dtr,14),1);da=np.where(np.isnan(da),np.nanmean(dtr[:14]),da)
            _L[k]=dict(B=B,at=at,A=da[ix],y=yr(B['t']),M=data(nm),nm=nm,sec=sec)
        s.__dict__.update(_L[k])
def comm(nm): return .07 if nm in('OLD','NEW','OANDA','NOW','MIX','ALL') or nm[:3]=='XK:' else EJS[nm[3:].split(':')[0]][2] if nm[:3]=='EJ_' else MK[nm.split(':')[0]][1]
def run2(sec,fn,eras,stop=('low',100,0.),cool=32,maxbars=1440*40):
    """like rules.run, but for any market; eras = {label:(name,first year,last year)}"""
    out={};ev={}
    for e,(nm,a,b) in eras.items():
        if nm not in ev:
            c=CL(nm,sec);bu,se=fn(c);ev[nm]=(c,edges(np.asarray(bu,bool),np.asarray(se,bool),cool))
        c,s=ev[nm];i=np.flatnonzero((s!=0)&(c.y>=a)&(c.y<=b));k0=c.B['i1'][i];ok=k0<len(c.M['t']);i=i[ok];k0=k0[ok];d=s[i].astype(np.int64);x=c.M['o'][k0];st=stops(c,i,d,x,stop)
        W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,st,0.,maxbars,LV);risk=(x-st)*d
        out[e]=dict(i=i,d=d,k0=k0,t=c.M['t'][k0],risk=risk,cost=(c.M['sp'][k0]+comm(nm))/np.where(risk>0,risk,np.nan),stopi=W[:,0],mfe=W[:,1],hit=W[:,2:],valid=np.isfinite(W[:,1])&(risk>0),x=x,at=c.at[i])
    return out
EK={'XAG':{'11':('XAG:2011:2014',2011,2011),'12':('XAG:2011:2014',2012,2012),'13':('XAG:2011:2014',2013,2013),'14':('XAG:2011:2014',2014,2014)}}
for q in('EUR','GBP','JPY'): EK[q]={f'{a%100:02d}-{b%100:02d}':(f'{q}:2007:2014',a,b) for a,b in((2007,2008),(2009,2010),(2011,2012),(2013,2014))}
EK['EUR']['21-22']=('EUR:2020:2022',2021,2022)   # 2015-2020 stays hidden for every market
def tests(m):
    J=[('no rest needed',0.,9.,1),('rest>=.6',.6,9.,1),('SETUP rest>=.9',.9,9.,1),('rest>=1.2',1.2,9.,1)]+[(f'  rest {a}-{b}',a,b,1) for a,b in((0,.3),(.3,.6),(.6,.8),(.8,1.),(1.,1.25),(1.25,9.))]+[('against the trend rest>=.9 (no last)',.9,9.,-1)]
    for n,a,b,sd in J:
        f,w=gen2(900,a,b,side=sd,lastq=500 if sd==1 else 0);sh(f'{m} {n}',run2(900,f,EK[m]))
if __name__=='__main__':
    # same answer as rules.run on gold?
    if sys.argv[1]=='same':
        f,w=gen2(900,.9);A=run(900,f,('low',100,0.),32);B_=run2(900,f,ER);print('gold: light context = full context',all(np.array_equal(A[e]['i'],B_[e]['i']) and np.allclose(A[e]['hit'],B_[e]['hit']) for e in ER))
    elif sys.argv[1]=='info':
        for nm in sys.argv[2:]:
            d=data(nm);y=yr(d['t']);q=np.diff(d['t']);print(nm,len(d['t']),np.datetime64(int(d['t'][0]),'s'),np.datetime64(int(d['t'][-1]),'s'),'years',dict(zip(*np.unique(y,return_counts=True))),'price',d['c'].min(),d['c'].max(),'spread med',np.median(d['sp']),'back',int((q<=0).sum()),'jumps>1%',int((abs(np.diff(np.log(d['c'])))>.01).sum()))
    else: tests(sys.argv[1])
