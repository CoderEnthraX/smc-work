from exam import *
Y={f'{y%100}':('OLD',int(np.datetime64(f'{y}-01-01','s').astype('int64')),int(np.datetime64(f'{y+1}-01-01','s').astype('int64'))) for y in range(2011,2015)};Y.update({f'{y%100}':('NEW',int(np.datetime64(f'{y}-01-01','s').astype('int64')),int(np.datetime64(f'{y+1}-01-01','s').astype('int64'))) for y in range(2021,2027)})
for n,f in(('strong',S_(1.)),('normal',S_(.6)),('trend no quiet <.6',S_(0.,.6))):
    O=runx(900,f,Y);print(n,'year: signals, win at 1R / 2R / 3R, net R at 1R / 2R / 3R')
    for e,T in O.items():
        a=[summ({e:T},t) for t in(1.,2.,3.)];r=[x[0][0] for x in a];print('   20%s %4d  %3.0f / %3.0f / %3.0f %%   %+.2f / %+.2f / %+.2f'%(e,r[0][0],r[0][1],r[1][1],r[2][1],r[0][2],r[1][2],r[2][2]),' buys %d sells %d'%((T['d']==1).sum(),(T['d']==-1).sum()))
O=runx(900,S_(1.),Y)
q={}
T=O['26'];m=T['t'].astype('datetime64[s]').astype('datetime64[M]');r=rr(T,1.,False)
print('2026 strong by month',{str(x)[2:]:(int((m==x).sum()),float(np.nansum(r[m==x]))) for x in np.unique(m)})
