import sys;sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/best');sys.argv=['x']
import numpy as np,eng as E,cont as C
from PIL import Image,ImageDraw
src=open('d1.py').read().split('r=R[...,0]')[0];exec(src)
r,gg,b=R[...,0],R[...,1],R[...,2]
cy=(gg-r>22)&(b-r>8)&(gg>115);rd=(r-gg>24)&(r-b>8)&(r>125);bl=(b-r>110)&(b-gg>60)
m=cy|rd
for y0,y1,x0,x1 in((60,140,1860,1920),(950,1177,890,945),(925,950,868,905),(0,200,0,385),(1080,1177,0,2576),(0,1177,2310,2576),(0,1177,0,236),(0,118,0,2576),(700,1177,1300,2576),(600,704,1028,1074),(600,688,1070,1114),(560,639,1125,1170),(500,581,1340,1386),(140,227,1500,1547),(100,167,1692,1737),(0,440,0,1380),(860,1177,480,580)):m[y0:y1,x0:x1]=0
T=[(60,388),(105,628),(150,867),(210,1172),(240,1322),(300,1628),(360,1936),(405,2175)]
dx=lambda x,y:(-28+73*(x-242)/2043)*(1155-y)/1155
A=[]
nu=lambda p:(p-3540)/40;tm=lambda k:(k-230)/200
# price rows: fit y=f(x,p) first
Yb=[(x,p,y) for x,p,y in Y];X=np.array([[1,x/1000,nu(p),x/1000*nu(p),(x/1000)**2*0+nu(p)**2] for x,p,y in Yb]);cf=np.linalg.lstsq(X,np.array([y for *_,y in Yb]),rcond=None)[0]
fy=lambda x,p:cf[0]+cf[1]*x/1000+cf[2]*nu(p)+cf[3]*x/1000*nu(p)+cf[4]*nu(p)**2
print('row fit',[(x,p,y,round(fy(x,p))) for x,p,y in Yb])
def fp(x,y):
    p=np.linspace(3495,3590,1901);return p[np.abs(fy(x,p)-y).argmin()]
K=np.array(T);cx=np.polyfit(K[:,0],K[:,1],2);print('time fit',np.round(np.polyval(cx,K[:,0])-K[:,1],1))
xk=lambda k,y:np.polyval(cx,k)+dx(np.polyval(cx,k),y)
ks=np.arange(34,426);hi=np.full(len(ks),np.nan);lo=hi.copy();cl=hi.copy();yp=770
for j,k in enumerate(ks):
    best=None
    # row centre: use mask around expected x for all rows
    ys=np.arange(110,1080);xs=np.round(xk(k,ys)).astype(int);w=np.stack([m[ys,xs+q] for q in(-2,-1,0,1,2)]);cnt=w[1:4].sum(0)
    q=np.flatnonzero(cnt>=1);q=q[np.abs(ys[q]-yp)<130]
    if len(q)<2:continue
    y=ys[q];x=xs[q[0]];hi[j]=fp(x,y.min());lo[j]=fp(x,y.max());bd=np.flatnonzero(w.sum(0)>=4);bd=bd[np.abs(ys[bd]-yp)<130];
    yb=ys[bd] if len(bd)>1 else y;up=cy[y,xs[q]].sum()>rd[y,xs[q]].sum();cl[j]=fp(x,yb.min() if up else yb.max());yp=y.mean()
print('missing',np.isnan(hi).sum())
i=np.arange(len(ks));g=~np.isnan(hi);hi,lo,cl=[np.interp(i,i[g],q[g]) for q in(hi,lo,cl)]
pc=np.r_[cl[0],cl[:-1]];at=E.wma(np.maximum(hi,pc)-np.minimum(lo,pc),14);d=np.diff(E.wma(cl,14),prepend=np.nan);u=d>1e-7*cl;v=d<-1e-7*cl;tu=u&~np.r_[False,u[:-1]];td=v&~np.r_[False,v[:-1]]
B,D,F=E.events(hi,lo,E.roll(hi,120,1),E.roll(lo,120,-1));S=C.sig(B,D,hi,lo,cl,at,tu,td,2.,True)
hm=lambda k:'%02d:%02d'%(4+k//60,k%60)
print('atr',np.nanmean(at));print('swings',hm(ks[hi.argmax()]),hi.max(),hm(ks[lo.argmin()]),lo.min())
A=E.arrows(B,D,F,hi,lo,cl,at,1.,tu,td,E.nxt(tu),E.nxt(td))
print('old arrows',[(hm(ks[a]),'SELL' if s==-1 else 'BUY' if s==1 else 'removed') for a,_,s in A if abs(s)==1])
SG=[]
for a,w,s in S:
    e=cl[a];sl=(lo if s==1 else hi)[w];rk=abs(e-sl);res='open'
    for q in range(a+1,len(cl)):
        if (lo[q]<=sl if s==1 else hi[q]>=sl):res+=' SL';break
        for z in(1,2,3):
            if (hi[q]-e if s==1 else e-lo[q])>=z*rk:res='%dR'%z if res=='open' or res[0]<str(z) else res
    print(hm(ks[a]),'BUY' if s==1 else 'SELL',round(e,1),'sl',round(sl,1),res);SG.append((int(ks[a]),int(s),e,sl,res))
if __name__=='__main__':
    o=im.copy();q=ImageDraw.Draw(o)
    for j,k in enumerate(ks):
        x=xk(k,600);
        for _ in range(2):y1=fy(x,hi[j]);x=xk(k,y1)
        y2=fy(x,lo[j]);q.line([(x,y1),(xk(k,y2),y2)],fill=(255,0,255),width=2)
    o.crop((130,60,2320,1100)).save('chk1.png')
