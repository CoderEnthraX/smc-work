from lib import *
rng=np.random.default_rng(1);bad=0;n=0
for nm in('NEW','OLD'):
    M=data(nm)
    for sec in(300,900,3600):
        B=tf(nm,sec);A=arrows(B);T=trades(nm,B,A)
        for j in rng.choice(len(A),60,replace=False):
            d=int(A[j,0]);i=int(A[j,1]);k=int(np.searchsorted(M['t'],(B['t'][i]//sec+1)*sec)) # first minute after the bar
            if k>=len(M['t']): continue
            x=M['o'][k];st=A[j,3];rk=(x-st)*d
            if rk<=0:
                bad+=T['valid'][j];continue
            best=0;stop=-1;hit=[-1]*len(LV);q=k
            while q<len(M['t']) and q<k+1440*60:
                if (M['l'][q]<=st if d==1 else M['h'][q]>=st): stop=q;break
                g=(M['h'][q]-x) if d==1 else (x-M['l'][q])
                for z,v in enumerate(LV):
                    if hit[z]<0 and g>=v*rk: hit[z]=q
                best=max(best,g)
                if hit[-1]>=0: break
                q+=1
            n+=1
            if stop!=T['stopi'][j] or list(T['hit'][j].astype(int))!=hit or abs(best/rk-T['mfe'][j])>1e-9: bad+=1
            if stop!=T["stopi"][j] or list(T["hit"][j].astype(int))!=hit or abs(best/rk-T["mfe"][j])>1e-9: print(nm,sec,j,"stop",stop,T["stopi"][j],"best",best/rk,T["mfe"][j],[(LV[z],a,int(b)) for z,(a,b) in enumerate(zip(hit,T["hit"][j])) if a!=b])
print('trades checked',n,'wrong',bad)
