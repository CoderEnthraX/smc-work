from PIL import Image
import numpy as np
im=np.asarray(Image.open('e0.png').convert('RGB')).astype(float)
def tip(x0,x1,ya,yb,ch):                       # brightness of the wick along y, half of its level = its end
    a=im[ya:yb,x0:x1+1];s=(a[...,0]-0.5*(a[...,1]+a[...,2])) if ch=='red' else (0.5*(a[...,1]+a[...,2])-a[...,0]);p=s.max(1)
    top=np.median(np.sort(p)[-12:]);h=top/2
    ys=np.where(p>h)[0];e=ys.max()
    if e+1<len(p):e=e+(p[e]-h)/max(p[e]-p[e+1],1e-6)
    return e+ya,top
def linec(x0,x1,ya,yb):                        # centre of a bright line
    a=im[ya:yb,x0:x1+1].sum(2).mean(1);a=a-np.median(a);a[a<a.max()*.35]=0;y=np.arange(ya,yb);return (a*y).sum()/a.sum()
b=[linec(x,x+12,1332,1351) for x in range(676,760,14)];m=[linec(x,x+3,1354,1367) for x in range(664,760,1)]
print('BUY line y at x 676..760',[round(v,2) for v in b]);print('Major Low line y',np.round(np.percentile(m,[10,50,90]),2))
s=[linec(x,x+8,1455,1478) for x in (653,680,709,737)];print('SL line y',[round(v,2) for v in s])
for nm,x0,x1,c in (('13:26',607,612,'red'),('13:27',613,617,'red'),('13:28',620,624,'teal'),('13:29',625,629,'teal'),('13:30',630,634,'red'),('13:31',636,640,'teal'),('13:32',642,646,'teal'),('13:33',646,651,'red'),('13:34',653,656,'red'),('13:35 star',658,662,'teal')):
    e,t=tip(x0,x1,1300,1372,c);print(nm,'low ends at y %.1f (level %.0f)'%(e,t))
