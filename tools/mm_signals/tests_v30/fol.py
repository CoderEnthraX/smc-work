# follow arrows of the file's own Pine = the study's separate code (N, dip, stop), big trend, results 1R-3R, lines, alerts, labels
from run2 import *
sys.path.insert(0,S_+'best')
import trend as T,eng as EN,cont as C
def rule(d,i0,sec,N,X,W):
    o,h,l,c=(np.array(x,float) for x in(d.Ol,d.Hl,d.Ll,d.Cl));pc=np.r_[c[0],c[:-1]];at=EN.wma(np.maximum(h,pc)-np.minimum(l,pc),14);q=np.diff(EN.wma(c,14),prepend=np.nan);u=q>1e-7;v=q<-1e-7;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
    B,D,F=EN.events(h,l,EN.roll(h,N,1),EN.roll(l,N,-1));A=C.sig(B,D,h,l,c,at,tu,td,X,False)
    M=T.table(sec).iloc[i0:i0+len(c)][['m60','m120','m250']];tr=np.where(M.gt(0).all(axis=1),1,np.where(M.lt(0).all(axis=1),-1,0))
    out=[]
    for i,_,s in A:
        a=max(0,i-W+1);sl=l[a:i+1].min() if s==1 else h[a:i+1].max()
        if s*(c[i]-sl)<=0:continue
        k=0;st=None;e=o[i+1] if i+1<len(c) else np.nan;rk=s*(e-sl)
        if rk>0:
            for m in range(i+1,len(c)):
                if s*((l[m] if s==1 else h[m])-sl)<=0:st=m;break
                k=max(k,min(3,int(s*((h[m] if s==1 else l[m])-e)/rk+1e-9)))
                if k==3:break
        out.append((int(i),int(s),float(sl),int(tr[i]),k,st is not None,rk>0))
    return out
J=[(60,'2024-05-06',5000),(300,'2025-03-03',5000),(900,'2025-01-20',5000),(3600,'2024-01-02',5000),(14400,'2022-02-01',4000),(1800,'2023-02-01',5000),(180,'2022-06-27',5000),(7200,'2023-01-03',4000),(10800,'2023-01-03',4000),(86400,'2021-02-01',1300)]
P=[dict(),dict(nFn=360,nFx=3.0,nFs=30),dict(nAg=False,nFn=60,nFx=1.0,nFs=80)]
def go(j,p,xs=True):
    sec,a,n=J[j];d,i0=win(sec,a,n);n=len(d.Tl);rq=Req(cand(86400));ov=P[p];G=dict(nFo=True,nLi=True,nSc=True,nAl=True,xSys=xs,**ov)
    e=make2(d,G,rq,vis=(d.TMl[-150],d.TMl[-1]));al=[(i,str(x)) for i,x in run(e) if 'FOLLOW' in str(x)]
    w=[x for x in rule(d,i0,sec,ov.get('nFn',120),ov.get('nFx',2.),ov.get('nFs',50)) if ov.get('nAg',True) or x[3]!=-x[1]];bad=[]
    f=lambda x:'%.3f'%x
    g=[(i,1 if 'FOLLOW BUY' in x else -1,x.split('SL ')[1].split(' ')[0],1 if 'agrees' in x else -1 if 'AGAINST' in x else 0) for i,x in al];ww=[(i,s,f(sl),t*s) for i,s,sl,t,*_ in w]
    if g!=ww:bad.append(('signals',len(g),len(ww),[x for x in g if x not in ww][:3],[x for x in ww if x not in g][:3]))
    r=e.g['rcF'];z=[x for x in w if x[6]];ex=[len(z)]+[sum(x[4]>=k for x in z) for k in(1,2,3)]+[sum(x[5] and x[4]<k for x in z) for k in(1,2,3)];got=[r.n,r.r1,r.r2,r.r3,r.s1,r.s2,r.s3]
    if ex!=got:bad.append(('score',ex,got))
    L=sorted((o.d['x'],str(o.d['text']).strip()) for o in e.reg.objs['label'] if not o.dead and str(o.d.get('text')).strip() in('▲','▼','△','▽'));m={(1,1):'▲',(1,0):'▲',(1,-1):'△',(-1,1):'▼',(-1,0):'▼',(-1,-1):'▽'};wl=sorted((d.TMl[i],m[s,t*s]) for i,s,_,t,*_ in w[-60:])
    if L!=wl:bad.append(('labels',len(L),len(wl)))
    pl=sorted((o.d['x'],o.d['textcolor'][1]) for o in e.reg.objs['label'] if not o.dead and str(o.d.get('text')).strip() in('▲','▼','△','▽'));wp=sorted((d.TMl[i],55 if t==0 else 0) for i,s,_,t,*_ in w[-60:])
    if pl!=wp:bad.append(('pale',pl[:2],wp[:2]))
    c=e.reg.objs['table'][0].d['cells'];tx=sorted(str(o.d['text']) for o in e.reg.objs['label'] if not o.dead and str(o.d.get('text')).startswith('Follow') and not isna(o.d['x']))
    print(sec,ov,'arrows',len(w),'with/neutral/against',[sum(x[3]*x[1]==q for x in w) for q in(1,0,-1)],c[(0,15)]['text'],tx,'WRONG',len(bad),bad,flush=True);return len(bad)
if __name__=='__main__':
    for x in sys.argv[1].split(','):go(int(x[0]),int(x[1]),x[2:]!='n')
