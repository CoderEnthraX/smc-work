# the OrderFlow strategy's own Pine run (bench of tools/sfs_test + the strategy broker): order calls, trades, candles for the C++ build
import sys,os,pickle,json; W,N=map(int,sys.argv[1:3]); sys.argv=['x']; sys.path.insert(0,'/home/user/smc-work/tools/sfs_test/sfs2')
import sfs2run as RUN, ofrun as O, bench as B, numpy as np
from collections import deque
sys.path.insert(0,'../sof'); 
_dp=B.d_period; B.d_period=lambda d:'D' if d.cs==86400 else _dp(d)
REW=[('float avV = ta.sma(vv, aLen)[1]','float avV0 = ta.sma(vv, aLen)\nfloat avV = avV0[1]'),('float avR = ta.sma(rng, aLen)[1]','float avR0 = ta.sma(rng, aLen)\nfloat avR = avR0[1]'),
('bool nLo = low < ta.lowest(low, exLook)[1]','float exLo0 = ta.lowest(low, exLook)\nbool nLo = low < exLo0[1]'),('bool nHi = high > ta.highest(high, exLook)[1]','float exHi0 = ta.highest(high, exLook)\nbool nHi = high > exHi0[1]'),
('ta.ema(close, hbLen)[1], lookahead = barmerge.lookahead_on)','ta.ema(close, hbLen), lookahead = barmerge.lookahead_on, lag = 1)'),('math.sum(','ta.msum('),('request.security_lower_tf(','request.sltf5(')]
O.REW[:]=[]
SRC='/home/user/smc-work/SMC_OrderFlow_Strategy_by_EnthraX_v1.0.txt'
A3=dict(uI=True,uN=True); LO=dict(scMin=11,ofMin=2)
C=[('dflt',300,'2024-03-04',5000,{}),('all tiers',300,'2025-06-02',5000,{**A3,**LO}),('1m',60,'2025-03-03',6000,{}),('1m all rev TP2',60,'2024-08-05',6000,{**A3,**LO,'xRev':True,'xTgt':'TP2'}),
('15m',900,'2023-03-06',4000,{**A3,**LO}),('15m alt early',900,'2025-01-06',4000,{**A3,**LO,'altMode':True,'hpEarly':True,'pbTp50':True}),('1h',3600,'2022-03-07',3000,{**A3,**LO}),('4h',14400,'2022-03-07',2500,{**A3,'scMin':9,'ofMin':1}),
('money',300,'2025-02-03',6000,{**A3,**LO,'xRcM':'Rule C (base + loss carried / split)','xCapOn':True,'xFlOn':True,'xPsOn':True,'xPsN':2,'xDlOn':True}),('money2',60,'2025-10-06',6000,{**A3,**LO,'xRcM':'Rule C (base + loss carried / split)','xSplit':1.0,'xCapOn':True,'xCap':120.0,'xCapM':'Start again from the base risk (forget the losses)','xRkM':'% of equity','xPsOn':True,'xPsN':3,'xPsD':1}),
('time exits',300,'2024-10-07',6000,{**A3,**LO,'xFcOn':True,'xFriOn':True,'xRev':True}),('filters',300,'2025-10-20',6000,{**A3,**LO,'kzOn':True,'kzC':True,'nwOn':True,'atOn':True}),('hours',60,'2024-02-26',6000,{**A3,**LO,'ssOn':True,'ssWin':'1300-0200','dWed':False,'nwOn':True,'nwB':60,'nwAft':60}),
('must',300,'2024-06-03',6000,{**A3,'scMin':8,'ofMin':1,'sdMu':True,'grMode':'A only'}),('all agree',300,'2024-06-03',6000,{**A3,'scMode':'All must agree','ofMin':0,**{k:False for k in('abOn','exOn','dvOn','stOn','evOn','nsOn','flOn','skOn','mfOn','obOn','rsOn')},'spOn':True}),
('cvd week cvo',300,'2025-04-07',6000,{**A3,**LO,'cvR':'Week','splitIn':'Close vs open','bfU':'% of price','bfV':0.05,'tpN':2}),('cvd never pips',900,'2024-04-08',4000,{**A3,**LO,'cvR':'Never','bfU':'Pips','bfV':12.0,'tp4R':1.5,'xTgt':'TP3'}),
('numbers',300,'2023-08-07',6000,{**A3,**LO,'aLen':30,'atLen':10,'spX':1.6,'abX':1.4,'abR':0.8,'exN':2,'exLook':6,'exCmp':'Volume','pvL':3,'pvR':3,'stX':1.8,'stC':2,'skN':2,'mfLen':10,'rsLen':9,'scWin':5,'poiWin':20,'lvPct':38.0,'nrN':3,'nrOpp':False}),
('hbTf D',300,'2025-08-04',6000,{**A3,**LO,'hbTf':'D','hbLen':20,'hbMu':True}),('strong only',900,'2025-06-02',4000,{**A3,'scMin':8,'ofMin':1,'sgOnly':True,'pbOn':False}),('no ctx',60,'2026-02-02',6000,{**A3,'scMin':6,'ofMin':2,'dpOn':False,'haOn':False,'p0On':False,'p2On':False,'exCmp':'Delta'}),
('off data',300,'2025-04-07',3000,{**A3,'scMin':6,'ofMin':0,'dMode':'Off'}),('session cvd',60,'2025-07-07',6000,{**A3,**LO,'cvR':'Session','nrOn':False,'xLev':5.0}),('tickless ltf 5',900,'2025-03-03',3000,{**A3,**LO,'ltfIn':'5m'})]
import random
def rcfg(k):
    R=random.Random(k); c=lambda *a:R.choice(a); o={}
    for n in('uM','uI','uN','altMode','sgOn','sgOnly','ctOn','hpOn','hpEarly','pbOn','pbTp50','dpOn','haOn','p0On','p1On','p2On','p3On','p4On','p5On','spOn','abOn','exOn','sdOn','dvOn','stOn','evOn','nsOn','flOn','skOn','mfOn','obOn','rsOn','hbOn','nrOn','nrOpp','xRev','kzOn','atOn','xFcOn','xFriOn','xDlOn','xPsOn','xCapOn','xFlOn'):
        p=dict(uI=.8,uN=.7,sgOnly=.2,kzOn=.2,atOn=.2,xFcOn=.3,xFriOn=.3,xDlOn=.2,xPsOn=.2,xCapOn=.3,xFlOn=.3,altMode=.4,xRev=.5,pbTp50=.5,hpEarly=.5).get(n,.8); o[n]=R.random()<p
    if not(o['uM'] or o['uI'] or o['uN']): o['uI']=True
    o.update(lvPct=c(38.0,50.0,62.0),poiWin=c(3,10,25),grMode=c('A and B','A and B','A only'),ofMin=c(0,1,2,3),scMin=c(5,7,9,11),scWin=c(1,3,5),splitIn=c('Close in range','Close vs open') if 0 else c(*SPL),aLen=c(10,20,50),atLen=c(7,14,30),spX=c(1.3,2.0),abX=c(1.2,1.5),abR=c(.7,1.0),exN=c(2,3),exLook=c(5,20),exCmp=c('Range','Volume','Delta') if 0 else c(*EXC),sdP=c(15.0,30.0),cvR=c('Day','Week','Session','Never'),pvL=c(2,5),pvR=c(2,3),pvMax=c(30,60),stX=c(1.3,2.0),stLook=c(10,20),stC=c(2,3),evX=c(1.2,1.5),evR=c(.7,1.1),nsR=c(.5,.8),flP=c(5.0,10.0),skN=c(2,3),skP=c(10.0,20.0),mfLen=c(7,14),rsLen=c(7,14),hbLen=c(20,50),hbTf=c('','60','240','D') if CS[k%5]<3600 else c('','D'),nrN=c(3,10),bfV=c(.05,.5,2.0),bfU=c('Price','Pips','% of price'),tpN=c(2,3,4),tp1R=c(.5,1.0),tp2R=c(1.5,2.0),tp3R=c(2.5,3.0),xTgt=c('Final TP','TP1','TP2','TP3') if 0 else c(*TGT),xRcM=c(*RCM),xSplit=c(1.0,3.0),xCap=c(150.0,400.0),xCapM=c(*CPM),xFlMost=c(500.0,3000.0),xPsN=c(2,3),xPsD=c(1,2),xDlA=c(100.0,200.0),xRkM=c(*RKM),xLev=c(2.0,30.0),kzA=c(True,False),kzL=True,kzN=c(True,False),kzC=c(True,False))
    return ('rnd%d'%k,CS[k%5],c('2021-05-03','2022-02-07','2023-04-10','2024-07-08','2025-05-05','2026-01-12','2026-04-06'),[3500,4000,3000,3000,2500][k%5],o)
