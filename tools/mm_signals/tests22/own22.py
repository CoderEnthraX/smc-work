# EURUSD: the user's MT5 file (M1, 1 Oct - 29 Dec, + 0.5 pip = about OANDA), every timeframe, CONT ON: own Pine = separate rules; prints the CONT trades of 29 Dec
import sys;S_='/tmp/claude-0/s/626716654269/scratchpad/'
from c22 import *
import importlib.util as U
_s=U.spec_from_file_location('eurdata',S_+'c4/data.py');DT=U.module_from_spec(_s);_s.loader.exec_module(DT)
def cs_of(k):return CS[k]
def eur(k,n=None):
    m=CS[k]//60;a=DT.M1 if m==1 else DT.M1.resample(f'{m}min',**(dict(origin=pd.Timestamp('2026-10-01 03:30',tz='Asia/Kolkata')) if m>=60 else {})).agg(dict(open='first',high='max',low='min',close='last')).dropna()
    if n:a=a.iloc[-n:]
    return Data(CS[k],a.index.tz_convert('UTC').as_unit('s').asi8,a.open.values,a.high.values,a.low.values,a.close.values)
ist=lambda ms:pd.Timestamp(ms,unit='ms',tz='UTC').tz_convert('Asia/Kolkata').strftime('%d %b %H:%M')
if __name__=='__main__':
    for k in sys.argv[1].split(','):
        d=eur(k,int(sys.argv[2]) if len(sys.argv)>2 else 7000);t0=time.time();log=[]
        bad,env,al=test(k,d,'EURUSD',sym='eur');print('   secs %.0f'%(time.time()-t0))
        print('   CONT alerts of 29 Dec:',[ist(d.TMl[i])+' '+(x[1] if isinstance(x,tuple) else str(x)).split('|')[0].strip()[:40] for i,x in al if 'CONT' in str(x) and ist(d.TMl[i]).startswith('29 Dec')][:14])
