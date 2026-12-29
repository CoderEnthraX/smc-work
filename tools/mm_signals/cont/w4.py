import sys
src=open('h.py').read()
a,b=src.split("D=fix()\n",1)
# FO = fill / SL of the waiting order is checked before the new swing removes it
a=a.replace("ns=m5.__dict__;","s=s.replace('RX=0):','RX=0,FO=0,SD=0):',1)\ns=s.replace('            p=None;trig=None;lev=None;done=False','            p=p if FO else None;trig=None;lev=None;done=False',1)\ns=s.replace(\"        hh,ll=q['H'][i],q['L'][i];TPf\",\"        if FO and X[i]:p=None\\n        hh,ll=q['H'][i],q['L'][i];TPf\",1)\ns=s.replace('if hit and DD and','if hit and DD and (DD==1 or last and last[\\'st\\']==3) and',1)\nassert s.count('FO')==3 and s.count('DD==1')==1\nns=m5.__dict__;",1)
exec(a+"D=fix()\n")
EU='/tmp/claude-0/s/626716654269/scratchpad/eu'
w=open(EU+'/w.py').read().split("w=d.resample")[0].split("a=np.load")[1]
import types
os.chdir(EU);exec("a=np.load"+w)
W=d.resample('W-MON',label='left',closed='left').agg(dict(o='first',h='max',l='min',c='last')).dropna()
r1=types.SimpleNamespace(t=pd.DatetimeIndex(W.index).tz_localize('UTC'),**{k:W[k].values for k in 'ohlc'});pc=np.r_[r1.c[0],r1.c[:-1]];r1.tr=np.maximum(r1.h,pc)-np.minimum(r1.l,pc)
def w90(t,k):
    e=t.tz_localize(None)+pd.Timedelta('7D');q=d[(d.index<e)&(d.index>=e-pd.Timedelta('90D'))];return q.h.max(),q.l.min()
old=m5.w90;m5.__dict__['w90']=w90;qb=m5.prep(r1,'1W','UTC');m5.__dict__['w90']=old
import f as F
E={}
for k,ru,of,cut in(('15m','15min',None,'2026-12-29 09:45'),('4h','4h','1h','2026-12-29 06:00')):
    r=F.agg(ru,of);E[k]=(r,m5.prep(r,k,'America/New_York'),list(r.t).index(pd.Timestamp(cut,tz='UTC')))
base=dict(T='T3',B=1,AO=1,ARMB=1,TF=0)
import inspect
g=m5.__dict__
s2=g['_S']
s2=s2.replace("RX=0,FO=0,SD=0):","RX=0,FO=0,TG=0,CK=0,SU=0,DN=0,XD=0):",1)
s2=s2.replace("            elif TF and","            elif TG==1 and hi>=zg*z['tp0']-eps or TG==2 and zg*r.c[i]>=zg*z['tp0']-eps or TG==3 and zg*r.c[i]>=tp-eps or TG==4 and z['ck'] and hi>=zg*z['tp0']-eps:p=None\n            elif TF and",1)
s2=s2.replace("o=i,ck=","o=i,tp0=TPf(g),ck=",1)
s2=s2.replace("            if hit:p=dict(","            if hit and CK and g*(TPf(g)-r.c[i])<=0:hit=False;done=CK==1\n            if hit and DN and last and last['d']==g and abs(last['en']-L)<1e-9 and i-last['x']<=DN and (not XD or last['st']==3):hit=False;done=True\n            if hit:p=dict(",1)
s2=s2.replace("                if res:z['st']=res;","                if res and SU and X[i]:done=True\n                if res:z['st']=res;",1)
for q_ in('TG==1','tp0=TPf','CK==1','SU and X'):assert q_ in s2,q_
exec(compile(s2,'m5y','exec'),g);m5.__dict__['w90']=old
import itertools
p={}
res=[]
for (B_,AO,AR),TF,FO,RX,EXP in itertools.product([((1,1,1),(1,1,0),(1,0,0),(0,0,1),(0,0,0))[int(sys.argv[1])]],(0,1,2),(1,),(2,),(0,42,50,58,100)):
    p={**base,'B':B_,'AO':AO,'ARMB':AR,'TF':TF,'FO':FO,'RX':RX,'EXP':EXP}
    z,tr=m5.run(r1,'1W',qb,TICK=.01,**p);q=z[-2];l=q['last'];okb=not(q['w'] or q['t'] or q['arm']) and l and abs(l['tp']-107602.28)<.02 and l['st']==3
    bad={}
    for k in KS:
        r=types.SimpleNamespace(**D[k][0]);z,tr=m5.run(r,k,D[k][1],TICK=.01 if k[0]=='B' else .001,**p);x=judge(k,z[:-1] if k in('1W','1M','3M') else z)
        if x:bad[k]=x
        if len(bad)>3:break
    e15=m5.run(E['15m'][0],'15m',E['15m'][1],TICK=1e-5,PIP=10,**p)[0][E['15m'][2]];e4=m5.run(E['4h'][0],'4h',E['4h'][1],TICK=1e-5,PIP=10,**p)[0][E['4h'][2]]
    if not okb:bad['BTC1W']=1
    if not(not e15['t'] and e15['arm'] and abs(e15['arm'][1]-1.068)<1e-9):bad['EU15']=1
    if not(e4['t'] and abs(e4['t']['en']-1.07)<1e-9):bad['EU4h']=1
    res.append((len(bad),'B%d AO%d ARMB%d TF%d FO%d RX%d EXP%d'%(B_,AO,AR,TF,FO,RX,EXP),{a:(b if b==1 else str(b)[:110]) for a,b in bad.items()}))
res.sort(key=lambda x:x[0])
for x in res[:7]:print(x)
