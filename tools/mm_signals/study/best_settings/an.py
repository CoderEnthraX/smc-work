# G[N,avg,atr,bo,year,14]. choose on some years, check on the others
import sys,numpy as np
NS=[15,20,30,40,60,80,120,180,240,360,540,720,1080];AV=[3,5,8,10,14,20,28,40,60];AT=[7,14,28];BO=[0,.5,1,1.5,2,3,4]
def met(S):  # sum over years -> mean of net 1R,2R,3R
    with np.errstate(all='ignore'):return (S[...,2]/S[...,0]+S[...,5]/S[...,3]+S[...,8]/S[...,6])/3
def smooth(S):   # neighbours in every direction added (sum of trades), so one lucky corner cannot win
    T=S.copy()
    for ax in(0,1,3):
        U=np.swapaxes(T,0,ax);V=U.copy();V[1:]+=.5*U[:-1];V[:-1]+=.5*U[1:];T=np.swapaxes(V,0,ax)
    return T
def pick(G,yrs,rows,minn):
    S=G[rows][:,:,:,:,yrs].sum(4);n=S[...,9];m=met(smooth(S));m=np.where(n>=minn,m,-9);k=np.unravel_index(np.nanargmax(m),m.shape);return (rows[k[0]],)+tuple(int(x) for x in k[1:])
def show(q):
    if q[0]<1:return 'n 0'
    return 'n %6d win %4.1f/%4.1f/%4.1f net %+.3f %+.3f %+.3f avg %+.3f wait %.0f'%(q[9],*[100*q[3*k+1]/max(q[3*k],1) for k in range(3)],*[q[3*k+2]/max(q[3*k],1) for k in range(3)],met(q),q[11]/q[9])
nm=lambda k:'N%d avg%d atr%d bo%s'%(NS[k[0]],AV[k[1]],AT[k[2]],BO[k[3]])
if __name__=='__main__':
    for sec in map(int,sys.argv[1].split(',')):
        G=np.load('g%d.npy'%sec);Y=[y for y in range(23) if G[4,4,1,2,y,9]>0];print('=====',sec//60,'min, years',Y[0]+2004,Y[-1]+2004)
        for lab,rows,dflt in(('MINOR',[2,3,4,5,6,7],(6,4,1,2)),('MAJOR',[8,9,10,11,12],(9,4,1,2))):
            D=G[dflt];tot=D.sum(0);mn=max(20,.25*tot[9]*.5)
            print(lab,'default      ',show(tot))
            h=len(Y)//2;A,B=Y[:h],Y[h:]
            for a,b,t in((A,B,'pick on %d-%d, check on %d-%d'%(A[0]+2004,A[-1]+2004,B[0]+2004,B[-1]+2004)),(B,A,'pick on %d-%d, check on %d-%d'%(B[0]+2004,B[-1]+2004,A[0]+2004,A[-1]+2004))):
                k=pick(G,a,rows,mn);print('  %-46s %-24s chosen years %+.3f | CHECK %s | default there %+.3f'%(t,nm(k),met(G[k][a].sum(0)),show(G[k][b].sum(0)),met(D[b].sum(0))))
            acc=np.zeros(14);ks=[];win=0
            for y in Y:
                k=pick(G,[z for z in Y if z!=y],rows,mn);ks.append(nm(k));acc+=G[k][y];a_,d_=met(G[k][y]),met(D[y]);win+=a_>d_
            print('  leave one year out: chosen %s | default %+.3f | better in %d of %d years'%(show(acc),met(tot),win,len(Y)))
            k=pick(G,Y,rows,mn);print('  ALL years pick',nm(k),show(G[k].sum(0)),'| LOYO picks:',{q:ks.count(q) for q in set(ks)})
