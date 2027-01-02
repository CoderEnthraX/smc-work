"""one setting for all charts 5m - 4h: every method, hidden parts, luck; the chosen marks are saved for comb.py. python3 pool.py group-number threads"""
from scan import *
GN=['BO1','BO1 + big trend','Best BO','Best BO + big trend'];SE=[300,900,1800,3600,7200,10800,14400]
def shift(t,a,u):
    """results moved along the calendar by the share u of the whole time, the same for every chart"""
    T0,T1=1.3e9,1.79e9;x=T0+(t-T0+u*(T1-T0))%(T1-T0);return a[np.minimum(np.searchsorted(t,x),len(a)-1)]
if __name__=='__main__':
    gn=GN[int(sys.argv[1])];nb.set_num_threads(int(sys.argv[2]));K=40 if sys.argv[1] in '02' else 100;rng=np.random.default_rng(5);D=[];T0=time.time()
    U=rng.uniform(.02,.98,K)
    for s in SE:
        f,o=load(s);g=groups(f,s)[gn].sort_values('t',kind='stable');a=g.a.values;bl=g.b.values.astype(np.int64);D.append((s,g,o,[cum(o,j) for j in range(3)],a,bl,np.bincount(bl,minlength=NB).astype(float),np.bincount(bl,a,NB),a.std(),max(12,.04*len(g)),np.stack([shift(g.t.values,a,u) for u in U],1)))
    out={};fam=np.full(K,-99.)
    for k,(nm,vs,lim) in M.items():
        B=None;hid=[None]*NB;lk=np.full(K,-99.);one=k in(13,17);npos=nall=0
        for sp in range(3 if k!=19 else 1):
            for w in range(len(vs)):
                T=0;H=[0]*NB;LS=0;CC=[]
                for s,g,o,CU,a,bl,N,S,sd,mn,AL in D:
                    Z=binn(raw(k,w,g,o,sp,CU[sp]),lim);C,A=count(Z,a,bl,len(lim),NB);c,ss=C.sum(3),A.sum(3);t=tv(c,ss,len(g),a.sum(),sd,mn);T=T+t;CC.append((C,A))
                    for b in range(NB):H[b]=H[b]+tv(c-C[...,b],ss-A[...,b],len(g)-N[b],a.sum()-S[b],sd,mn*.8)
                    LS=LS+tv(c[...,None],lucky(Z,AL,len(lim)),len(g),AL.sum(0),sd,mn)
                f=lambda T:smooth(np.where(T>-50,T/len(SE)**.5,-99.),one)
                x=f(T);p=np.unravel_index(np.argmax(x),x.shape);ok=T>-50;nall+=ok.sum();npos+=(T[ok]>0).sum()
                if B is None or x[p]>B[0]:B=(x[p],sp,w,p,T[p]/len(SE)**.5)
                for b in range(NB):
                    y=f(H[b]);q=np.unravel_index(np.argmax(y),y.shape)
                    if hid[b] is None or y[q]>hid[b][0]:hid[b]=(y[q],sp,w,q,[(C[q+(b,)],A[q+(b,)]) for C,A in CC])
                lk=np.maximum(lk,f(LS).reshape(-1,K).max(0))
        fam=np.maximum(fam,lk);out[k]=dict(B=B,hid=hid,luck=(lk>=B[0]).mean(),pos=npos/max(nall,1))
    for k,r in out.items():r['fam']=(fam>=r['B'][0]).mean()
    pickle.dump(out,open(P+'pool%s.pk'%sys.argv[1],'wb'))
    print('=====',gn,'%.0fs'%(time.time()-T0))
    for k,r in sorted(out.items(),key=lambda z:-z[1]['B'][0]):
        x,sp,w,p,t=r['B'];lim=M[k][2];l=[];
        hn=np.array([[c for c,_ in h[4]] for h in r['hid']]);hs=np.array([[q for _,q in h[4]] for h in r['hid']]);hd=[]
        for j,(s,g,o,CU,a,bl,N,S,sd,mn,AL) in enumerate(D):
            q=np.nan_to_num(raw(k,w,g,o,sp,CU[sp])[p[0],p[1]],nan=-1e9)>=lim[p[2]]-1e-6;l.append('%+.2f/%+.2f'%(a[q].mean(),a[~q].mean()));hd.append(hs[:,j].sum()/max(1,hn[:,j].sum())-(a.sum()-hs[:,j].sum())/max(1,len(a)-hn[:,j].sum()))
        print('%2d %-36s sp%d v%d n%2d m%3d >=%.3g t%.1f share %2.0f%% luck %.2f fam %.2f pos%3.0f%% | hidden gain %+.3f (%d/7) | %s'%(k,nm if 0 else M[k][0][:36],sp,w,NS[p[0]],MS[p[1]],lim[p[2]],t,100*sum((np.nan_to_num(raw(k,w,g,o,sp,CU[sp])[p[0],p[1]],nan=-1e9)>=lim[p[2]]-1e-6).sum() for s,g,o,CU,*_ in D)/sum(len(d[1]) for d in D),r['luck'],r['fam'],100*r['pos'],np.mean(hd),sum(h>0 for h in hd),' '.join(l)))
