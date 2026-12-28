import numpy as np
dt=np.dtype([('t','i8'),('o','f8'),('h','f8'),('l','f8'),('c','f8'),('ao','f8'),('ah','f8'),('al','f8'),('ac','f8'),('sp','f8'),('n','i4'),('pad','i4')])
A=[np.fromfile(f'd{y}.bin',dt) for y in range(2011,2019)]
for y,a in zip(range(2011,2019),A):
    d=np.diff(a['t']); 
    print(y,len(a),np.datetime64(int(a['t'][0]),'s'),np.datetime64(int(a['t'][-1]),'s'),'price',round(a['c'].min()*100,1),round(a['c'].max()*100,1),'spread $ med/p95',np.round(np.percentile(a['sp']*100,[50,95]),2),'ticks/min med',int(np.median(a['n'])),'back',int((d<=0).sum()),'gaps>3h not weekend',int(((d>3*3600)&(d<40*3600)).sum()),'big jumps',int((abs(np.diff(np.log(a['c'])))>0.01).sum()),'bad hl',int(((a['h']<a['l'])|(a['sp']<0)).sum()))
