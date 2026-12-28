"""ejtraderLabs 15m candles -> npz (broker clock). prints NOTHING about the hidden years"""
import subprocess,numpy as np,io,sys
R='/home/user/ejtraderlabs/historical-data'
for s in ('XAUUSD','EURUSD','GBPUSD','USDJPY','AUDUSD','USDCAD','USDCHF','EURGBP','EURJPY','GBPJPY','AUDJPY','EURCHF'):
    b=subprocess.run(['git','-C',R,'show',f'HEAD:{s}/{s}m15.csv'],capture_output=True).stdout.decode().split('\n')[1:]
    b=[x.split(',') for x in b if x]
    t=np.array([x[0] for x in b],'datetime64[s]').astype('int64');P=np.array([[float(q) for q in x[1:6]] for x in b])
    np.savez(f'/tmp/claude-0/s/626716654269/scratchpad/acc/ej/{s}.npz',t=t,o=P[:,0],h=P[:,1],l=P[:,2],c=P[:,3],v=P[:,4])
    bad=((P[:,1]<P[:,[0,3]].max(1))|(P[:,2]>P[:,[0,3]].min(1))).sum();print(s,len(t),'first',str(np.datetime64(int(t[0]),'s')),'last',str(np.datetime64(int(t[-1]),'s')),'broken candles',int(bad),'time goes back',int((np.diff(t)<=0).sum()))
