"""18 ways to read buy / sell volume at a Minor arrow. 'own' = buy volume for a BUY arrow, sell volume for a SELL arrow; 'other' = the opposite side.
every function gives x[n, m, signal]; the arrow passes when x >= limit. cumulated arrays start with 0 (c[e]-c[e-n] = candles e-n .. e-1)"""
import numpy as np,numba as nb
NS=np.array([1,2,3,4,5,6,8,10,12,15,20,25,30,40,50]);MS=np.array([10,15,20,30,40,50,60,80,100,120,150,200])
UP=np.array([1.05,1.1,1.15,1.2,1.3,1.4,1.5,1.6,1.8,2,2.2,2.5,3,4,5]);SH=np.array([.3,.4,.45,.5,.52,.55,.575,.6,.65,.7,.75,.8,.85,.9,.95]);DF=np.array([-.1,-.05,0,.025,.05,.075,.1,.15,.2,.25,.3,.4,.5,.6,.7])
#  number: (name, versions, limits)
M={1:('Own side surges (your test 1)',['at the arrow'],UP),
 2:('Aggression: own side / other side (your test 2)',['any total volume','total volume above normal','total volume 1.5x normal'],np.array([.9,1,1.05,1.1,1.2,1.3,1.5,1.75,2,2.2,2.5,3,3.5,4,5])),
 3:('Absorption candle before the arrow (your test 3)',['long wick','volume against the close','big volume, small candle'],np.array([.8,.9,1,1.1,1.2,1.3,1.4,1.5,1.75,2,2.25,2.5,3,4,5])),
 4:('Other side dries up (average)',['at the arrow','at the swing'],UP),
 5:('Own average grows compared with the other average',['at the arrow','at the swing'],UP),
 6:('Your idea: own average up AND other average down',['at the arrow','at the swing'],np.array([.8,.85,.9,.95,1,1.05,1.1,1.15,1.2,1.3,1.4,1.5,1.75,2,2.5])),
 7:('Group absorption: much volume, little progress into the swing',['other side volume','total volume','own side volume'],np.array([1.05,1.1,1.2,1.3,1.5,1.75,2,2.5,3,4,5,6,8,10,15])),
 8:('Divergence: new price extreme, buy-sell total not',['at the swing'],np.array([-.1,-.05,-.025,0,.01,.02,.03,.04,.05,.06,.08,.1,.15,.2,.3])),
 9:('Flip: own share after the swing against before it',['after - before'],DF),
 10:('Own share at the high / low prices of the range',['outer 10%','outer 20%','outer 30%','outer 40%'],SH),
 11:('Climax: biggest other-side candle near the swing',['other side','total volume'],np.array([1.2,1.5,1.75,2,2.25,2.5,2.75,3,3.5,4,4.5,5,6,7,8])),
 12:('Heavy trading in a small range',['at the arrow','at the swing'],UP),
 13:('Own share on the swing candle and the next ones',['all n candles'],SH),
 14:('Other side goes quiet after the swing',['average after the swing'],UP),
 15:('Second push weaker than the first',['other side volume','total volume'],UP),
 16:('Trapped traders: other side volume now losing',['share of the last m'],SH),
 17:('Own side stronger on most of the last candles',['share of candles'],SH),
 18:('Quiet at the swing, then volume comes back',['total volume','own side'],UP),
 19:('Old test: total volume surge',['at the arrow'],UP)}
