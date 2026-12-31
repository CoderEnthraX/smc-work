import sys,numpy as np
from cur0 import NS,AV,BO,m
from an import smooth
def show(q):return 'n%6d %4.1f/%4.1f/%4.1f R %+.3f %+.3f %+.3f avg %+.3f wait %4.1f'%(q[9],*[100*q[3*k+1]/max(q[3*k],1) for k in range(3)],*[q[3*k+2]/max(q[3*k],1) for k in range(3)],m(q),q[11]/max(q[9],1))
def pick(G,Y,rows,avs,mw,mn):
    S=G[:,:,:,Y].sum(3);T=smooth(S[:,:,None])[:,:,0];T=np.where(np.isfinite(T),T,0)
    with np.errstate(all='ignore'):
        v=(T[...,2]/T[...,0]+T[...,5]/T[...,3]+T[...,8]/T[...,6])/3;w=S[...,11]/S[...,9];ok=(w<=mw)&(S[...,9]>=mn*len(Y))
    best=None
    for a in rows:
        for b in avs:
            for c in range(len(BO)):
                if ok[a,b,c] and (best is None or v[a,b,c]>best[0]):best=(v[a,b,c],a,b,c)
    return best[1:] if best else (rows[0],3,2)
rg=np.random.default_rng(0)
for s in map(int,sys.argv[1].split(',')):
    G=np.load('e%d.npy'%s)[:,:,0];Y=[y for y in range(23) if G[3,3,2,y,9]>0];print('=====',s//60,'min')
    mn={60:200,180:120,300:80,900:30,1800:20,3600:15,7200:8,10800:6,14400:5,86400:2}[s]
    for lab,d,sets in(('MINOR',(5,3,2),(('BO only',[5],[3],[0]),('BO+N',list(range(0,7)),[3],[0]),('all',list(range(0,7)),range(1,7),[0]))),('MAJOR',(8,3,2),(('BO only',[8],[3],[0]),('BO+N',list(range(7,11)),[3],[0]),('all',list(range(7,11)),range(1,7),[0])))):
        D=G[d];print(lab,'default          ',show(D[Y].sum(0)))
        for mw in(12,20,40):
            for nm,rows,avs,_ in sets:
                g=mn*(1 if lab=='MINOR' else .5);ks=[pick(G,[z for z in Y if z!=y],rows,avs,mw,g) for y in Y];R=np.array([G[k][y] for k,y in zip(ks,Y)]);A=R.sum(0);k=pick(G,Y,rows,avs,mw,g)
                bs=[]
                for _ in range(600):
                    j=rg.integers(0,len(Y),len(Y));bs.append((m(R[j].sum(0))-m(D[Y][j].sum(0)),m(R[j].sum(0))))
                bs=np.nanpercentile(bs,[2.5,97.5],axis=0)
                print('  wait<=%d %-8s LOYO %s | gain 95%% %+.2f..%+.2f, R %+.2f..%+.2f | full pick N%d avg%d bo%s  same %d/%d'%(mw,nm,show(A),bs[0,0],bs[1,0],bs[0,1],bs[1,1],NS[k[0]],AV[k[1]],BO[k[2]],sum(z==k for z in ks),len(ks)))
