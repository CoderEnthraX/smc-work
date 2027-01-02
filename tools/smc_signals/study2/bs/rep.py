"""table of the chosen setting of every method. python3 rep.py sec,sec [group]"""
from scan import *
SPN=['small candles by colour','small candles by close','chart candle by close','price only']
def hours(g,q):
    a=g.a.values;z=a-pd.Series(a).groupby(np.floor(g.hr.values).astype(int)*10+g.b.values).transform('mean').values
    return (z[q].mean()-z[~q].mean())/a.std()/np.sqrt(1/q.sum()+1/(~q).sum())
def sel(k,sp,w,p,g,o):
    lim=M[k][2];return np.nan_to_num(raw(k,w,g,o,sp)[p[0],p[1]],nan=-1e9)>=lim[p[2]]-1e-6
def row(r,g,o):
    s,sp,w,p,t=r['B'];q=sel(r['k'],sp,w,p,g,o);a=g.a.values;b=g.b.values
    parts=sum((a[q&(b==j)].mean() if (q&(b==j)).any() else -9)>a[~q&(b==j)].mean() for j in range(NB))
    q3=sel(r['k'],3,w,p,g,o)
    return dict(k=r['k'],sp=sp,w=w,n=int(NS[p[0]]),m=int(MS[p[1]]),l=float(M[r['k']][2][p[2]]),N=int(q.sum()),t=t,W=[100*g[x].values[q].mean() for x in('w1','w2','w3','w4')],R1=g.r1.values[q].mean(),R2=g.r3.values[q].mean(),a=a[q].mean(),rest=a[~q].mean(),parts=parts,hour=hours(g,q),hR=r['hR'],hrest=r['hrest'],hn=int(r['hn']),luck=r['luck'],fam=r['fam'],pos=r['pos'],nset=r['nset'],po=(int(q3.sum()),a[q3].mean() if q3.any() else np.nan),buy=a[q&(g.d.values==1)].mean(),sell=a[q&(g.d.values==-1)].mean())
if __name__=='__main__':
    for s in map(int,sys.argv[1].split(',')):
        f,o=load(s);O=pickle.load(open(P+'r%d.pk'%s,'rb'));G=groups(f,s);mo=len(np.unique(f.t//2629800))
        for gn,z in O.items():
            if len(sys.argv)>2 and sys.argv[2]!=gn:continue
            g=G[gn].sort_values('t',kind='stable');print('== %dm %s: %d arrows, %.1f/%.1f%% 1R/2R, avg of 4 targets %+.3f, 2R %+.3f'%(s//60,gn,len(g),100*g.w2.mean(),100*g.w4.mean(),z['base'],g.r3.mean()))
            for r in sorted(z['R'],key=lambda r:r['luck']-r['B'][0]/100):
                x=row(r,g,o);print('%2d %-38s sp%d v%d n%2d m%3d >=%.3g %5d %.1f/mo %2.0f/%2.0f/%2.0f/%2.0f 2R %+.2f avg %+.3f rest %+.3f t%.1f p%d h%.1f | hid %+.3f/%+.3f (%d) luck %.2f fam %.2f pos %2.0f%% | priceonly %d %+.3f b%+.2f s%+.2f'%(x['k'],M[x['k']][0][:38],x['sp'],x['w'],x['n'],x['m'],x['l'],x['N'],x['N']/mo,*x['W'],x['R2'],x['a'],x['rest'],x['t'],x['parts'],x['hour'],x['hR'],x['hrest'],x['hn'],x['luck'],x['fam'],100*x['pos'],*x['po'],x['buy'],x['sell']))