nan=np.nan
@nb.njit(cache=True)
def feat(k,w,I,Q,D,o,h,l,c,at,v,cb,cs,cv,NS,MS):
    X=np.full((len(NS),len(MS),len(I)),nan,np.float32);top=10000
    buf=np.zeros(300)
    for z in range(len(I)):
        i=I[z];q=Q[z];s=D[z];O=cb if s==1 else cs;G=cs if s==1 else cb       # own / other
        e=i+1
        if k in(4,5,6,12) and w==1:e=q+1
        if k in(7,8,15):e=q+1
        for x in range(len(NS)):
            n=NS[x]
            if k==13 and q+n>i+1:continue
            if k==3 or k==11:                     # biggest candle of a kind among the last n, compared with the average of m before
                b=-1.;hi=i if k==3 else min(i,q+1);lo=i-n+1 if k==3 else q-n+1
                for j in range(lo,hi+1):
                    r=h[j]-l[j]
                    if r<=0:continue
                    if k==3:
                        wk=(min(o[j],c[j])-l[j])/r if s==1 else (h[j]-max(o[j],c[j]))/r
                        ot=G[j+1]-G[j];ow=O[j+1]-O[j]
                        g=(wk>=.4) if w==0 else (ot>ow and s*(c[j]-o[j])>=0) if w==1 else (r<=.7*at[j] and ot>=ow)
                        if g:b=max(b,v[j])
                    else:b=max(b,G[j+1]-G[j] if w==0 else v[j])
            if k==17:
                a=0
                for j in range(i-n+1,i+1):a+=(O[j+1]-O[j])>(G[j+1]-G[j])
            for y in range(len(MS)):
                m=MS[y];f=e-n;u=nan
                if k==1:
                    p=(O[f]-O[f-m])/m;u=(O[e]-O[f])/n/p if p>0 else nan
                elif k==2:
                    p=G[e]-G[f];g=(cv[e]-cv[f])/n;t=(cv[f]-cv[f-m])/m
                    if w==0 or g>=(1. if w==1 else 1.5)*t:u=(O[e]-O[f])/p if p>0 else float(top)
                elif k==3:
                    j0=i-n+1;t=(cv[j0]-cv[j0-m])/m;u=b/t if t>0 and b>0 else nan
                elif k==4:
                    p=(G[e]-G[f])/n;t=(G[f]-G[f-m])/m;u=t/p if p>0 else float(top)
                elif k==5 or k==6:
                    o0=(O[f]-O[f-m])/m;g0=(G[f]-G[f-m])/m;o1=(O[e]-O[f])/n;g1=(G[e]-G[f])/n
                    if o0>0 and g0>0:
                        r1=o1/o0;r2=g0/g1 if g1>0 else float(top);u=r1*r2 if k==5 else min(r1,r2)
                elif k==7:                       # volume per progress, last n against the m before (progress = move towards the swing)
                    V=G if w==0 else cv if w==1 else O
                    p1=-s*(c[q]-c[q-n]);p0=-s*(c[q-n]-c[q-n-m]);v1=V[e]-V[f];v0=V[f]-V[f-m]
                    if p0>0 and v0>0:u=(v1/max(p1,.05*at[q]))/(v0/p0)
                elif k==8:                       # older extreme: 'n' candles or more before the swing, inside the last m
                    if n<m:
                        b2=q-m;
                        for j in range(q-m,q-n+1):
                            if (l[j]<l[b2] if s==1 else h[j]>h[b2]):b2=j
                        t=cv[q+1]-cv[b2+1];u=((O[q+1]-O[b2+1])-(G[q+1]-G[b2+1]))/t if t>0 else nan
                elif k==9:                       # after the swing (at most n candles) against the m before
                    j0=max(q+1,i+1-n);t1=cv[i+1]-cv[j0];t0=cv[q+1]-cv[q+1-m]
                    if t1>0 and t0>0:u=(O[i+1]-O[j0])/t1-(O[q+1]-O[q+1-m])/t0
                elif k==10:                      # candles whose middle lies in the outer part of the range of the last m; only the newest n of them
                    if x<len(NS):
                        ph=-1e18;pl=1e18
                        for j in range(i-m+1,i+1):ph=max(ph,h[j]);pl=min(pl,l[j])
                        zz=.1*(w+1)*(ph-pl);so=0.;sg=0.;cn=0;j=i
                        while j>i-m and cn<n:
                            mid=(h[j]+l[j])/2
                            if (mid<=pl+zz if s==1 else mid>=ph-zz):so+=O[j+1]-O[j];sg+=G[j+1]-G[j];cn+=1
                            j-=1
                        if cn==n and so+sg>0:u=so/(so+sg)
                elif k==11:
                    j0=q-n+1;V=G if w==0 else cv;t=(V[j0]-V[j0-m])/m;u=b/t if t>0 else nan
                elif k==12:
                    hh=-1e18;ll=1e18
                    for j in range(f,e):hh=max(hh,h[j]);ll=min(ll,l[j])
                    r0=0.
                    for j in range(f-m,f):r0+=h[j]-l[j]
                    r1=0.
                    for j in range(f,e):r1+=h[j]-l[j]
                    v0=cv[f]-cv[f-m]
                    if r0>0 and r1>0 and v0>0:u=((cv[e]-cv[f])/r1)/(v0/r0)
                elif k==13:
                    t=cv[q+n]-cv[q];u=(O[q+n]-O[q])/t if t>0 and y==0 else nan
                elif k==14:
                    if i>q:
                        j0=max(q+1,i+1-n);g1=(G[i+1]-G[j0])/(i+1-j0);g0=(G[q+1]-G[q+1-m])/m;u=g0/g1 if g1>0 else float(top)
                elif k==15:                      # n candles into the swing against n candles into the older extreme (at least 2n away, inside m)
                    if 2*n<m:
                        V=G if w==0 else cv;b2=q-m
                        for j in range(q-m,q-2*n+1):
                            if (l[j]<l[b2] if s==1 else h[j]>h[b2]):b2=j
                        v1=V[q+1]-V[q+1-n];v0=V[b2+1]-V[b2+1-n];u=v0/v1 if v1>0 else nan
                elif k==16:
                    if y<len(MS) and n<=m:
                        t=0.;a2=0.
                        for j in range(i-m+1,i-n+1):
                            g=G[j+1]-G[j];t+=g
                            if s*(c[i]-(h[j]+l[j])/2)>0:a2+=g
                        u=a2/t if t>0 else nan
                elif k==17:u=a/n if y==0 else nan
                elif k==18:
                    if i>q:
                        V=cv if w==0 else O;j0=max(q+1,i+1-n);v1=(V[i+1]-V[j0])/(i+1-j0);m2=max(1,m//10);v0=(V[q+1]-V[q+1-m2])/m2;u=v1/v0 if v0>0 else nan
                else:
                    p=(cv[f]-cv[f-m])/m;u=(cv[e]-cv[f])/n/p if p>0 else nan
                X[x,y,z]=u
    return X
