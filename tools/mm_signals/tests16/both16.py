# candles made by hand that hold the stop AND the target (of a running trade, or of an order filled on the same candle)
import io,contextlib,mmrun
from plant16 import *
CS['15m']=900;d0=C.gold(900,'2024-03-04',6000);r=rr(d0);RG=ref15.ranges(r,'15m','America/New_York');S=ref15.states(r,'15m',.01,1,RG=RG)
run_=[i for i in range(400,5990) if S[i]['z'] and S[i]['z'][4]==1];wait_=[i for i in range(400,5990) if S[i]['z'] and S[i]['z'][4]==0]
def made(i):
    z=S[i]['z'];s,en,sl,tp=z[:4];H=list(d0.Hl);L=list(d0.Ll);j=i+1
    H[j]=max(H[j],tp+.5,sl+.5,en+.5);L[j]=min(L[j],tp-.5,sl-.5,en-.5);k=min(j+40,6000)
    return Data(900,d0.Tl[j-1400 if j>1400 else 0:k],d0.Ol[max(0,j-1400):k],H[max(0,j-1400):k],L[max(0,j-1400):k],d0.Cl[max(0,j-1400):k])
a,b='mt.st := sH ? 3 : tH ? 2 : 1\n        else','mt.st := tH ? 2 : sH ? 3 : 1\n        else';nm='';tot=[0,0];n=0;st=[0,0]
for kind,LI in(('running trade',run_),('waiting order',wait_)):
    for i in LI[::max(1,len(LI)//12)][:12]:
        d=made(i);f=io.StringIO();q=[]
        for pl in(0,1):
            mmrun.EXTRA[:]=[(a,b)] if pl else []
            with contextlib.redirect_stdout(f):bad,env,_=test('15m',d,' ',tick=.01,quiet=True)
            tot[pl]+=sum(bad.values())>0
        n+=1
    print(kind,'made candles',n,'| the file wrong',tot[0],'| planted (target counted first) caught',tot[1],flush=True)
