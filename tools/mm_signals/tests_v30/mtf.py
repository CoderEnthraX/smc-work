# add-on 8 (main trade not against the big trend) on the file's own Pine: orders, fills; + follow arrows never touch the old drawings
from off import *
import trend as T
def go(k):
    sec,a,n,sym=J[k];n=min(n,3500);d,i0=win(sec,a,n);n=len(d.Tl);rq=Req(cand(86400));M=T.table(sec).iloc[i0:i0+n][['m60','m120','m250']];tr=np.where(M.gt(0).all(axis=1),1,np.where(M.lt(0).all(axis=1),-1,0))
    B=[];st={}
    for on in(False,True):
        L=[];pv=[None]
        def each(e,i):
            m=e.g['mt'];cur=None if isna(m) or m is None else (m.d,m.st,round(m.en,3),m.b,bool(m.co))
            if on and cur and cur[1]==0 and tr[i]==-cur[0]:B.append(('waiting against',i,cur))
            if cur and cur!=pv[0]:L.append((i,)+cur)
            pv[0]=cur
        e=make2(d,dict(nFo=False,nMt=on,xMc=True),rq,vis=(d.TMl[-150],d.TMl[-1]));al=run(e,each=each);st[on]=(L,e.g['rcM'].n,al,e)
    # separate replay: orders of the OFF run that were with / neutral all the time must be in the ON run too
    A,Bn=st[False][0],st[True][0];ga=[x for x in A if x[2]==0 and tr[x[0]]!=-x[1]];new=[x for x in Bn if x[2]==0];miss=[x for x in ga if x not in new]
    can=sum('big trend is against' in str(x) for _,x in st[True][2])
    # one switch at a time does not touch the others
    base=make2(d,dict(nFo=False),rq,vis=(d.TMl[-150],d.TMl[-1]));a0=run(base);f=make2(d,dict(nFo=True,nLi=True,nSc=True,nAl=True),rq,vis=(d.TMl[-150],d.TMl[-1]));a1=run(f)
    q=lambda e:sorted(repr(sorted((x,y) for x,y in o.d.items() if x not in('cells','rows'))) for k in('line','label','box') for o in e.reg.objs[k] if not o.dead);x,y=q(base),q(f);lost=[z for z in x if z not in y]
    oth=[z for z in y if z not in x and 'ollow' not in z and "'x1', nan" not in z and '△' not in z and '▽' not in z and "'▲'" not in z]
    # price texts may move apart when the follow lines stand near: compare without y
    al1=[z for z in a1 if 'FOLLOW' not in str(z)]
    cx,cy=base.reg.objs['table'][0].d['cells'],f.reg.objs['table'][0].d['cells'];ce=[z for z in cx if repr(cx[z])!=repr(cy.get(z))]
    print(sec,sym,'orders/trades off',sum(z[2]==0 for z in A),st[False][1],'on',len(new),st[True][1],'cancelled',can,'WRONG',len(B),B[:2],'missing',len(miss),miss[:3],'| follow ON: old drawings changed',len(lost),[z[:160] for z in lost[:3]],'alerts same',a0==al1,'cells changed',len(ce),flush=True)
if __name__=='__main__':
    for k in map(int,sys.argv[1].split(',')):go(k)
