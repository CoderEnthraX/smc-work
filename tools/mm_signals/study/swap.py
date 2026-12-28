from t8 import *
def exit_min(T,tg):
    """minute index of the exit of every trade (target or stop first)"""
    q=int(np.flatnonzero(LV==tg)[0]);a=T['hit'][:,q];b=T['stopi'];return np.where(a>=0,a,b)
def nights(nm,k0,k1):
    """number of 17:00 New York rollovers between two minutes, Wednesday counts 3"""
    M=data(nm);d=M['day'];o=np.zeros(len(k0))
    for j in range(len(k0)):
        if k1[j]<0: o[j]=np.nan;continue
        for q in range(int(d[int(k0[j])]),int(d[int(k1[j])])):
            w=(q+3)%7      # 0 = Monday trading day ... check below
            o[j]+=3 if w==2 else (1 if w<5 else 0)
    return o
def swapr(e,T,tg,lo=.04,sh_=.01):
    """swap in R: long 4 % a year, short 1 % a year of the price"""
    nm=ER[e][0];k1=exit_min(T,tg);n=nights(nm,T['k0'],k1.astype(int));return n*np.where(T['d']>0,lo,sh_)/365*T['x']/T['risk'],n,(data(nm)['t'][np.maximum(k1,0).astype(int)]-T['t'])/3600.
if __name__=='__main__':
    # weekday check: trading day number of a Wednesday
    d=data('NEW');k=np.flatnonzero(np.diff(d['day'])>0)[:7]+1
    for j in k: print(np.datetime64(int(d['t'][j]),'s').astype('datetime64[m]'),'w',(int(d['day'][j])+3)%7,np.datetime64(int(d['ny'][j])+25200,'s').astype('datetime64[D]').astype(object).strftime('%a'),end=' | ')
    print()
    for lo in(.6,.9,1.2):
        f,w=gen2(900,lo);O=run(900,f,('low',100,0.),32)
        for tg in(1.,2.,3.):
            r=[];g=[];h=[];nn=[]
            for e,T in O.items():
                s,n,hh=swapr(e,T,tg);x=rr(T,tg,True);k=~np.isnan(x);r.append(x[k]);g.append((x-s)[k]);h.append(hh[k]);nn.append(n[k])
            a=np.concatenate(r);b=np.concatenate(g);h=np.concatenate(h);nn=np.concatenate(nn);print(f'rest {lo} {tg:g}R: before swap {a.mean():+.3f}R after swap {b.mean():+.3f}R | hours held median {np.median(h):.0f} (10% {np.percentile(h,10):.0f}, 90% {np.percentile(h,90):.0f}) | nights mean {nn.mean():.1f} | per period after swap',' '.join('%+.2f'%x.mean() for x in g))
