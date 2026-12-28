"""all measurements on all gold years 2011-2026: which one points the same way in (nearly) every period? forward move of K candles in ATR, weekly blocks"""
from exam import *
from model import label
u=lambda s:int(np.datetime64(s,'s').astype('int64'))
ALL={'11':('OLD','2011-05-01','2012-01-01'),'12':('OLD','2012-01-01','2013-01-01'),'13':('OLD','2013-01-01','2014-01-01'),'14':('OLD','2014-01-01','2015-01-01'),'15':('OLD','2015-01-01','2016-01-01'),'16':('OLD','2016-01-01','2017-01-01'),'17':('OLD','2017-01-01','2018-01-01'),'18a':('OLD','2018-01-01','2018-06-15'),
 '18b':('EJ_XAUUSD:2018:2020','2018-06-15','2019-01-01'),'19':('EJ_XAUUSD:2018:2020','2019-01-01','2020-01-01'),'20':('EJ_XAUUSD:2018:2020','2020-01-01','2021-01-01'),'21':('NEW','2021-01-01','2022-01-01'),'22':('NEW','2022-01-01','2023-01-01'),'23':('NEW','2023-01-01','2024-01-01'),'24':('NEW','2024-01-01','2025-01-01'),'25':('NEW','2025-01-01','2026-01-01'),'26':('NEW','2026-01-01','2026-10-02')}
ALL={k:(n,u(a),u(b)) for k,(n,a,b) in ALL.items()}
if __name__=='__main__':
    Ks=[int(x) for x in sys.argv[1].split(',')];out={}
    for e,(nm,a,b) in ALL.items():
        N,X,at,A=feats(nm,900);B=tf(nm,900);m=np.flatnonzero((B['t']>=a)&(B['t']<b)&(np.arange(len(at))+1+max(Ks)<len(at)));f=label(B,at,m,Ks);bl=B['day'][m]//7;st=np.flatnonzero(np.r_[True,bl[1:]!=bl[:-1]]);dr=f.mean()
        for j,n in enumerate(N):
            x=X[m,j].astype(float);g=np.isfinite(x)
            if g.sum()<2000 or np.ptp(x[g])==0: continue
            x=np.where(g,x,np.median(x[g]));r=np.argsort(np.argsort(x,kind='stable'),kind='stable')/len(x)*2-1
            if n.startswith('u_'): continue      # unsigned ones need a direction
            p=r*(f);w=np.add.reduceat(p,st);out.setdefault(n,{})[e]=(w.sum()/np.sqrt((w**2).sum()),p.mean())
    R=[]
    for n,d in out.items():
        z=np.array([d[e][0] if e in d else np.nan for e in ALL]);k=~np.isnan(z);R.append((np.nansum(z)/np.sqrt(k.sum()),n,z,int((np.sign(z[k])==np.sign(np.nansum(z))).sum()),int(k.sum())))
    R.sort(key=lambda v:-abs(v[0]));print('horizon',Ks,'periods',' '.join(ALL))
    for Z,n,z,s,k in R[:26]: print('  %-10s z %+5.1f same sign %2d of %2d | '%(n,Z,s,k)+' '.join('%+4.1f'%q if q==q else '  . ' for q in z),flush=True)
