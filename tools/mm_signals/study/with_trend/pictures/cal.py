import sys;sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/show')
from s4 import *
from PIL import Image,ImageDraw
P='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/61fdbf1e-image.jpg'
G=[g[k] if k!='t' else ut for k in('t','o','h','l','c')]
t,o,h,l,c,te=fold(*G,14400);ts=pd.to_datetime(t,unit='s')
def at(a,b,hi):
    k=np.flatnonzero((ts>=a)&(ts<b));i=k[h[k].argmax() if hi else l[k].argmin()];return i,(h if hi else l)[i]
def hom(A):
    M=[];b=[]
    for (u,v,x,y) in A:
        M+=[[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]];b+=[x,y]
    return np.r_[np.linalg.lstsq(np.array(M),np.array(b),rcond=None)[0],1].reshape(3,3)
n0=2000;N=lambda i,p:((np.asarray(i)-n0)/300,(np.asarray(p)-4000)/600)
def proj(H,i,p):
    u,v=N(i,p);q=np.stack([u*H[0,0]+v*H[0,1]+H[0,2],u*H[1,0]+v*H[1,1]+H[1,2],u*H[2,0]+v*H[2,1]+1]);return q[0]/q[2],q[1]/q[2]
