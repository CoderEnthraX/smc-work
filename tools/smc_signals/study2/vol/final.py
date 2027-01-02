"""robust choice per timeframe: the t map is averaged over the neighbours (n +-20%, m +-15, limit +-0.2) and the top of that smooth map is taken; same choice repeated without each of the 6 blocks and checked on the hidden one. python3 final.py sec"""
import sys,os,glob;from grid import *
from scipy.ndimage import uniform_filter
def smooth(t,ok):
    a=np.where(ok,np.clip(t,-9,9),0.);a=uniform_filter(a,(3,31,5),mode='nearest');return np.where(ok,a,-9)
def mark(f,cv,n,m,l):
    e=f.i.values+1;e=np.maximum(e,n+m);u=(cv[e]-cv[e-n])/n;v=(cv[e-n]-cv[e-n-m])/m
    with np.errstate(all='ignore'):return np.nan_to_num(u/v)>=l-1e-7
def one(f,cv,o,sec,k,nm,p):
    n,m,l=int(NS[p[0]]),int(MS[p[1]]),float(LM[p[2]]);g=f;q=mark(g,cv,n,m,l);a=g.a.values;assert q.sum()==int(o['cnt'][p]),(q.sum(),o['cnt'][p])
    r=dict(sec=sec,k=k,nm=nm,n=n,m=m,l=l,N=len(g),base=o['base'],c=int(q.sum()),mo=q.sum()/o['mo'],w=[100*np.nanmean(g[x].values[q]) for x in('w1','w2','w3')],R=a[q].mean(),Rno=a[~q].mean(),t=o['t'][p],luck=o['luck'])
    bk=[(a[q&(g.b.values==b)].mean()-a[~q&(g.b.values==b)].mean()) if (q&(g.b.values==b)).any() else np.nan for b in range(6)];r['parts']=int(np.nansum(np.array(bk)>0));r['bR']=[a[q&(g.b.values==b)].mean() if (q&(g.b.values==b)).any() else np.nan for b in range(6)]
    hh=np.floor(g.hr.values).astype(int);z=a-pd.Series(a).groupby(hh*10+g.b.values).transform('mean').values;r['thour']=(z[q].mean()-z[~q].mean())/a.std()/np.sqrt(1/q.sum()+1/(~q).sum());r['dhour']=z[q].mean()-z[~q].mean()
    for d,x in((1,'buy'),(-1,'sell')):w=q&(g.d.values==d);r[x]=(int(w.sum()),a[w].mean() if w.any() else np.nan)
    return r
def sel(f,k,nm):
    for kk,n,g in pops(f):
        if kk==k and n==nm:return g.sort_values('t',kind='stable')
def load(sec,mk=''):
    f=pd.read_pickle(SP+'vg%d%s.pkl'%(sec,mk));y=pd.to_datetime(f.t,unit='s').dt.year.values;f['b']=-1
    for j,(p,q) in enumerate(blocks(sec)):f.loc[(y>=p)&(y<=q),'b']=j
    f=f[f.b>=0];f['a']=f.w2*3-1-f.cost;return f,np.load(SP+'vg%d%s.npy'%(sec,mk))
if __name__=='__main__':
    sec=int(sys.argv[1]);O=pickle.load(open(SP+'gr%d.pk'%sec,'rb'));f,cv=load(sec);FX=[load(sec,p) for p in 'AUDJPY AUDUSD EURCHF EURGBP EURJPY EURUSD GBPJPY GBPUSD USDCAD USDCHF USDJPY'.split()] if sec>=900 else [];out=[]
    for (k,nm),o in O.items():
        ok=(o['cnt']>=o['mn'])&(o['N']-o['cnt']>=o['mn']);s=smooth(o['t'],ok);p=np.unravel_index(np.argmax(s),s.shape);g=sel(f,k,nm);r=one(g,cv,o,sec,k,nm,p);r['s']=s[p]
        tot,ts=o['cnt'],o['R'];hn=hs=un=us=0.;pick=[]
        for b in range(6):
            c,a_=tot-o['C'][...,b],ts-o['A'][...,b];N,S=o['N']-o['Nb'][b],o['Sb'].sum()-o['Sb'][b];t=tv(c,a_,N,S,o['sd'],o['mn']*.8);ss=smooth(t,t>-9);q=np.unravel_index(np.argmax(ss),ss.shape);hn+=o['C'][q+(b,)];hs+=o['A'][q+(b,)];un+=o['Nb'][b]-o['C'][q+(b,)];us+=o['Sb'][b]-o['A'][q+(b,)];pick.append((int(NS[q[0]]),int(MS[q[1]]),float(LM[q[2]])))
        r.update(hn=int(hn),hR=hs/max(hn,1),hno=us/max(un,1),pick=pick,pos=float((o['t'][ok]>0).mean()) if ok.any() else 0)
        b=dn=0;
        for fx,cx in FX:
            gx=sel(fx,k,nm)
            if gx is None or len(gx)<100:continue
            q=mark(gx,cx,r['n'],r['m'],r['l'])
            if q.sum()<15:continue
            dn+=1;b+=gx.a.values[q].mean()>gx.a.values[~q].mean()
        r['fx']=(int(b),dn);out.append(r)
    pickle.dump(out,open(SP+'fin%d.pk'%sec,'wb'))
    L=['== %d min'%(sec//60)]
    for r in out:L.append('%-10s%-22s n%2d m%3d x%.1f | all %5d %4.1f%% %+.2f -> %5d (%.1f/mo) %4.1f/%4.1f/%4.1f %+.2fR (rest %+.2f) t%.1f p%d/6 luck %.2f map+ %3.0f%% | hour t %.1f | buy %+.2f sell %+.2f | hidden %+.2f vs rest %+.2f (%d) | fx %d/%d'%(r['k'],r['nm'][:21],r['n'],r['m'],r['l'],r['N'],100*r['base'][1],r['base'][3],r['c'],r['mo'],*r['w'],r['R'],r['Rno'],r['t'],r['parts'],r['luck'],100*r['pos'],r['thour'],r['buy'][1],r['sell'][1],r['hR'],r['hno'],r['hn'],*r['fx']))
    print('\n'.join(L),flush=True)
