import pickle,sys,numpy as np;from grid import *
for s in map(int,sys.argv[1].split(',')):
    O=pickle.load(open(SP+'gr%d.pk'%s,'rb'));print('=====',s//60,'min')
    for (k,nm),o in O.items():
        t=o['t'];p=np.unravel_index(np.argmax(t),t.shape);n=o['cnt'][p];hn,hs,hb=o['hid'];i,j,l=p;q=(slice(max(0,i-2),i+3),slice(max(0,j-20),j+21),slice(max(0,l-2),l+3));ok=o['cnt'][q]>=o['mn'];lift=(o['R'][q]/np.maximum(o['cnt'][q],1))[ok]-o['base'][3]
        bk=o['A'][p]/np.maximum(o['C'][p],1)-o['Sb']/np.maximum(o['Nb'],1)
        print('%-11s%-25s N%6d %4.1f%% %+.2fR | best n%2d m%3d x%.1f: %5d (%4.1f/mo) %4.1f/%4.1f/%4.1f%% %+.2fR t%.1f parts+ %d/6 neighb %3.0f%% luck %.2f | hidden %4d %+.3fR vs %+.3f'%(k,nm,o['N'],100*o['base'][1],o['base'][3],NS[i],MS[j],LM[l],n,n/o['mo'],*[100*o['W'][x][p]/n for x in range(3)],o['R'][p]/n,t[p],(bk>0).sum(),100*(lift>0).mean(),o['luck'],hn,hs/max(hn,1),o['base'][3]))
