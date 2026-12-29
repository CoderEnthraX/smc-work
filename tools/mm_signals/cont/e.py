import c as C,numpy as np,collections
R=C.R
D={k:(lambda r:(r,R.states(r,k,tick=1e-5,pip=10)))(C.load(f)) for f,k in(('m1.csv','1m'),('m5.csv','5m'))}
def run(k,age,tol,unit,kind,block,need=0,jit=None,start=400):
    r,S=D[k];n=len(r.c);h,l,o,c=r.h,r.l,r.o,r.c;A=ATR[k];out=[];tr=None
    if jit is not None:j=jit;l=l+j[:,0];h=h+j[:,1];c=c+j[:,2]
    for i in range(start,n):
        s=S[i];z=s['z']
        if tr:
            d=tr['d'];w,b=(l[i],h[i]) if d==1 else(h[i],l[i])
            if d*(w-tr['sl'])<=1e-9:tr['res']='SL'
            elif d*(b-tr['tp'])>=-1e-9:tr['res']='TP'
            if tr['res']!='open':out.append(tr);tr=None
            continue
        if i+1>=n:break
        if block and z and(block==2 or z[4]==1):continue
        d=-s['maj'][0];e=s['maj'][1]
        if not d or i-e<age:continue
        p=(l if d==1 else h)[e];x={'wick':(l if d==1 else h)[i],'close':c[i]}[kind]
        if d*(x-p)<=tol*(A[i] if unit=='atr' else 1e-4)+1e-9:
            m=(l if d==1 else h)[i];tr=dict(d=d,en=o[i+1],sl=m-d*.0003,tp=o[i+1]+d*.005,t=r.ist[i+1],i=i+1,res='open',tf=k)
    if tr:out.append(tr)
    return out
ATR={k:np.array([D[k][0].tr[max(0,i-13):i+1].mean() for i in range(len(D[k][0].c))]) for k in D}
W={'1m':'29 13:34','5m':'29 18:30'}
if __name__=='__main__':
    for kind in('wick','close'):
     for unit,tols in(('atr',(.05,.1,.12,.15,.2,.25,.3,.35,.4,.5,.6,.8,1)),('pip',(.1,.2,.3,.4,.5,.6,.8,1,1.2,1.5,2,2.2,2.5,3))):
      for block in(0,1,2):
        g=collections.defaultdict(list)
        for tol in tols:
            for age in list(range(1,16))+[20,30]:
                q={k:run(k,age,tol,unit,kind,block,start=len(D[k][0].c)-(1000 if k=='1m' else 400)) for k in D}
                ok=[bool(q[k]) and q[k][-1]['res']=='open' and q[k][-1]['t']==W[k] for k in D]
                g[''.join('Y' if x else 'n' for x in ok)].append((tol,age))
        print(kind,unit,'block',block,'BOTH',g['YY'],'only1m',len(g['Yn']),g['Yn'][:12],'only5m',len(g['nY']),g['nY'][:20])
