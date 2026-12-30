# weekly / monthly charts: values and signals against plain numpy on daily candles
from trend import *
D=[np.asarray(x) for x in cand(86400)];wk=(nyw(D[0])//pd.Timedelta(days=7)).values;n=len(D[0]);i0=np.flatnonzero(np.r_[True,wk[1:]!=wk[:-1]]);i1=np.r_[i0[1:],n]
o=D[1][i0];h=np.array([D[2][a:b].max() for a,b in zip(i0,i1)]);l=np.array([D[3][a:b].min() for a,b in zip(i0,i1)]);c=D[4][i1-1];H,L,C=D[2],D[3],D[4];lc=np.log(C)
pc=np.r_[np.nan,C[:-1]];pct=100*(np.fmax(H,pc)-np.fmin(L,pc))/C;pl=lambda x,a,b:min(.5,max(-.5,(x-b)/(a-b)-.5)) if a>b else 0.
def val(j):
    k=i0[j];x=np.log(c[j]);S=1.2533*np.abs(np.diff(lc[k-61:k])).mean();m=[(x-lc[k-q])/(S*q**.5) for q in(60,120,250)];ca=pct[k-14:k].mean()/pct[k-250:k].mean()
    sc=np.mean([pl(c[j],h[j],l[j])]*2+[pl(c[j],H[k-q:k].max(),L[k-q:k].min()) for q in(1,10,20,50,100,200)]);a=max(0,j-49);return m,ca,sc,pl(c[j],h[a:j+1].max(),l[a:j+1].min())
MO[0]=sys.argv[1]
rq=Req(cand(86400),None,'1W');d,_=win(604800,'2021-01-01',298);env=make2(d,{'xTr':True,'xSt':True,'xSr':MO[0]},rq);bad=[0,0];V={}
def each(e,i):
    g=e.g
    if g['vOk']:
        j=i-1;m,ca,sc,ps=val(j);bad[1]+=1;V[j]=(m,ca,sc,ps)
        if max(abs(g['vM']-m[2]),abs(g['vC']-ca),abs(g['vS']-sc),abs(g['vP']-ps))>1e-6 or g['vD']!=(1 if min(m)>0 else -1 if max(m)<0 else 0):bad[0]+=1;bad[0]<4 and print(j,g['vM'],m,g['vC'],ca,g['vS'],sc)
run(env,each=each);on=lambda j:j in V and min(V[j][0])>0 and V[j][3]>=.4-1e-9;W=[];last=-99
for j in sorted(V):
    if on(j) and j-1 in V and not on(j-1) and j-last>=16:W.append((j+1,abs(V[j][0][2])>=.8 and V[j][1]<LV[MO[0]][0] and V[j][2]>=LV[MO[0]][1]));last=j
print('1W: values',bad[1],'wrong',bad[0],MO[0],'signals',len(W),'strong',sum(w[1] for w in W),'same',W==[(x.b,bool(x.st)) for x in env.g['tg'] if x.d==1],[x.d for x in env.g['tg']])
