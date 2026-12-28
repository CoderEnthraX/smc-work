"""points model with few hand-chosen facts, honest test: fitted on five gold periods, tested on the sixth. answer = target tg R before the stop (stop = 100-candle range)"""
from calm import *
from sklearn.linear_model import LogisticRegression
def facts(c,d,i):
    v=vote(c,*D6)[i]*d;st=strength(c,*D6)[i]*d;r=np.maximum.reduce([np.minimum(rest(c,n)/n,2.) for n in(50,100,150,200)])[i];p50=rpos(c,50)[i]*d;p200=rpos(c,200)[i]*d;p500=rpos(c,500)[i]*d;l=last(c,500)[i]*d;l1=last(c,100)[i]*d;w=width(c,100)[i]
    cm=np.nan_to_num(np.log(vr(c,14,120)[i]));m2=np.sign(c.B['c']-dclose(c,5))[i]*d
    return np.c_[v,st,r,np.maximum(r-.6,0),p50,p200,p500,l,l1,w,cm,m2]
NF=['vote','strength','rest','rest>.6','pos 12h','pos 50h','pos 5d','last 5d','last 1d','width','calm','side 5d']
def cand(eras,top=0.,cool=8,v0=0.0,stop=('low',100,0.)):
    f,w=gen2(900,0.,lastq=0,top=top,v0=v0);return run2(900,f,eras,stop,cool)
if __name__=='__main__':
    tg=float(sys.argv[1]);O=cand(ER,v0=.01);D={}
    for e,T in O.items():
        c=CL(ER[e][0],900);r=rr(T,tg,False);k=~np.isnan(r);D[e]=(facts(c,T['d'][k],T['i'][k]),(r[k]>0).astype(int),r[k]-T['cost'][k],T['t'][k])
    mu=np.concatenate([D[e][0] for e in ER]);m,s=mu.mean(0),mu.std(0);out={}
    for e in ER:
        X=np.concatenate([D[q][0] for q in ER if q!=e]);y=np.concatenate([D[q][1] for q in ER if q!=e]);M=LogisticRegression(C=.05,max_iter=500).fit((X-m)/s,y);tr=M.predict_proba((X-m)/s)[:,1];p=M.predict_proba((D[e][0]-m)/s)[:,1];out[e]=(p,np.quantile(tr,[.5,.8,.9,.95,.98]))
    M=LogisticRegression(C=.05,max_iter=500).fit((mu-m)/s,np.concatenate([D[e][1] for e in ER]));print(f'target {tg:g}R, candidates',len(mu),'weights',' '.join('%s %+.2f'%(a,b) for a,b in zip(NF,M.coef_[0])))
    for q,nm in enumerate(('top 50%','top 20%','top 10%','top 5%','top 2%')):
        s_=[];R=[];W=[]
        for e in ER:
            k=out[e][0]>=out[e][1][q];s_.append('%d: %.0f%% %+.2f'%(k.sum(),100*D[e][1][k].mean() if k.any() else 0,D[e][2][k].mean() if k.any() else 0));R.append(D[e][2][k]);W.append(D[e][3][k]//604800)
        x=np.concatenate(R);w=np.concatenate(W);b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));print(f'  {nm:8s} n {len(x):5d} mean {x.mean():+.3f} t {b.sum()/np.sqrt((b**2).sum()):+.1f} | '+' | '.join(s_))
