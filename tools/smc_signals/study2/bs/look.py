"""checks: 1 no candle after the arrow is used; 2 features written again in plain Python"""
import sys;from scan import *
f,o=load(900);g=groups(f,900)['BO1'].sample(60,random_state=3);bad=tot=0
for z in range(0,60,3):                                  # future candles replaced by nonsense
    h=g.iloc[[z]];i=int(h.i.iloc[0]);o2={k:x.copy() for k,x in o.items()};rg=np.random.default_rng(z)
    for k in o2:o2[k][i+1:]=rg.uniform(1,5000,len(o2[k])-i-1)
    for sp in range(4):
        A,B=cum(o,sp),cum(o2,sp)
        for k,(nm,vs,lim) in M.items():
            for w in range(len(vs)):x,y=raw(k,w,h,o,sp,A),raw(k,w,h,o2,sp,B);tot+=1;bad+=not np.allclose(x,y,equal_nan=True,rtol=1e-4,atol=1e-4)
print('future candles used:',bad,'of',tot)
def slow(k,w,i,q,s,B,S,V,n,m):
    own,oth=(B,S) if s==1 else (S,B);H,L,Cc,O_,at=o['h'],o['l'],o['c'],o['o'],o['at'];mean=lambda x,a,b:float(np.mean(x[a:b+1]));su=lambda x,a,b:float(np.sum(x[a:b+1]));dv=lambda a,b:a/b if b>0 else 1e4
    e=i if w==0 or k in(1,2,19) else q
    last=(e-n+1,e);bef=(e-n-m+1,e-n)
    if k==1:return mean(own,*last)/mean(own,*bef)
    if k==19:return mean(V,*last)/mean(V,*bef)
    if k==2:return dv(su(own,*last),su(oth,*last)) if mean(V,*last)>=[-1,1,1.5][w]*mean(V,*bef) else np.nan
    if k==3:
        c=[]
        for j in range(i-n+1,i+1):
            r=H[j]-L[j]
            if r<=0:continue
            wick=(min(O_[j],Cc[j])-L[j] if s==1 else H[j]-max(O_[j],Cc[j]))/r
            if [wick>=.4,oth[j]>own[j] and s*(Cc[j]-O_[j])>=0,r<=.7*at[j] and oth[j]>=own[j]][w]:c.append(V[j])
        return max(c)/mean(V,i-n-m+1,i-n) if c else np.nan
    if k==4:return dv(mean(oth,*bef),mean(oth,*last))
    if k in(5,6):a=mean(own,*last)/mean(own,*bef);b=dv(mean(oth,*bef),mean(oth,*last));return a*b if k==5 else min(a,b)
    if k==7:
        X=[oth,V,own][w];p1=-s*(Cc[q]-Cc[q-n]);p0=-s*(Cc[q-n]-Cc[q-n-m])
        return np.nan if p0<=0 else (su(X,q-n+1,q)/max(p1,.05*at[q]))/(su(X,q-n-m+1,q-n)/p0)
    if k in(8,15):
        st=n if k==8 else 2*n
        if st>=m:return np.nan
        seg=(L[q-m:q-st+1] if s==1 else -H[q-m:q-st+1]);j=q-m+int(np.argmin(seg))
        if k==8:return su(own-oth,j+1,q)/su(V,j+1,q)
        X=[oth,V][w];a=su(X,q-n+1,q);return su(X,j-n+1,j)/a if a>0 else np.nan
    if k==9:
        if i==q:return np.nan
        a=max(q+1,i+1-n);return su(own,a,i)/su(V,a,i)-su(own,q-m+1,q)/su(V,q-m+1,q)
    if k==10:
        hi,lo=H[i-m+1:i+1].max(),L[i-m+1:i+1].min();z=.1*(w+1)*(hi-lo);J=[j for j in range(i,i-m,-1) if ((H[j]+L[j])/2<=lo+z if s==1 else (H[j]+L[j])/2>=hi-z)][:n]
        return own[J].sum()/(own[J].sum()+oth[J].sum()) if len(J)==n else np.nan
    if k==11:X=[oth,V][w];J=[j for j in range(q-n+1,min(i,q+1)+1) if H[j]>L[j]];return max(X[J])/mean(X,q-n-m+1,q-n) if J else np.nan
    if k==12:r=H-L;return (su(V,*last)/su(r,*last))/(su(V,*bef)/su(r,*bef))
    if k==13:return su(own,q,q+n-1)/su(V,q,q+n-1) if m==10 and q+n-1<=i else np.nan
    if k==14:a=max(q+1,i+1-n);return np.nan if i==q else dv(mean(oth,q-m+1,q),mean(oth,a,i))
    if k==16:
        if n>m:return np.nan
        J=np.arange(i-m+1,i-n+1);t=oth[J].sum() if len(J) else 0;return oth[J][s*(Cc[i]-(H[J]+L[J])/2)>0].sum()/t if t>0 else np.nan
    if k==17:return np.mean(own[i-n+1:i+1]>oth[i-n+1:i+1]) if m==10 else np.nan
    if k==18:
        if i==q:return np.nan
        X=[V,own][w];a=max(q+1,i+1-n);z=mean(X,q-max(1,m//10)+1,q);return mean(X,a,i)/z if z>0 else np.nan
bad={};tot=0;rg=np.random.default_rng(5)
for sp in range(4):
    V=o['v3'] if sp==3 else o['v'];B=o['B%d'%sp];S=V-B;CC=cum(o,sp)
    for k,(nm,vs,lim) in M.items():
        for w in range(len(vs)):
            X=raw(k,w,g,o,sp,CC)
            for z in range(0,60,2):
                for _ in range(4):
                    x,y=rg.integers(len(NS)),rg.integers(len(MS) if k not in(13,17) else 1);r=g.iloc[z]
                    with np.errstate(all='ignore'):a=slow(k,w,int(r.i),int(r.q),int(r.d),B,S,V,int(NS[x]),int(MS[y]));
                    b=X[x,y,z];tot+=1
                    if not((a!=a and b!=b) or abs(a-b)<=1e-3*max(1,abs(a))):bad.setdefault((k,w),[]).append((sp,int(NS[x]),int(MS[y]),a,float(b)))
print('written again:',tot,'values, wrong:',sum(map(len,bad.values())),{k:(len(v),v[0]) for k,v in bad.items()})
