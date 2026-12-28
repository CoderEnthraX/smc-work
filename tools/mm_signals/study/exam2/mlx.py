"""second exam: the machine-learning score and the points model, trained on ALL search years, on the hidden years"""
from exam import *
from model import *
from lr1 import facts,cand,NF
from sklearn.linear_model import LogisticRegression
MIN=('dlt','dlq','cvddiv','skew','u_rv','late')
def hid(): 
    P=parts(False);return {k:P[k] for k in('15','16','17','18a','18b','19','20')}
def feat(nm):
    return feats(nm,900)
if __name__=='__main__':
    w=sys.argv[1];P=hid()
    if w=='points':
        for tg in(1.,2.):
            O=cand(ER,v0=.01);X=[];y=[]
            for e,T in O.items():
                c=CL(ER[e][0],900);r=rr(T,tg,False);k=~np.isnan(r);X.append(facts(c,T['d'][k],T['i'][k]));y.append((r[k]>0).astype(int))
            X=np.concatenate(X);y=np.concatenate(y);m,s=X.mean(0),X.std(0);M=LogisticRegression(C=.05,max_iter=500).fit((X-m)/s,y);q=np.quantile(M.predict_proba((X-m)/s)[:,1],[0,.5,.8,.9,.95])
            f,wd=gen2(900,0.,lastq=0,top=0.,v0=.01);H=runx(900,f,P,cool=8);p={}
            for e,T in H.items(): c=CL(P[e][0],900);p[e]=M.predict_proba((facts(c,T['d'],T['i'])-m)/s)[:,1]
            for n,h in zip(('all','top 50%','top 20%','top 10%','top 5%'),q): sc(f'points model target {tg:g}R {n}',{e:{u:(v[p[e]>=h] if hasattr(v,'__len__') and not isinstance(v,str) else v) for u,v in T.items()} for e,T in H.items()})
    else:
        Ks=[int(x) for x in w.split(',')];D=[]
        for e,(nm,a,b) in ER.items():
            N,X,at,A=feats(nm,900);B=tf(nm,900);y=yr(B['t']);m=np.flatnonzero((y>=a)&(y<=b)&(np.arange(len(y))+1+max(Ks)<len(y)));c=[j for j in cols(N,()) if not N[j].startswith(MIN)];D.append((X[m][:,c][::3],label(B,at,m,Ks)[::3]))
        s1=np.array([1. if N[j].startswith('u_') else -1. for j in c],'f4');Xt=np.concatenate([d[0] for d in D]);yt=np.concatenate([d[1] for d in D])
        g=lgb.train(dict(P0,num_threads=2),lgb.Dataset(np.concatenate([Xt,Xt*s1]),np.r_[yt,-yt]),200);fc=lambda X:g.predict(X)-g.predict(X*s1);th=np.quantile(abs(fc(Xt)),[.5,.8,.9,.95])
        F={}
        for nm in {v[0] for v in P.values()}: N2,X,at,A=feats(nm,900);assert N2==N;F[nm]=fc(X[:,c])
        for q,n in enumerate(('strongest half','strongest 20%','strongest 10%','strongest 5%')):
            for st,sn in((('low',100,0.),'100-candle stop'),(('atr',4.),'4 ATR stop')):
                sc(f'ML {w} {n} {sn}',runx(900,lambda c:(F[c.nm]>=th[q],F[c.nm]<=-th[q]),P,stop=st,cool=16))
        # forecast against the real move, all candles
        for nm in F:
            B=tf(nm,900);at=feats(nm,900)[2];y=yr(B['t']);m=np.flatnonzero((np.arange(len(y))+1+max(Ks)<len(y))&(y>=2015)&(y<=2020));l=label(B,at,m,Ks);p=F[nm][m];k=abs(p)>=th[1];print('  ',nm,'candles',len(m),'correlation %.3f'%np.corrcoef(p,l)[0,1],'strongest 20%%: right direction %.1f%%'%(100*(np.sign(p[k])==np.sign(l[k])).mean()),flush=True)
