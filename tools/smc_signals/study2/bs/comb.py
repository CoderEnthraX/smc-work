"""combinations of 2, 3 or 'at least k' of the 19 readings (their one setting for all charts). Chosen on 5 time parts, checked on the hidden 6th; then the final choice on gold 2004-11 + 2018-20 and 11 pairs. python3 comb.py group-number"""
from scan import *;from pool import GN,SE,shift;from exam import PR;from itertools import combinations
z=sys.argv[1];gn=GN[int(z)];O=pickle.load(open(P+'pool%s.pk'%z,'rb'));KS=list(O)
def marks(f,o,s,small=False,hid=None):
    g=groups(f,s)[gn].sort_values('t',kind='stable');q=[]
    for k in KS:
        _,sp,w,p=(O[k]['B'] if hid is None else O[k]['hid'][hid])[:4];q.append(np.nan_to_num(raw(k,w,g,o,2 if small and s==900 and sp<2 else sp)[p[0],p[1]],nan=-1e9)>=M[k][2][p[2]]-1e-6)
    return g,np.array(q)
CB=[c for r in(1,2,3) for c in combinations(range(len(KS)),r)];NC=len(CB)+len(KS)+1
def allc(q,cols):
    """sum of every column of cols over the signals of every combination; rows = combinations, then 'at least j of 19'"""
    R=np.empty((NC,cols.shape[1]))
    for j,c in enumerate(CB):R[j]=cols[q[list(c)].all(0)].sum(0)
    n=q.sum(0)
    for j in range(len(KS)+1):R[len(CB)+j]=cols[n>=j].sum(0)
    return R
def name(j):return ' + '.join(M[KS[c]][0].split(':')[0].split(' (')[0][:34] for c in CB[j]) if j<len(CB) else 'at least %d of 19'%(j-len(CB))
if __name__=='__main__':
    D=[(s,)+load(s) for s in SE]
    def score(hid,rolls=0):
        """combined t over the charts, without the time part 'hid'"""
        T=0;TL=0;H=[];U=np.random.default_rng(3).uniform(.02,.98,rolls)
        for s,f,o in D:
            g,q=marks(f,o,s,hid=hid);a=g.a.values;b=g.b.values;tr=np.ones(len(g),bool) if hid is None else b!=hid;x=np.c_[np.ones(len(g)),a]
            R=allc(q[:,tr],x[tr]);N,S=x[tr].sum(0);sd=a.std();mn=max(10,.03*N);T=T+tv(R[:,0],R[:,1],N,S,sd,mn)
            if hid is not None:H.append((allc(q[:,~tr],x[~tr]),x[~tr].sum(0)))
            if rolls:AL=np.stack([shift(g.t.values,a,u) for u in U],1);Rl=allc(q,AL);TL=TL+tv(R[:,:1],Rl,N,AL.sum(0),sd,mn)
        return T/7**.5,H,(TL/7**.5 if rolls else None)
    T,_,TL=score(None,60);o_=np.argsort(-T);luck=(TL.max(0)>=T[o_[0]]).mean();print('=====',gn,len(T),'combinations; best t %.2f, luck %.2f'%(T[o_[0]],luck))
    hs=[]
    for b in range(NB):
        t,H,_=score(b);j=int(np.argmax(t));r=np.sum([[h[j,0],h[j,1],x[0]-h[j,0],x[1]-h[j,1]] for h,x in H],0);hs.append(r);print('  without part %d: %-90s hidden %+.3f (%d) rest %+.3f'%(b+1,name(j),r[1]/max(r[0],1),r[0],r[3]/max(r[2],1)))
    r=np.sum(hs,0);print('  HIDDEN TOGETHER %+.3f (%d) against %+.3f'%(r[1]/r[0],r[0],r[3]/r[2]))
    top=list(o_[:6]);E={}
    for mk in ['XK']+PR:
        for s in SE[1:]:
            f,o=load('%d%s'%(s,mk));g,q=marks(f,o,s,True);E[mk,s]=(allc(q,np.c_[np.ones(len(g)),g.a,g.w4]),np.array([len(g),g.a.sum(),g.w4.sum()]))
    def ag(j,it):
        R=np.sum([E[i][0][j] for i in it],0);Z=np.sum([E[i][1] for i in it],0)-R;return '%+.3f %2.0f%% (%d) / rest %+.3f %2.0f%%'%(R[1]/max(R[0],1),100*R[2]/max(R[0],1),R[0],Z[1]/max(Z[0],1),100*Z[2]/max(Z[0],1))
    for j in top:
        l=[]
        for s,f,o in D:g,q=marks(f,o,s);m=q[list(CB[j])].all(0) if j<len(CB) else q.sum(0)>=j-len(CB);l.append('%s %+.2f(%d) %2.0f%%'%(s//60,g.a.values[m].mean(),m.sum(),100*g.w4.values[m].mean()))
        print('%-100s t%.1f | %s\n      gold other years %s | pairs %s'%(name(j),T[j],' '.join(l),ag(j,[('XK',s) for s in SE[1:]]),ag(j,[(p,s) for p in PR for s in SE[1:]])))
    for nm,it in(('gold other years',[('XK',s) for s in SE[1:]]),('pairs',[(p,s) for p in PR for s in SE[1:]])):
        R=np.sum([E[i][0] for i in it],0);Z=np.sum([E[i][1] for i in it],0);ok=(R[:,0]>60)&(Z[0]-R[:,0]>60)&(T>-50);d=R[:,1]/np.maximum(R[:,0],1)-(Z[1]-R[:,1])/np.maximum(Z[0]-R[:,0],1)
        print('rank link first data -> %s: %.2f; top 50 gain there %+.3f, all %+.3f'%(nm,pd.Series(T[ok]).corr(pd.Series(d[ok]),method='spearman'),d[ok][np.argsort(-T[ok])[:50]].mean(),d[ok].mean()))
