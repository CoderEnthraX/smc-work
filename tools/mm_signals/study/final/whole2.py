"""the 21-year run with every cost (spread, commission, swap estimate), targets 0.5R - 5R, one trade at a time, star phases; writes m17/whole.json for the report page"""
import sys,io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
import datetime as dt
LVX=np.array([.5,1.,1.5,2.,3.,5.]);day=np.asarray(M['day']).astype(np.int64);J={}
def nights(a,b):
    o=np.zeros(len(a))
    for j in range(len(a)): w=(np.arange(day[a[j]],day[b[j]])+3)%7;o[j]=np.where(w==2,3,np.where(w<5,1,0)).sum()
    return o
def table(tag,k0,D,sp):
    x=M['o'][k0];risk=(x-sp)*D;v=risk>0;W=walk(M['h'],M['l'],M['o'],M['c'],k0,D,sp,0.,96*60,LVX);co=(M['sp'][k0]+.07)/np.where(v,risk,np.nan);t=M['t'][k0];yy=(M['t'][-1]-u('2005-06-20'))/31557600;R=[]
    print(tag,'n',v.sum(),'%.0f a year'%(v.sum()/yy),'stop median %.2f%% of the price'%(100*np.median((risk/x)[v])))
    for q,tg in enumerate(LVX):
        h=W[:,2+q];z=W[:,0];win=(h>=0)&((z<0)|(h<z));lo=~win&(z>=0);k=np.flatnonzero(v&(win|lo));e=np.where(win,h,z)[k].astype(np.int64);n=nights(k0[k],e);r=np.where(win[k],tg,-1.)-co[k]-n*np.where(D[k]>0,.04,.01)/365*x[k]/risk[k];hh=(M['t'][e]-t[k])/3600.;fr=-1;o=[]
        for a,b in zip(range(len(k)),e):
            if k0[k[a]]>=fr: o.append(a);fr=b+1
        o=np.array(o);wo=win[k][o];run=m=0
        for w_ in wo: run=0 if w_ else run+1;m=max(m,run)
        se=np.sqrt((r**2).sum()) if len(r) else 1;print('   %3.1fR win %4.1f%% after all costs %+.2fR (t %+.1f) held median %3.0f h (%.0f nights on average) | one at a time %4d (%3.0f a year) win %4.1f%% %+.2fR longest losing run %d'%(tg,100*win[k].mean(),r.mean(),wt(r,t[k]),np.median(hh),n.mean(),len(o),len(o)/yy,100*wo.mean(),r[o].mean(),m),flush=True)
        R.append(dict(tg=float(tg),n=int(len(k)),win=round(100*win[k].mean(),1),r=round(float(r.mean()),3),hours=round(float(np.median(hh))),n1=int(len(o)),win1=round(100*wo.mean(),1),r1=round(float(r[o].mean()),3),run=int(m)))
    J[tag]=R
sp=T['x']-T['d']*T['risk'];a,ga=old(100);b,gb=old(644)
for tag,Z,m,p in(('star',T,s,sp),('dot',T,~s,sp),('minor',a,np.ones(len(a['i']),bool),a['sp']),('major',b,np.ones(len(b['i']),bool),b['sp'])): table(tag,Z['k0'][m],Z['d'][m],p[m])
k=np.flatnonzero(s);t=T['t'][k];g=np.flatnonzero(np.r_[True,np.diff(t)>10*86400]);PH=[]
for q,e in zip(g,np.r_[g[1:],len(k)]):
    z=k[q:e];r=T['r'][z]-T['c'][z][:,None];ok1=np.isfinite(r[:,0]);PH.append(dict(a=int(T['t'][z[0]]),b=int(T['t'][z[-1]]),d=int(T['d'][z[0]]),n=len(z),w=int((T['r'][z,0]>0).sum()),f=int(ok1.sum()),r1=round(float(np.nanmean(r[:,0])),2),r2=round(float(np.nanmean(r[:,1])),2),p0=round(float(T['x'][z[0]]),1),p1=round(float(T['x'][z[-1]]),1)))
J['phases']=PH;f=[p for p in PH if p['f']];print('phases',len(f),'plus at 1R',sum(p['r1']>0 for p in f),'| 1-5 stars:',sum(p['n']<=5 for p in f),'plus',sum(p['n']<=5 and p['r1']>0 for p in f),'| 6 and more:',sum(p['n']>5 for p in f),'plus',sum(p['n']>5 and p['r1']>0 for p in f))
yr_=lambda Z:np.array([np.datetime64(int(x),'s') for x in Z['t']]).astype('datetime64[Y]').astype(int)+1970;ya=yr_(a);yt=yr_(T);J['years']=[]
for yy in range(2005,2027):
    w=lambda Z,m:(int(m.sum()),[None if not (m&np.isfinite(Z['r'][:,q])).any() else round(float(100*(Z['r'][m&np.isfinite(Z['r'][:,q]),q]>0).mean())) for q in range(3)])
    J['years'].append(dict(y=yy,old=w(a,ya==yy),dot=w(T,(yt==yy)&~s),star=w(T,(yt==yy)&s)))
json.dump(J,open('m17/whole.json','w'))
