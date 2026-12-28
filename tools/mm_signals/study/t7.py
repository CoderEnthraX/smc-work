from t5 import *
D6=(10,15,20,30,40,60)
def gen(sec,lo,mode='hours',top=.25,scale=1.):
    """the setup on any timeframe; windows in hours (scaled) or the same number of candles"""
    f_=(900/sec if mode=='hours' else 1.)*scale;W=[int(round(n*f_)) for n in(50,100,150,200)];n5=int(round(500*f_));m=int(round(50*f_))
    def f(c):
        x=np.where(vote(c,*D6)>=.5,1,np.where(vote(c,*D6)<=-.5,-1,0));p=rpos(c,m);q=np.maximum.reduce([np.minimum(rest(c,n)/n,2.) for n in W])>=lo;l=last(c,n5)
        return q&(x==1)&(p>top)&(l==1),q&(x==-1)&(p<-top)&(l==-1)
    return f,W[1]
def one(O):
    """only one trade at a time (1R): skip a signal while the last trade is open"""
    R={}
    for e,T in O.items():
        k=[];fr=-1;q=int(np.flatnonzero(LV==1.)[0])
        for j in range(len(T['i'])):
            if not T['valid'][j] or T['k0'][j]<fr: continue
            a=T['hit'][j,q];b=T['stopi'][j];z=min([v for v in(a,b) if v>=0],default=-1)
            if z<0: continue
            k.append(j);fr=z
        k=np.array(k,int);R[e]={u:(v[k] if hasattr(v,'__len__') else v) for u,v in T.items()}
    return R
def pick(O,g):
    return {e:{u:(v[g(e,T)] if hasattr(v,'__len__') else v) for u,v in T.items()} for e,T in O.items()}
if __name__=='__main__':
    w=sys.argv[1]
    if w=='tf':
        for sec in(int(sys.argv[2]),):
            for mode in('hours','candles'):
                for lo in(.6,.9,1.2):
                    f,n=gen(sec,lo,mode);sh(f'{sec//60}m windows in {mode} rest {lo}',run(sec,f,('low',n,0.),int(32*900/sec) if mode=='hours' else 32))
    if w=='side':
        for lo in(.6,.9,1.2):
            f,n=gen(900,lo);O=run(900,f,('low',n,0.),32);sh(f'all rest {lo}',O);sh('  buys',pick(O,lambda e,T:T['d']==1));sh('  sells',pick(O,lambda e,T:T['d']==-1));sh('  one trade at a time',one(O))
            hr=lambda T:((T['t']+ny_off(T['t']))%86400)/3600.
            for a,b in((18,24),(0,4),(4,8),(8,12),(12,17)): sh(f'  hours NY {a}-{b}',pick(O,lambda e,T:(hr(T)>=a)&(hr(T)<b)))
            dw=lambda T:(((T['t']+ny_off(T['t'])-61200)//86400)+3+1)%7
            for q,nm in enumerate('Mon Tue Wed Thu Fri Sat Sun'.split()): 
                g=pick(O,lambda e,T:dw(T)==(q+1)%7)
                if sum(len(T['i']) for T in g.values())>20: sh(f'  day {nm}',g)
