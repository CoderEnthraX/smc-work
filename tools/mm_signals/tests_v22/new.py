# v2.1: the switches, the early warning, the arrow filter - worked out again outside the file
from run2 import *
import trend as T
from off import SYM
def exp(d,i0,sec,na=14):
    o,h,l,c=(np.array(x) for x in(d.Ol,d.Hl,d.Ll,d.Cl));n=len(c);tab=T.table(sec).iloc[i0:i0+n];M=tab[['m60','m120','m250']];up=M.gt(0).all(axis=1).values;dn=M.lt(0).all(axis=1).values;tr_=np.where(up,1,np.where(dn,-1,0))
    pc=np.r_[c[0],c[:-1]];tr=np.maximum(h,pc)-np.minimum(l,pc);tr[0]=h[0]-l[0];A=pd.Series(tr).rolling(14).apply(lambda x:(x*np.arange(1,15)).sum()/105,raw=True).values
    H=pd.Series(h).rolling(120).max().values;L=pd.Series(l).rolling(120).min().values;dr=0;ex=None;E=[]
    for i in range(119,n):
        u=h[i]>=H[i];v=l[i]<=L[i];nd=1 if u and not v else -1 if v and not u else dr
        if nd!=dr or (dr==1 and h[i]>ex) or (dr==-1 and l[i]<ex):
            dr=nd;ex=h[i] if dr==1 else l[i];s=-dr;rg=h[i]-l[i]
            if rg>1.5*A[i-1] and (c[i]-l[i] if s==1 else h[i]-c[i])>=.7*rg-1e-6:E.append((i,s,tr_[i]==s))
    return E,tr_
