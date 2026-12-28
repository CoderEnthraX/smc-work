"""is 'aligned + calm goes on' a general pattern? all futures markets, known years only (May 2011 - 2024), daily closes"""
from fut import *
import glob,sys
GR={'metals':'GOLD SILVER PLAT PALLAD COPPER ALUMINIUM_LME IRON','energy':'CRUDE_W BRENT-LAST HEATOIL GASOILINE GAS_US','farm':'CORN WHEAT SOYBEAN SOYMEAL SOYOIL OATIES RICE REDWHEAT COFFEE COCOA SUGAR11 COTTON2 OJ LIVECOW LEANHOG FEEDCOW LUMBER-new','bonds':'US2 US5 US10 US30 BUND BOBL SHATZ GILT OAT BTP JGB CAD10','stocks':'SP500 NASDAQ DOW RUSSELL DAX EUROSTX CAC FTSE100 AEX SMI NIKKEI TOPIX HANG KOSPI SPI200','currencies':'AUD CAD CHF EUR GBP JPY NZD MXP NOK SEK DX'}
def get(n,**k):
    try: t,r,raw=fut(n,**k)
    except FileNotFoundError: return None
    r=np.clip(np.nan_to_num(r),-.3,.3)
    if len(t)<700: return None
    f,c,sd,p=facts(r);return t,r,f,c,sd,p
def pool(ns,th=.36,h=5,L=14,**k):
    A={};O=[]
    for n in ns:
        g=get(n,**k)
        if g is None: continue
        t,r,f,c,sd,p=g;d=np.sign(np.nan_to_num(f));y=fwd(p,sd,h)*d;ok=~np.isnan(f)&~np.isnan(c)&~np.isnan(y)&(sd>0);y=np.clip(y,-4,4)
        for lb,q in(('calm',c<1),('not calm',c>=1)):
            m=ok&(abs(f)>=th)&q;A.setdefault(lb,[]).append((t[m],y[m],n))
    out=''
    for lb in('calm','not calm'):
        T=np.concatenate([a[0] for a in A[lb]]);Y=np.concatenate([a[1] for a in A[lb]]);o=np.argsort(T,kind='stable');m,tt=bt(Y[o],T[o],L);pos=sum(a[1].mean()>0 for a in A[lb] if len(a[1])>30);tot=sum(len(a[1])>30 for a in A[lb]);out+=' | %-8s days %6d up-with-signal %.1f%% mean %+.3f (t %+.1f) markets in plus %d of %d'%(lb,len(Y),100*(Y>0).mean(),m,tt,pos,tot)
    return out
if __name__=='__main__':
    for h in(1,5,10):
        print('--- next %d days, place >= .36'%h)
        for g,ns in GR.items(): print('  %-11s'%g,pool(ns.split(),h=h,L=14 if h<10 else 28),flush=True)
        print('  %-11s'%'ALL',pool(' '.join(GR.values()).split(),h=h,L=14 if h<10 else 28),flush=True)
