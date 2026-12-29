"""other markets only (gold and precious metals left out): which second fact separates strong and weak days of the rule (aligned .36 + calm)?"""
import sys
from law import *
OUT={'GOLD','GOLD_micro','SILVER','SILVER-mini','PLAT','PALLAD'}
M=[m for m in allm() if m['n'] not in OUT];k0=sorted(M[0]['F'])
R={k:[] for k in k0+['place']};T=[];Y={1:[],3:[],5:[],10:[]};N=[]
for j,m in enumerate(M):
    F=m['F'];q=np.mean([F[f'p{n}'] for n in(5,10,20,50,100,200)],0);d=np.sign(np.nan_to_num(q));k=(abs(q)>=.36)&(F['u_v14_250']<0)&np.isfinite(F['m250'])&(F['sd']>0)&~np.isnan(m['y'][10])
    for f in k0: R[f].append((F[f]*(1 if f[:2]=='u_' or f=='sd' else d))[k])
    R['place'].append(abs(q)[k]);T.append(m['t'][k]);N.append(np.full(k.sum(),j))
    for h in Y: Y[h].append((m['y'][h]*d)[k])
R={f:np.concatenate(v) for f,v in R.items()};T=np.concatenate(T);Y={h:np.concatenate(v) for h,v in Y.items()};N=np.concatenate(N)
if __name__=='__main__':
    print('rule days on other markets',len(T),' next 1 / 3 / 5 / 10 days:',' '.join('%+.3f (%+.1f)'%mean_t(T,Y[h],14 if h<6 else 28) for h in Y))
    E_=[(np.datetime64('1900'),np.datetime64('1995')),(np.datetime64('1995'),np.datetime64('2011')),(np.datetime64('2011'),np.datetime64('2030'))];out=[]
    for f in R:
        if f=='sd': continue
        x=R[f];b=np.nanquantile(x,[0,.2,.4,.6,.8,1]);s='%-10s'%f;v3=[]
        for i in range(5):
            k=(x>=b[i])&(x<=b[i+1]);v3.append(Y[5][k].mean())
        lo=(x<=b[1]);hi=(x>=b[4]);z=Y[5]*0
        a,ta=mean_t(T[lo],Y[5][lo]);c,tc=mean_t(T[hi],Y[5][hi]);se=np.sqrt((a/max(abs(ta),.01))**2+(c/max(abs(tc),.01))**2);dif=(c-a)/se
        er=' '.join('%+.2f'%(Y[5][hi&(T>=p)&(T<q)].mean()-Y[5][lo&(T>=p)&(T<q)].mean()) for p,q in E_);mk=np.mean([Y[5][hi&(N==j)].mean()>Y[5][lo&(N==j)].mean() for j in range(len(M)) if (hi&(N==j)).sum()>40 and (lo&(N==j)).sum()>40])
        out.append((abs(dif),s+' fifths of 5-day move: '+' '.join('%+.3f'%v for v in v3)+' | top - bottom %+.3f (t %+.1f) eras %s, %2.0f%% of markets | 1-day top - bottom %+.3f'%(c-a,dif,er,100*mk,Y[1][hi].mean()-Y[1][lo].mean())))
    for _,s in sorted(out,reverse=True): print(s)
