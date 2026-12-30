import new as N;from run2 import *
sec,a,n=[(3600,'2022-03-01',5000),(900,'2022-09-01',6000),(300,'2023-03-01',6000),(86400,'2021-12-20',1200)][int(sys.argv[1])]
if len(sys.argv)>2:run2=sys.modules['run2'];run2.XT[:]=[[('close > k60 and close > k12 and close > k25 ? 1','close > k12 and close > k25 ? 1')],[('na(k25) or not tOk ? 0 : close > k60','na(k25) or not tOk ? 0 : close > k60[24]')]][int(sys.argv[2])]
d,i0=win(sec,a,n);E,tr=N.exp(d,i0,sec);e=make2(d,dict(xAf=True),Req(cand(86400)));b=[]
run(e,each=lambda en,i:b.append(i) if int(en.g['tNw'])!=tr[i] else None);print(sec,a,sys.argv[2:],'trend of every candle: up %d down %d none %d, wrong %d'%((tr==1).sum(),(tr==-1).sum(),(tr==0).sum(),len(b)),b[:5])
