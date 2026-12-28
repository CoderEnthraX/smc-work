"""which clock does the file use? known years by price against my own minutes; hidden years only by opening hours and volume pattern (no prices shown)"""
from lib import *
z=np.load('ej/XK.npz');t=z['t'];c=z['c'];v=z['v']
mo=t.astype('datetime64[s]').astype('datetime64[M]')
def off_by_price(nm,a,b):
    B=tf(nm,900);r=[]
    for m in np.arange(np.datetime64(a),np.datetime64(b)):
        k=np.flatnonzero(mo==m);best=[]
        if len(k)<500: r.append((str(m),'few'));continue
        for q in range(-1,6):
            u=t[k]-q*3600;j=np.minimum(np.searchsorted(B['t'],u),len(B['t'])-1);w=B['t'][j]==u
            if w.sum()>200: best.append((float(np.median(np.abs(np.diff(B['c'][j][w])-np.diff(c[k][w])))),q,float(np.median(B['c'][j][w]-c[k][w]))))
        best.sort();r.append((str(m),'UTC%+d'%best[0][1],'%.2f/%.2f'%(best[0][0],best[1][0]),'level %+.2f'%best[0][2]))
    return r
for x in off_by_price('OLD','2011-05','2015-01')+off_by_price('OLD','2017-01','2018-06')+off_by_price('NEW','2021-01','2022-04')+off_by_price('NEW','2025-01','2025-10'): print(*x,end=' | ')
print()
# hidden years: per month first / last hour of the weekdays, and the hour with the strongest volume jump
h=(t%86400)//900
for m in np.unique(mo):
    if m<np.datetime64('2011-06'):
        k=np.flatnonzero(mo==m);d=t[k]//86400;s=np.flatnonzero(np.r_[True,d[1:]!=d[:-1]]);e=np.r_[s[1:],len(k)]-1;wd=((d[s]+3)%7)
        f=np.median(h[k][s])/4.;l=np.median(h[k][e][wd!=4])/4.;fr=np.median(h[k][e][wd==4])/4.;vv=np.bincount(h[k],weights=v[k],minlength=96)/np.maximum(np.bincount(h[k],minlength=96),1);jump=np.log((vv[8:88]+1e-9)/(np.convolve(vv,np.ones(4)/4,'full')[7:87]+1e-9));q=np.argsort(-jump)[:3]+8
        print(m,'first %.2f last %.2f friday %.2f'%(f,l,fr),'volume jumps at',' '.join('%d:%02d'%(x//4,x%4*15) for x in q),end=' | ')
print()
