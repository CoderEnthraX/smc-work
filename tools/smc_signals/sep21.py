# signals of v2.1 (own Pine) = the rules written separately (numba study code): arrows, grades, prices, scoreboard, table, lines, alerts
import sys,re,os;from bx import *;import steng as T,eng as E;from multiprocessing import Pool
Q=dict(i_m_fvg=False,i_m_vob=False,i_m_htf=False,tblMaster=False,armShow=False,inOn=False,nnOn=False)
f2=lambda x:'%.2f'%(np.floor(x*100+.5)/100)
def one(j):
    cs,n0,n,pre,ov,live,new=j;d=B.Data(cs,n0,n,pre_days=pre);sv={**dict(sgPc=50,sgSt='Behind the CHOCH* level',sgMn='All',sgLn=True,sgTb='Bottom centre',sgAl='Off'),**ov};e=env(new,'NEW',d,{**Q,**ov},live)
    o,h,l,c=(np.array(getattr(d,k),float) for k in 'OHLC');TR,EV,CP,FP,HI,LO,_=T.structure(o,h,l,c);tu,td=T.turn(c)
    tf={60:'15',300:'60',900:'240',3600:'1D',14400:'1W',86400:'1M',604800:''}[cs]
    pc=np.r_[c[0],c[:-1]];at=E.wma(np.maximum(h,pc)-np.minimum(l,pc),14)
    if tf:r=d.tfdata(tf);hs=T.structure(*(np.array(r[k],float) for k in 'ohlc'))[0];k=np.array(r['k']);H=np.where(k>0,hs[np.maximum(k-1,0)],0)
    else:H=np.zeros(n,int)
    BG=np.zeros(n,int)
    if cs<=86400:
        r=d.tfdata('1D');dc=np.array(r['c'],float);k=np.array(r['k']);g=lambda m:np.where(k>=m,dc[np.maximum(k-m,0)],np.nan);a=np.array([g(60),g(120),g(250)]);ok=k>=250
        BG=np.where(ok&(c>a.max(0)),1,np.where(ok&(c<a.min(0)),-1,0))
    A,SL=T.pulls(TR,EV,CP,FP,HI,LO,h,l,c,sv['sgPc']/100,tu,td);i,D=A[:,0],A[:,1];q=np.where(D==1,l[A[:,2]],h[A[:,2]])
    sl=(SL if 'CHOCH' in sv['sgSt'] else q)-D*.1*at[i];m=~np.isnan(sl);A,SL,i,D,q,sl=[x[m] for x in(A,SL,i,D,q,sl)]
    G=1+(H[i]==D)+(BG[i]==D);W=T.outcome(i,D,sl,o,h,l,np.zeros(n),np.arange(1,n+1),10**9);mi={'All':1,'2/3 and 3/3':2,'Only 3/3':3}[sv['sgMn']]
    bad=[];lab=[];al=0
    sg={int(x):z for z,x in enumerate(i)}
    for b in range(n):
        e.step(b,n);z=sg.get(b)
        if live and sv['sgAl']!='Off':
            A_=[m for m,_ in e.alerts if ' signal - entry' in m];al+=len(A_)+sum(' zone: ' in m for m,_ in e.alerts)
            if (len(A_)==1)!=(z is not None and G[z]>=mi):bad.append(('alert',b,A_))
            if A_ and not A_[0].startswith(('BUY ' if D[z]==1 else 'SELL ')+'%d/3 signal - entry about %s, SL %s, 1R %s'%(G[z],f2(c[b]),f2(sl[z]),f2(2*c[b]-sl[z]))):bad.append(('altext',b,A_))
        if live and b%50==0:bad+=chkend(e,b,i,D,G,sl,W,o,h,l,c,TR,H,BG,mi,sv,d)
    bad+=chkend(e,n-1,i,D,G,sl,W,o,h,l,c,TR,H,BG,mi,sv,d)
    got=[x for x in e.reg.objs['label'] if re.search(r'^\d/3|\d/3$',x.d.get('text') or '')];exp=[z for z in range(len(i)) if G[z]>=mi]
    exp=[z for z in exp if live or n-1-i[z]<=5000]
    if len(got)!=len(exp):bad.append(('count',len(got),len(exp)))
    for x,z in zip(got,exp):
        t=x.d['text'];b=D[z]==1;a=('△' if b else '▽') if G[z]==1 else '▲' if b else '▼';tx=(a+'\n%d/3' if b else '%d/3\n'+a)%G[z];tt=x.d['tooltip'];w=100*(({1:HI,-1:LO}[D[z]][i[z]]-q[z])/({1:HI,-1:LO}[D[z]][i[z]]-SL[z]))
        v=lambda s:{1:'up',-1:'down',0:'not clear'}[s]+(' - agrees' if s==D[z] else '' if s==0 else ' - AGAINST')
        ok=t==tx and x.d['x']==i[z] and x.d['yloc']==('below' if b else 'above') and x.d['size']=={3:26,2:18,1:14}[G[z]] and x.d['textcolor'][1]==(35 if G[z]==1 else 0) and 'pullback after a %s\n'%('CHOCH' if A[z,3]==2 else 'BOS') in tt and 'pulled back %d%%'%np.floor(w+.5) in tt and 'Daily trend: '+v(BG[i[z]])+'\n' in tt and ' structure: '+v(H[i[z]])+'\nDaily' in tt and 'SL %s\n1R %s\n2R %s\n3R %s'%tuple(f2(x) for x in(sl[z],*(c[i[z]]+k*(c[i[z]]-sl[z]) for k in(1,2,3)))) in tt
        if not ok:bad.append(('label',i[z],t,tx,x.d))
    auto=sum(1 for k in('line','label','box') for x in e.reg.objs[k] if x.auto)
    return (cs,n0,n,ov,live),'signals',np.bincount(G,minlength=4)[1:].tolist(),'alerts',al,'auto-deleted',auto,'BAD' if bad else 'ok',len(bad),bad[:2]
