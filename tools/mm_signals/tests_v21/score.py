# scoreboards, 1R - 3R lines, table rows, open-candle arrow, 'both touched' text: worked out again outside the file
from run2 import *
from off import SYM,snap
def walk(d,L,upto,fillbar):                   # L = (dir,entry,stop,first candle): counts like the table row
    H,Lo=np.array(d.Hl),np.array(d.Ll);n=0;r=[0]*3;s=[0]*3
    for dr,en,sl,i in L:
        rk=dr*(en-sl)
        if not rk>0:continue
        n+=1;hi=H[i:upto+1];lo=Lo[i:upto+1];st=np.flatnonzero((lo<=sl) if dr==1 else (hi>=sl));st=st[0] if len(st) else 10**9
        for k in(1,2,3):
            a=i+(1 if fillbar else 0);x=(H[a:upto+1]>=en+k*rk-1e-7) if dr==1 else (Lo[a:upto+1]<=en-k*rk+1e-7);x=np.flatnonzero(x);x=x[0]+(1 if fillbar else 0) if len(x) else 10**9
            if x<st and x<10**9:r[k-1]+=1
            elif st<10**9:s[k-1]+=1
    return n,r,s
def cells(e):return {q:(v['text'],v['tooltip']) for q,v in e.reg.objs['table'][0].d['cells'].items()}
def pct(r,s):return '--' if r+s==0 else '%d%%'%int(np.floor(100*r/(r+s)+.5))
def lines(e,nm):return {o.lb.d['text']:round(o.ln.d['y1'],6) for o in e.g[nm] if not isna(o.lb.d['x'])}
def go(sec,a,n,sym,ov=None):
    d,_=win(sec,a,n)
    if sym=='eur':
        f=lambda x:[round(.45+v*2.5e-4,5) for v in x];d=Data(sec,d.Tl,f(d.Ol),f(d.Hl),f(d.Ll),f(d.Cl))
    ty,b,q,tz,tk,pp,tc=SYM[sym];m15=None
    if sec<900:t0=pd.Timestamp(a,tz='UTC').timestamp();c=cand(900);m15=[x[(c[0]>t0-86400*40)&(c[0]<t0+86400*90)] for x in c]
    rq=Req(cand(86400),m15);o=dict(ALL);o.update(ov or {})
    def mkx(dd,**k):
        e=make2(dd,o,rq,tick=tk,**k);y=e.g['syminfo'];y.type=ty;y.basecurrency=b;y.currency=q;y.timezone=tz;y.ticker=tc;return e
    e=mkx(d,vis=(d.TMl[-150],d.TMl[-1]));AR=[];MA=[];both=[0];seen=set();st=[None];TR=[];SP=dict(swing=[],hit=[],both=[]);XG=[0]
    def each(en,i):
        g=en.g
        for s in list(g['sg'])[-2:]+list(g['xg'])[-2:]:
            if s.b==i and (s.sb,s.b) not in seen:seen.add((s.sb,s.b));AR.append((s.d,s.sp,i));SP['swing'].append(i) if s.sb==i else None;XG[0]+=any(s is y for y in g['xg'])
        for x in(g['mt'],g['ml']):
            if not isna(x) and not x.co and x.st>=1 and x.t==d.TMl[i] and (not MA or MA[-1][3]!=i):MA.append((x.d,x.en,x.sl,i))
        if g['tg'] and (not TR or TR[-1][3]!=g['tg'][-1].t):x=g['tg'][-1];TR.append((x.d,x.r.en,x.r.sl,x.t,x.st))
        x=(len(TR),g['tg'][-1].r.k,g['tg'][-1].r.x) if g['tg'] else None
        if x and st[0] and x[0]==st[0][0] and x!=st[0]:SP['hit'].append(i)
        st[0]=x;x=g['ml']
        if not isna(x) and x.st==3:
            t=(d.Hl[i]>=x.tp) if x.d==1 else (d.Ll[i]<=x.tp)
            if g['coE']==i and bool(x.bt)!=t:both[0]+=1000
            both[0]+=g['coE']==i and t
            if g['coE']==i and t:SP['both'].append(i)
    run(e,each=each);N=len(d.Tl)-1;c=cells(e);bad=[]
    def cmp_(row,nm,L,f):
        w=walk(d,L,N,f);t='%s %d   1R %s  2R %s  3R %s'%(nm,w[0],*[pct(w[1][k],w[2][k]) for k in range(3)])
        if c[(0,row)][0]!=t:bad.append((nm,c[(0,row)][0],t))
        for k in range(3):
            if '%dR: %d reached, %d stopped'%(k+1,w[1][k],w[2][k]) not in c[(0,row)][1]:bad.append((nm,'tip',k))
        return t
    A=cmp_(14,'Arrows',[(x,d.Ol[i+1],p,i+1) for x,p,i in AR if i<N],False);M=cmp_(13,'MAIN',MA,True)
    if sec<=14400:
        w=[]
        for q,part in(((True,1),) if (ov or {}).get('xTr')==False else ((False,1),(True,2))):
            w_=walk(d,[(x,en,sl,d.TMl.index(t)) for x,en,sl,t,s_ in TR if bool(s_)==q],N,False);w.append(w_);z_=c[(0,7)][1].split('chart: ')[part]
            if z_.split('\n')[0]!=str(w_[0]) or any('%dR: %d reached, %d stopped'%(k+1,w_[1][k],w_[2][k]) not in z_ for k in range(3)):bad.append(('trend row',q,z_[:80],w_))
    else:w=(c[(0,7)][0],)
    # moments: the same data cut at random candles, last candle still open
    rnd=np.random.default_rng(sec);cnt=dict(early=0,mr=0,tl=0,both=0,none=0);J_=[x[2] for x in AR if x[2]>900]
    aim=[(q,[x for x in v if x>900][-8:]) for q,v in SP.items()];aim=[x for q,v in aim for x in v];cnt.update({q:len(v) for q,v in SP.items()},own=XG[0])
    for z in range(12+len(aim)):
        k=aim[z-12] if z>=12 else int(J_[int(rnd.integers(len(J_)))]) if z%2==0 and J_ else int(rnd.integers(900,N));p=k+1
        d3=Data(sec,*[x[max(0,p-3000):p] for x in(d.Tl,d.Ol,d.Hl,d.Ll,d.Cl)]);e1=mkx(d3,vis=(d3.TMl[-150],d3.TMl[-1]),now=d3.TMl[-1]+sec*1000-1500);run(e1);e2=mkx(d3,vis=(d3.TMl[-150],d3.TMl[-1]));run(e2)
        cl=[s for s in list(e2.g['sg'])[-2:]+list(e2.g['xg'])[-1:] if s.b==len(d3.Tl)-1];ea=[x for x in e1.reg.objs['label'] if not x.dead and 'STILL OPEN' in str(x.d.get('tooltip')) and x.d['text'] in('🠅','🠇')]
        if bool(cl)!=bool(ea) or (cl and (ea[0].d['text']=='🠅')!=(cl[-1].d==1)):bad.append(('early',k,len(cl),len(ea)))
        c1=cells(e1);c2=cells(e2);cnt['early']+=bool(cl)
        for q in((1,4),(2,4),(1,5),(2,5)):
            if cl and c2.get((2,q[1]),('',))[0]=='0 bars' and c1.get(q,('',))[0]!=c2.get(q,('',))[0]:bad.append(('early table',k,q,c1.get(q),c2.get(q)))
        L=lines(e1,'xMw');mt={x:y for x,y in lines(e1,'xMw').items()};nmT=[(g_,e1.g[g_]) for g_ in('rEn','rSl')];en,sl=[None if isna(x.lb.d['x']) else x.p for _,x in nmT]
        if en is None:
            if L:bad.append(('R lines without a trade',k,L))
        else:
            want=sorted(round(en+(en-sl)*j,6) for j in(1,2,3));cnt['mr']+=1
            if [round(x,6) for x in sorted(L.values())]!=want or len(L)!=3:bad.append(('R lines',k,L,want))
        L=lines(e1,'xTw');tg=e1.g['tg']
        if L:
            cnt['tl']+=1;x=tg[-1];i=d3.TMl.index(x.t);en,sl,dr=x.r.en,x.r.sl,x.d;w_=walk(d3,[(dr,en,sl,i)],len(d3.Tl)-1,False);hit=sum('hit' in s for s in L)
            if len(L)!=5 or [round(v,5) for v in sorted(L.values())]!=sorted(round(v,5) for v in(en,sl,en+(en-sl),en+2*(en-sl),en+3*(en-sl))) or hit!=sum(w_[1])+(w_[2][2]):bad.append(('trend lines',k,L,(en,sl,dr),w_))
        else:cnt['none']+=1
        t=c1[(0,1)][1];q=e1.g['mt'];l_=e1.g['ml'];ov_=False                    # the text: the last finished trade, also when it ends in the open candle
        h_,lo_=d3.Hl[-1],d3.Ll[-1];end=False
        if not isna(q):
            sh=(lo_<=q.sl) if q.d==1 else (h_>=q.sl);th=(h_>=q.tp) if q.d==1 else (lo_<=q.tp);fl=(lo_<=q.en) if q.d==1 else (h_>=q.en)
            if q.st==1 or (fl and q.d*(q.tp-q.en)>0):end=sh or th;ov_=sh and th
        if not end:ov_=not isna(l_) and l_.st==3 and (d3.Hl[e1.g['coE']]>=l_.tp if l_.d==1 else d3.Ll[e1.g['coE']]<=l_.tp)
        cnt['bt']=cnt.get('bt',0)+ov_
        if ov_!=('both touched' in t) and 'Last trade' in t:bad.append(('both text',k,ov_,t))
    mx={q:e.reg.nlive[q] for q in('line','label','box')};au=sum(1 for q in mx for o_ in e.reg.objs[q] if o_.auto)
    print(sec,a,sym,o and ov or '','|',A,'|',M,'| trend',w,'| both touched',both[0],'| moments',cnt,'| objects',mx,'auto-del',au,'| WRONG',len(bad),bad[:3],flush=True);return len(bad)+(both[0]>=1000)
J=[(900,'2024-01-02',5000,'gold'),(300,'2025-03-03',5000,'gold'),(60,'2024-04-08',5000,'gold'),(3600,'2023-06-01',5000,'gold'),(14400,'2022-06-01',5000,'gold'),(300,'2025-06-02',5000,'eur'),(1800,'2025-01-02',4000,'gold'),(900,'2025-08-01',4000,'eur'),(3600,'2023-06-01',5000,'gold'),(900,'2024-01-02',5000,'eur')]
if __name__=='__main__':
    for j in map(int,sys.argv[1].split(',')):go(*J[j],ov=dict(xTr=False) if j==6 else dict(iEnt='Signal close') if j==7 else dict(iTp=20.) if j==8 else dict(iCoT=5.) if j==9 else None)
