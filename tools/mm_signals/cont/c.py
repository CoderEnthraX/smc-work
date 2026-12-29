import sys,os,types
sys.path[:0]=['/home/user/smc-work/tools/mm_signals/tests15'];sys.modules['day90']=types.SimpleNamespace(w90=None)
import pandas as pd,numpy as np,ref15 as R
SH=.00005
def load(f):
    d=pd.read_csv(f,sep='\t');d.columns=[c.strip('<>').lower() for c in d.columns]
    d['t']=(pd.to_datetime(d.date+' '+d.time,format='%Y.%m.%d %H:%M:%S')-pd.Timedelta('2h')).dt.tz_localize('UTC')
    r=types.SimpleNamespace(t=pd.DatetimeIndex(d.t),o=(d.open+SH).round(5).values,h=(d.high+SH).round(5).values,l=(d.low+SH).round(5).values,c=(d.close+SH).round(5).values)
    pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc);r.ist=r.t.tz_convert('Asia/Kolkata').strftime('%d %H:%M');return r
if __name__=='__main__':
    for f,k,wins in(('m1.csv','1m',[('29 13:20','29 13:40'),('29 15:44','29 15:46')]),('m5.csv','5m',[('29 13:15','29 13:50'),('29 18:15','29 18:40')])):
        r=load(f);S=R.states(r,k,tick=1e-5,pip=10);ix=list(r.ist)
        print(k,'signals', [(r.ist[i],'BUY' if (s['ar'] or s['aj'])>0 else 'SELL','M' if s['aj'] else 'm') for i,s in enumerate(S) if (s['ar'] or s['aj'])][-22:])
        prev=None
        for i,s in enumerate(S):
            z=(s['z'],s['arm'])
            if z!=prev and i>len(S)-(900 if k=='1m' else 600):print('  ',r.ist[i],'trade',s['z'],'arm',s['arm'],'last',s['last'])
            prev=z
        for a,b in wins:
            for i in range(len(S)):
                if a<=r.ist[i]<=b and i>len(S)-1500:
                    s=S[i];print(k,r.ist[i],*(f'{x:.5f}' for x in(r.o[i],r.h[i],r.l[i],r.c[i])),'maj',s['maj'][0],r.ist[s['maj'][1]],s['maj'][2],'min',s['mi'][0],r.ist[s['mi'][1]],s['mi'][2],f"rng {100*(r.c[i]-s['ll'])/(s['hh']-s['ll']):.1f} {s['hh']:.5f} {s['ll']:.5f} atr {1e4*r.tr[i-13:i+1].mean():.2f}")