def chkend(e,b,i,D,G,sl,W,o,h,l,c,TR,H,BG,mi,sv,d):
    """table + lines as they must be at the close of candle b"""
    bad=[];n=np.zeros((4,3),int);w=n.copy();T_=d.TMl
    st={}
    for z in np.flatnonzero(i<b):
        s=D[z];en=o[i[z]+1];r=s*(en-sl[z]);k=0;end=None
        if r<=0:st[z]=(0,i[z]+1);continue
        for y in range(i[z]+1,b+1):
            if (l[y]<=sl[z] if s==1 else h[y]>=sl[z]):end=y;break
            while k<3 and (h[y]>=en+(k+1)*r if s==1 else l[y]<=en-(k+1)*r):k+=1
            if k==3:end=y;break
        w[G[z],:k]+=1;n[G[z],:3 if end is not None else k]+=1;st[z]=(k,end)
    if sv['sgTb']!='Off':
        t=e.g['sgT'];cell=lambda k:t.d['cells'][(1,k)]['text']
        for g in(3,2,1):
            x0=1;x=' / '.join('-' if n[g,k]==0 else '%d%%'%round(100*w[g,k]/n[g,k]) for k in range(3))+'  (%d)'%n[g,0]
            if cell(7-g)!=x:bad.append(('table',b,g,cell(7-g),x))
        u=lambda v:{1:'UP',-1:'DOWN',0:'-'}[int(v)]
        if cell(2)!=u(TR[b])+' / '+u(H[b])+' / '+u(BG[b]):bad.append(('trend row',b,cell(2)))
    ze=[z for z in np.flatnonzero(i<=b) if G[z]>=mi];L=e.g['sgLi']
    if ze and sv['sgLn']:
        z=ze[-1];k,end=st.get(z,(0,None));en=o[i[z]+1] if i[z]<b else c[b];r=en-sl[z]
        if r*D[z]>0:
            y=[f2(x.d['y1']) for x in L];x=[f2(en+q*r) for q in(-1,0,1,2,3)];x2=T_[end if end is not None else b]+5000*d.cs;tx=[t.d['text'] for t in e.g['sgLt']];hit=[end is not None and k<3,False,k>=1,k>=2,k>=3]
            if y!=x or any(v.d['x2']!=x2 or v.d['x1']!=T_[i[z]] for v in L) or [t.endswith(' hit') for t in tx]!=hit:bad.append(('lines',b,y,x,tx,hit))
    return bad
J=[(900,20000,12000,500,{},0),(900,90000,9000,500,dict(sgSt='Behind the pullback',sgPc=62),0),(3600,8000,9000,600,{},0),(300,120000,9000,500,dict(sgMn='2/3 and 3/3'),0),(60,900000,9000,500,dict(sgMn='Only 3/3'),0),(14400,2000,5000,800,{},0),(86400,300,1100,400,{},0),
 (900,60000,2500,500,dict(sgAl='Signals'),1),(300,200000,2500,500,dict(sgAl='Signals + price in the pullback zone',sgMn='2/3 and 3/3',sgSt='Behind the pullback'),1),(60,1500000,2500,500,dict(sgAl='Signals'),1)]
if __name__=='__main__':
    new=sys.argv[1] if len(sys.argv)>1 else NEW
    with Pool(4) as p:
        for r in p.imap_unordered(one,[(*j,new) for j in J]):print(*r,flush=True)
