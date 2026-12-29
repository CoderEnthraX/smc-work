"""data for the report page: two price pictures (1h closes + signals) and one real star as example -> m17/page.json"""
import sys,io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
import datetime as dt
ist=lambda t:(dt.datetime.fromtimestamp(int(t),dt.timezone.utc)+dt.timedelta(minutes=330)).strftime('%d %b %Y %H:%M')
D,ix=daily(B);lc=D['c'];J={}
def pic(a,b,which):
    k=(B['t']>=u(a))&(B['t']<u(b));i=np.flatnonzero(k);h=B['t'][i]//3600;e=np.flatnonzero(np.r_[h[1:]!=h[:-1],True]);g=(T['t']>=u(a))&(T['t']<u(b))&(s if which=='star' else ~s);r=T['r'][:,0]
    print(which,a,b,'signals',g.sum(),'won 1R',(r[g]>0).sum(),'lost',(r[g]<0).sum(),'open',np.isnan(r[g]).sum(),'price',B['c'][i[0]],B['c'][i[-1]],'star state share %.0f%%'%(100*star[i].mean()))
    return dict(t0=int(B['t'][i[0]]),p=[[int((B['t'][i[q]]-B['t'][i[0]])//900),round(float(B['c'][i[q]]),1)] for q in e],s=[[int((T['t'][q]-B['t'][i[0]])//900),round(float(T['x'][q]),1),int(T['d'][q]),0 if np.isnan(r[q]) else int(np.sign(r[q]))] for q in np.flatnonzero(g)])
J['good']=pic('2025-08-20','2025-10-22','star');J['weak']=pic('2026-02-09','2026-04-30','dot');J['sell']=pic('2026-10-10','2026-12-23','dot')
k=np.flatnonzero(s&(T['t']>=u('2025-08-26'))&(T['t']<u('2025-09-06')))
for q in k:
    i=T['i'][q];n=ix[i];print(ist(B['t'][i]+900),'close %.2f'%B['c'][i],'60d ago %.0f 120d %.0f 250d %.0f'%tuple(lc[n-z] for z in(60,120,250)),'strength %.2f'%y[i],'calm %.2f'%C[i],'8 ranges %.0f%%'%(100*(f8[i]+.5)),'20 days %.0f%%'%(100*(P['r20'][i]+.5)),'50 candles %.0f%%'%(100*(q50[i]+.5)),'entry %.2f stop %.2f risk %.2f = %.2f%%'%(T['x'][q],T['x'][q]-T['d'][q]*T['risk'][q],T['risk'][q],100*T['risk'][q]/T['x'][q]),T['r'][q])
json.dump(J,open('m17/page.json','w'));print({a:(len(v['p']),len(v['s'])) for a,v in J.items()})