CS=[60,300,900,3600,14400]
import re as _re
_t=open(SRC).read()
def opts(n):
    m=_re.search(r'^%s\s*=\s*input.*?options = \[(.*?)\]'%n,_t,_re.M); return _re.findall(r'"([^"]*)"',m.group(1))
SPL,EXC,TGT,RCM,CPM,RKM=map(opts,('splitIn','exCmp','xTgt','xRcM','xCapM','xRkM'))
C+=[('1D',86400,'2021-06-01',1100,{**A3,'scMin':5,'ofMin':0}),('news win',300,'2025-10-06',2000,{**A3,**LO,'nwOn':True,'nwAuto':False,'nw1On':True,'nw1T':1760362200000.0,'nwB':300,'nwAft':300})]+[rcfg(k) for k in range(40)]
if __name__=='__main__':
 os.makedirs('datf',exist_ok=True)
 for j,(nm,cs,date,n,ov) in enumerate(C):
    if j%N!=W or j<int(os.environ.get('J0','0')): continue
    ovr=dict(lbOn=False,tlOn=False,tbOn=False,xWhOn=False,alSig=False,**ov)
    text,gh=O.rewrite('\n'.join(l for l in open(SRC,encoding='utf-8').read().split('\n') if not l.startswith('strategy(')),REW)
    tmp='_of_%d.txt'%os.getpid(); open(tmp,'w').write(text); old=RUN.REW; RUN.REW=[]
    env,d,br=RUN.make(cs,date,n,ovr,src=tmp); RUN.REW=old; os.remove(tmp); br.pyr=1; n=getattr(d,'n',n)
    env.ghn=sorted(gh); env.gh={k:deque(maxlen=700) for k in env.ghn}; g=env.g; g['str'].replace_all=lambda s,x,y:s.replace(x,y)
    def rnd(r): return dict(r,v=None)
    VC={}
    def s5(sym,tf,vals,env=env,d=d,VC=VC):
        q=env.sltf2(sym,tf,vals); t=list(q[4]); e=list(q[5]); v=[]
        for a,b in zip(t,e):
            x,y=np.searchsorted(d.bt,[a//1000,b//1000]); v.append(float(sum(d.bv[x:y])))
        env.lt=(q,v); return q[0],q[1],q[2],q[3],B.PArr(v)
    g['request'].sltf5=s5
    sd=cs>=14400
    LN=[];LT=[[] for _ in range(6)]
    def hook(e,i,f):
        L=getattr(env,'lt',None); LN.append(len(L[1]) if L else 0)
        if L:
            for a,b in zip(LT,[*L[0][:4],L[0][5],L[1]]): a+=list(b)
        env.lt=None
    log=RUN.run(env,d,br,n,hook=hook); b='datf/s%02d'%j
    V=d.Vl if hasattr(d,'Vl') else [0]*n
    BB=[[x*1000 for x in d.Tl[:n]],[env.cbar_close(i)*1000 for i in range(n)],d.Ol[:n],d.Hl[:n],d.Ll[:n],d.Cl[:n],V[:n]]
    with open(b+'.bin','wb') as w:
        np.array([n,cs,len(LT[0]),0],np.int64).tofile(w)
        for a in BB: np.array(a,np.float64).tofile(w)
        np.array(LN,np.int32).tofile(w)
        for a in LT: np.array(a,np.float64).tofile(w)
    with open(b+'.bin.pre','w') as w:
        for tf in {'15','60','240','D','W','M'}:
            if RUN.B.TFSEC[tf]<=cs: continue
            r=d.tfdata(tf); k=r['k'][0]; a=max(0,k-2999); w.write('%s %d\n'%(tf,k+1-a)); w.write('\n'.join('%r %r %r %r'%(r['o'][q],r['h'][q],r['l'][q],r['c'][q]) for q in range(a,k+1))+'\n')
    open(b+'.set','w').write('\n'.join('%s %s'%(a,'2025.10.13 13:30' if a=='nw1T' else b) for a,b in ov.items())+'\n')
    pickle.dump(dict(nm=nm,cs=cs,n=n,calls=[c for f,c in log],trades=[(t.eid,t.d,t.q,t.px,t.bar,t.xid,t.xpx,t.xbar,t.pnl) for t in br.closed],opn=[(t.eid,t.d,t.q,t.px,t.bar) for t in br.open]),open(b+'.pkl','wb'))
    print(nm,len(br.closed),br.anom[:2],flush=True)
 print('END')
