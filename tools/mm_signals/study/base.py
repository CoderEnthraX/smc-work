from lib import *
import sys
def line(nm,sec,N=100,bo=1.0,yrs=None,**k):
    B=tf(nm,sec);A=arrows(B,N,bo);T=trades(nm,B,A,**k);y=T['t'].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
    m=T['valid']&(np.isin(y,yrs) if yrs else True)
    s='%-4s %5ds N%-4d arrows %6d del %2.0f%% stop $%5.2f cost %.2fR |'%(nm,sec,N,m.sum(),100*(A[m,5]>=0).mean(),np.median(T['risk'][m]),np.median(T['cost'][m]))
    for t in(1.,2.,3.,5.):
        g=rr(T,t,False)[m];r=rr(T,t)[m];f=~np.isnan(g);w=(g[f]>0).mean()*100
        s+=' %gR win %4.1f gross %+.3f net %+.3f |'%(t,w,g[f].mean(),r[f].mean())
    return s
if __name__=='__main__':
    # 2015-2018 = final check years, NOT shown here
    for nm,ys in(('OLD',[2011,2012,2013,2014]),('NEW',[2021,2022,2023]),('NEW',[2024,2025,2026])):
        print(ys[0],'-',ys[-1])
        for sec in(60,300,900,1800,3600,14400): print(line(nm,sec,yrs=ys))
