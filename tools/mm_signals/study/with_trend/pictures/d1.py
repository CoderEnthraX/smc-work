import numpy as np
from PIL import Image,ImageDraw
P='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/ceeda48d-image.jpg'
def hom(A):
    M=[];b=[]
    for (u,v,x,y) in A:
        M+=[[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]];b+=[x,y]
    return np.r_[np.linalg.lstsq(np.array(M,float),np.array(b,float),rcond=None)[0],1].reshape(3,3)
im=Image.open(P).convert('RGB');R=np.asarray(im).astype(int)
# minutes after 04:00, price-3500
Y=[(2343,3580,113),(2360,3560,362),(2362,3550,486),(2350,3540,609),(2345,3530,731),(2340,3520,852),(2335,3510,972),(2333,3500,1092),(130,3571.98,185),(380,3572.6,178),(2240,3572.6,205),(240,3513.9,912),(2230,3513.9,925)]
r=R[...,0];gg=R[...,1];b=R[...,2]
cy=(gg-r>45)&(b-r>30)&(gg>110);rd=(r-gg>45)&(r-b>25)&(r>120)
m=cy|rd
m[:140,1860:1920]=0;m[950:,890:945]=0;m[925:950,868:905]=0;m[:200,:385]=0;m[1100:]=0;m[:,2312:]=0;m[:,:236]=0
np.save('m1.npy',np.stack([cy&m,rd&m]))
# column profile period
col=m.sum(0);print([int(x) for x in col[1000:1060]])
s=col[300:2280]-np.convolve(col,np.ones(25)/25,'same')[300:2280]
f=np.abs(np.fft.rfft(s*np.hanning(len(s)),1<<16));k=np.arange(len(f))/65536;w=(k>1/7)&(k<1/4);print('period',1/k[w][f[w].argmax()])
for a in range(240,2280,340):
    q=col[a:a+340]-np.convolve(col,np.ones(25)/25,'same')[a:a+340];f=np.abs(np.fft.rfft(q*np.hanning(len(q)),1<<15));k=np.arange(len(f))/32768;w=(k>1/7)&(k<1/4);print(a,round(1/k[w][f[w].argmax()],3))
