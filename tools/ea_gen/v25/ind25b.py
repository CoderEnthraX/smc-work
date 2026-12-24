# v2.5 rules written again on top of ind24: a setup ends at the next BOS of its CHOCH timeframe; the 2nd CHOCH's swing candle opened after the 1st CHOCH candle closed
import sys; sys.path[:0]=['/tmp/claude-0/s/626716654269/scratchpad/opt4']
from cmp3 import *
from ind24 import *
M24_=C.I.Model
class M25(M24_):
    def event(self,k,d,kind,sg,t,sp,st):
        self.evt=t; self.cnt=self.__dict__.setdefault('cnt',dict(end=0,old2=0,ok2=0,k2end=0))
        L=[(r,r['k2']) for r in self.RC if r['on'] and r['d']==d]
        super().event(k,d,kind,sg,t,sp,st)
        if kind in(1,3) and self.P['iEnd']:
            for r,k2 in L:
                if k==r['k1'] and bool(r['i1'])==(kind==3): self.cnt['end']+=1; self.r_off(r)
                elif kind==1 and k==k2: r['k2']=-1; self.cnt['k2end']+=1
    def r0(self,*a):
        n=len(self.RC); super().r0(*a)
        for r in self.RC[n:]: r['tc']=self.evt
    def r2(self,r,k,sp,st):
        c=next(x for x in self.cl[k] if x['te']==st)
        ok=super().r2(r,k,sp,st)
        if c['ts']<r['tc']: self.cnt['old2']+=ok; return False
        self.cnt['ok2']+=ok; return ok
C.I.Model=M25; C.INPUTS=C.INPUTS+('iEnd',)
import ind23 as I23; CTX=I23.CTX
NAME=''
def cmp25(src,cs,date,n,ovr,ib=None):
    ovr=dict(ovr); [ovr.setdefault(k,0) for k in('iLtN','iCbN','iSec')]
    RUN.LIMIT['n']=ib; env,d,br=RUN.make(cs,date,n,ovr,src=src); n=getattr(d,'n',n); g=env.g; lbl=[]; pc=[]
    def wrap(env_=None):
        o=g['f_lbl']
        def f(tx,dd,col): lbl.append((g['bar_index'],tx)); return o(tx,dd,col)
        g['f_lbl']=f
    env.hook=wrap; env.hook_names=('f_lbl',)
    RUN.run(env,d,br,n,hook=lambda e,i,f:pc.append(list(br.calls)))
    P={k:g[k] for k in C.INPUTS}; kC,kG,kB,nL=g['kC'],g['kG'],g['kB'],g['nL']
    CTX['kG']=kG; CTX['weak']=P.get('iWeak',False)
    ibl=[j for j in range(n) if ib is None or j>=n-ib] if nL>0 else []
    cl=C.R2.all_candles(d,kC,kB,ibl); smo=dict(C.SMO_BASE,pbSwp2=P['pbR3'],pbBodyOn=P['pbR1'],pbBodyRef=P['pbR2'],altMode=P['altMode'])
    st={k:C.R2.structure(d,cl[k],k,(P['iChkC'],P['iChkB']),smo) for k in range(kB,8)}
    M=C.I.Model(P,d,kC,kG,kB,cl,st); mb=M.br; bad=0; first=None; F=lambda x:float('nan') if x is None else x
    import re
    def nid(cs_,m):  # reaction / zone numbers count differently: renumber by first use
        o=[]
        for c in cs_: o.append(tuple(re.sub(r'-(\d+)',lambda q:'-'+str(m.setdefault(q.group(1),len(m))),x,count=1) if isinstance(x,str) and re.match(r'^(SL |TP |TP1 )?[A-I]\d?-\d+',x) else x for x in c))
        return o
    ma,mb_={}, {}
    for j in range(n):
        if j>0: mb.bar(j,d.Ol[j],d.Hl[j],d.Ll[j],d.Cl[j])
        mb.calls=[]; calls,MM=M.bar(j)
        for c in calls:
            if c[0]=='E': mb.entry(c[1],c[2],qty=c[3],limit=F(c[4]),alert_message=c[5])
            elif c[0]=='X': mb.exit(c[1],from_entry=c[2],stop=c[3],limit=c[4],alert_message=c[5])
            elif c[0]=='Q': mb.close(c[1],comment=c[2],alert_message=c[3])
            elif c[0]=='C': mb.cancel(c[1])
        a,b=nid(pc[j],ma),nid(mb.calls,mb_)
        if a!=b:
            bad+=1
            if first is None: first=(j,str(a)[:300],str(b)[:300])
    lp=[x for x in lbl]; li=[(x[0],x[1]) for x in M.labels]
    tr=lambda b,m:[(x.d,x.q,B.norm(x.px),x.bar,B.norm(x.xpx),x.xbar) for x in b.closed]
    import pickle
    if NAME: pickle.dump(dict(cs=cs,date=date,n=n,ovr=ovr,ib=ib,t0=int(d.Tl[0]),calls=pc,lbl=lp,trades=[(x.eid,x.d,x.q,float(x.px),x.bar,x.xid,float(x.xpx),x.xbar,float(x.pnl)) for x in br.closed],opn=[(x.eid,x.d,x.q,float(x.px),x.bar) for x in br.open]),open('/tmp/claude-0/s/626716654269/scratchpad/v25/ref/'+NAME+'.pkl','wb'))
    return bad,first,lp==li,tr(br,0)==tr(mb,0),len(br.closed),M.__dict__.get('cnt')
import os
REDO=set(os.environ.get("REDO","").split(",")) if os.environ.get("REDO") else None
W0,W1=(sys.argv+["0","1"])[1:3]
if __name__=="__main__":
    import suite2 as Q, suite23 as Q3, suite24 as Q4
    import glob
    DONE=set(l[4:].split(' ',1)[1] if 0 else l[4:] for l in open('done.txt').read().split('\n') if l)
    R=[(nm,cs,dt,n,o,ib) for nm,cs,dt,n,o,ib in Q.RUNS]+[('v23_%d'%i,a,b,c,o,None) for i,(a,b,c,o) in enumerate(Q3.RUNS)]+[('v24_%d'%i,a,b,c,o,None) for i,(a,b,c,o) in enumerate(Q4.RUNS)]
    w,m=int(W0),int(W1)
    for i,(nm,cs,dt,n,o,ib) in enumerate(R):
        if i%m!=w: continue
        o=dict(o)
        if nm in DONE: continue
        if REDO and nm not in REDO: continue
        if i%7==3: o['iEnd']=False
        NAME=nm.replace(' ','_').replace('/','_')
        try: r=cmp25(sys.argv[3] if len(sys.argv)>3 else 'new25.txt',cs,dt,n,o,ib); print('OK ' if r[0]==0 and r[2] and r[3] else 'BAD',nm,cs,n,o.get('iEnd',True),r,flush=True)
        except Exception as e: import traceback; print('ERR',nm,traceback.format_exc()[-400:],flush=True)
    print('END',flush=True)
