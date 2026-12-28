"""average move per New York hour (in % of the average hourly range) and per weekday, by period"""
from ic import *
B={};
for nm in('OLD','NEW'): B[nm]=tf(nm,3600)
print('hour NY | '+' | '.join(ER)+'   = average move of that hour, in 0.01 of ATR(1h) (t)')
out={}
for e,(nm,a,b) in ER.items():
    N,X,at,A=feats(nm,3600);Q=B[nm];y=yr(Q['t']);f=(Q['c']-Q['o'])/at;hr=((Q['ny']%86400)//3600).astype(int);m=(y>=a)&(y<=b)
    for H in range(24):
        w=f[m&(hr==H)];out[H,e]=(w.mean()*100,w.mean()/w.std()*np.sqrt(len(w))) if len(w)>20 else (0,0)
for H in range(24):
    z=sum(out[H,e][1] for e in ('11-12','13-14','21','22','23'))/np.sqrt(5)
    print('%2d-%2d z %+4.1f |'%(H,(H+1)%24,z)+' | '.join('%+5.1f (%+.1f)'%out[H,e] for e in ER))
