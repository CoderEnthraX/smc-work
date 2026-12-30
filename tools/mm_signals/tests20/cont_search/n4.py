import n3
from n3 import *
import a3b
P0=a3b.patched
def ext(seed):
    y=P0(seed);y=y[y.index<=pd.Timestamp('2026-12-30 13:23',tz='Asia/Kolkata')]
    k=[('13:23',260),('13:30',272),('13:38',290),('13:40',262),('13:41',232),('13:43',215),('13:46',180),('13:49',135),('13:52',152),('13:56',125),('13:59',95),('14:01',88),('14:04',75),('14:05',95),('14:06',118),('14:07',110),('14:08',108)]
    T=[pd.Timestamp('2026-12-30 '+a,tz='Asia/Kolkata') for a,_ in k];g=np.random.default_rng(900+(seed or 0));t=pd.date_range(T[0]+pd.Timedelta(minutes=1),T[-1],freq='1min')
    c=np.interp(t.as_unit('s').asi8,pd.DatetimeIndex(T).as_unit('s').asi8,[b for _,b in k]);o=np.r_[260,c[:-1]];h=np.maximum(o,c)+g.integers(1,6,len(c));l=np.minimum(o,c)-g.integers(1,6,len(c))
    m=t.strftime('%H:%M');h[m=='13:39']=300;l[m=='14:04']=70;l[m>'14:04']=np.maximum(l[m>'14:04'],73);o[m=='14:05']=75
    l=np.where(m<'14:04',np.maximum(l,72),l)
    return pd.concat([y,pd.DataFrame(dict(open=o,high=h,low=l,close=c),index=t)*1e-5+pd.DataFrame(1.06,index=t,columns=['open','high','low','close'])]).round(5)
a3b.patched=ext
n3.ST[:]=[s for s in n3.ST]+[(1,'30 14:07','C',1,75)]+[(n,{3:'30 14:06',5:'30 14:05',15:'30 14:00',30:'30 14:00',60:'30 13:30',120:'30 13:30'}[n],'-',0,0) for n in(3,5,15,30,60,120)]
n3.OPT[:]=[('v1.9',dict(part=-99,rep=1))]+[('K%d KC%d RA%d age%d'%(k,kc,ra,ag),dict(K=k,KC=kc,RA=ra,age=ag)) for k in range(6,18) for kc in range(5,12) for ra in(0,1) for ag in(0,1)]
if __name__=='__main__':
    import time;t=time.time();table(seeds=10);print(round(time.time()-t))
