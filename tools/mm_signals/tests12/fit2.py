from fiteng import *;from want import W
from base15 import S15
F=frames();RR={k:prep(v) for k,v in F.items()}
f=lambda s,t:('B' if s>0 else 'S')+t.tz_convert('Asia/Kolkata').strftime('%y-%m-%d %H:%M')
ST15={'2026-11-25T20:45','2026-12-10T02:30','2026-12-22T18:30'}
W15=[(s,(pd.Timestamp(t,tz='Asia/Kolkata').tz_convert('UTC')),0) for i,(s,t) in enumerate(S15)]
def evalk(k,N,M):
    r=RR[k];P,_=zz(r,N);J,_=zz(r,M);js={e:s for s,e,g in J}
    if k=='15m':a,b,w=pd.Timestamp('2026-11-16 02:30',tz='UTC'),pd.Timestamp('2026-12-28 20:00',tz='UTC'),W15
    else:
        a,b,w=W[k];a,b=pd.Timestamp(a,tz='UTC'),pd.Timestamp(b,tz='UTC')+pd.Timedelta(days=1 if k=='1h' else 0);w=[(s,pd.Timestamp(t,tz='Asia/Kolkata').tz_convert('UTC'),x) for s,t,x in w]
    v=[(s,r.t[g],int(e in js),r.t[e]) for s,e,g in P if g is not None and a<=r.t[g]<=b]
    if k=='1D': v=[x for x in v if x[1]<pd.Timestamp('2022-12-31',tz='UTC') or x[1]>pd.Timestamp('2025-12-10',tz='UTC')]
    return v,w
if __name__=='__main__':
    tol=pd.Timedelta(hours=1)
    for k in('15m','1h','4h','1D','1W','1M'):
        v,w=evalk(k,120,350)
        print(k,len(v),len(w)); bad=0
        for x,y in zip(v,w):
            ok=x[0]==y[0] and abs(x[1]-y[1])<=tol
            if not ok: print('   ours',f(*x[:2]),x[2],' orig',f(*y[:2]),y[2]);bad+=1
        print('   wrong arrows',bad)
        if k=='15m':
            for M in range(300,1300,20):
                s=[t.tz_convert('Asia/Kolkata').strftime('%m-%d %H:%M') for _,_,x,t in evalk(k,120,M)[0] if x]
                if M==300 or s!=ps: print('  15m stars from M',M,s)
                ps=s
        else:
            ps=None
            for M in range(320,370,3):
                vv=evalk(k,120,M)[0];d=[f(*x[:2])+('*' if x[2] else '.') for x,y in zip(vv,w) if x[2]!=y[2]]
                if d!=ps:print('  M>=',M,'star differences',len(d),d)
                ps=d