def env_(d,ov,rq,**k):return make2(d,ov,rq,vis=(d.TMl[-150],d.TMl[-1]),**k)
def lab(e,f):return sorted((o.d['x'],o.d['yloc'] in('below',)) for o in e.reg.objs['label'] if not o.dead and f(o.d))
def cells(e):return {q:(v['text'],v['tooltip']) for q,v in e.reg.objs['table'][0].d['cells'].items()}
J=[(60,'2024-04-03',5000),(300,'2024-03-01',5000),(900,'2025-01-20',5000),(3600,'2024-01-02',5000),(180,'2022-06-27',5000),(14400,'2022-02-01',4000)]
def go(sec,a,n):
    d,i0=win(sec,a,n);rq=Req(cand(86400));E,tr_=exp(d,i0,sec);W=[];say=lambda *x:W.append(x)
    circ=lambda q:q.get('style')=='circle';strong=lambda q:q.get('text')=='Strong';dia=lambda q:q.get('style')=='diamond';vis_=lambda e:sum(1 for k in('label','line','box') for o in e.reg.objs[k] if not o.dead and not isna(o.d.get('x',o.d.get('x1',o.d.get('left')))))
    # kinds
    R={}
    for nm,ov in(('T',dict(xTr=True)),('S',dict(xSt=True)),('B',dict(xTr=True,xSt=True)),('N',dict(xTl=True))):
        for sy in(True,False):
            e=env_(d,dict(ov,xSys=sy,xTa=True),rq);al=[x for x in run(e)];R[nm,sy]=(e,[str(x[1]) for x in al if 'TREND' in str(x[1])],len(al))
    e=R['B',True][0];full=[(x.t,x.d,bool(x.st)) for x in e.g['tg']];ns=e.g['rcS'].n;nt=e.g['rcT'].n
    aB=R['B',True][1];aS=R['S',True][1];aT=R['T',True][1]
    if aS!=[x for x in aB if 'STRONG' in x] or aT!=[x for x in aB if 'STRONG' not in x]:say('kinds alerts',len(aB),len(aS),len(aT))
    for nm,f in(('T',lambda x:not x[2]),('S',lambda x:x[2]),('B',lambda x:1),('N',lambda x:1)):
        for sy in(True,False):
            e2,a2,na2=R[nm,sy];g=e2.g;q=[(x.t,x.d,bool(x.st)) for x in g['tg']]
            if any(not f(x) for x in q) or [x for x in full if f(x)]!=q[-len([x for x in full if f(x)]):] and [x for x in full if f(x)]:say('kinds',nm,sy)
            if (g['rcS'].n,g['rcT'].n)!=(ns if nm!='T' else 0,nt if nm!='S' else 0):say('board',nm,g['rcS'].n,g['rcT'].n)
            if len(lab(e2,strong))>0 and nm in('T','N') or len(lab(e2,dia))>0 and nm in('S','N'):say('marks',nm)
            if a2!=R[nm,True][1]:say('alerts sys',nm)
            c=cells(e2)
            if not sy:
                if na2!=len(a2):say('main alerts while OFF',nm,na2,len(a2))
                bad=[o.d for k in('label','line') for o in e2.reg.objs[k] if not o.dead and not isna(o.d.get('x',o.d.get('x1'))) and not(k=='label' and (strong(o.d) or dia(o.d) or 'Trend' in str(o.d.get('text')) or 'Strong' in str(o.d.get('text')))) and not(k=='line' and nm=='N')]
                if bad:say('drawn while OFF',nm,len(bad),str(bad[0])[:200])
                if set(q[1] for q in c)-{0,1}-({2} if nm in 'TB' else set())-({3} if nm in 'SB' else set()):say('rows',nm,sorted(c))
                if nm=='B' and full and str(round(e2.g['tg'][-1].r.en,3))[:6] not in c[(0,1)][0]:say('row 1',c[(0,1)])
            else:R[nm,'c']=c
    # early warnings
    for et in(False,True):
        for sy in(True,False):
            e2=env_(d,dict(xEw=True,xEt=et,xSys=sy,xTa=True),rq);al=[(i,str(x)) for i,x in run(e2) if 'EARLY' in str(x)];w=[(i,s) for i,s,t_ in E if t_ or not et];g=[(i,1 if 'WARNING BUY' in x else -1) for i,x in al]
            if w!=g:say('early',et,sy,len(w),len(g),[x for x in w if x not in g][:3],[x for x in g if x not in w][:3])
            L=lab(e2,circ);wl=sorted((d.TMl[i],s==1) for i,s in w[-40:])
            if L!=wl:say('early labels',et,sy,len(L),len(wl))
    # arrows with the trend
    arr=lambda q:q.get('text') in('🠅','🠇');b=env_(d,dict(iKeep=100,xAc=True),rq);A=[];seen=set()
    def each(en,i):
        for s in list(en.g['sg'])[-2:]+list(en.g['xg'])[-2:]:
            if s.b==i and (s.sb,s.b,id(s)) not in seen:seen.add((s.sb,s.b,id(s)));A.append((i,s.d))
    a1=run(b,each=each);f=env_(d,dict(iKeep=25,xAf=True,xAc=True),rq);a2=run(f);w=sorted(x for x in lab(b,arr) if tr_[d.TMl.index(x[0])]!=0)
    dl=lambda e:sorted((o.d['x'],o.d['text']) for o in e.reg.objs['label'] if not o.dead and arr(o.d));w=[x for x in dl(b) if tr_[d.TMl.index(x[0])]==(1 if x[1]=='🠅' else -1)]
    if dl(f)!=w:say('filter arrows',len(dl(f)),len(w))
    ma=lambda al:[(i,str(x)) for i,x in al if str(x)[8:].startswith('M') or 'Major ' in str(x) or 'Minor ' in str(x)];pk=lambda al:[(i,x) for i,x in ma(al)]
    k1=[(i,x) for i,x in pk(a1) if not('Major ' in x or 'Minor ' in x) or tr_[i]==(1 if ' BUY ' in x else -1)]
    if k1!=pk(a2):say('filter alerts',len(k1),len(pk(a2)))
    ac=sum(tr_[i]==s for i,s in A);cn=f.g['rcA'].n+sum(isna(q.en) for q in f.g['rcA'].q)
    if ac!=cn:say('filter board',ac,cn)
    ca,cb=cells(b),cells(f);x=[q for q in ca if q[1]<6 and ca[q]!=cb.get(q)]
    if x:say('filter table',x)
    print(sec,a,'signals strong %d trend %d | early %d (trend %d) | arrows %d with trend %d shown %d | WRONG %d %s'%(ns,nt,len(E),sum(x[2] for x in E),len(A),ac,len(dl(f)),len(W),W[:3]),flush=True);return len(W)
if __name__=='__main__':
    for j in map(int,sys.argv[1].split(',')):go(*J[j])
