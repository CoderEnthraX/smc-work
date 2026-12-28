from ep import *
from side import SD
from d1 import sc,S_
def EJ(k): return {'13-14':(f'EJ_{k}:2012:2014',2013,2014),'21-22':(f'EJ_{k}:2021:2022',2021,2022)}
if __name__=='__main__':
    if sys.argv[1]=='same':   # gold: the same signals and results as my own data?
        for nm,ej,a,b in(('OLD','EJ_XAUUSD:2012:2014',2013,2014),('NEW','EJ_XAUUSD:2021:2022',2021,2021)):
            for lo in(0.,.6,1.):
                A=run2(900,S_(lo),{'x':(nm,a,b)});B_=run2(900,S_(lo),{'x':(ej,a,b)});ta=A['x']['t'];tb=B_['x']['t']
                j=[np.abs(tb-q).min()<=3600*2 for q in ta];sc(f'{nm} {a}-{b} rest {lo} my data',A);sc(f'  file from ejtrader ({100*np.mean(j):.0f}% within 2 h)',B_)
    else:
        FX=[k for k in EJS if k!='XAUUSD'];J=[('trend, no rest needed',S_(0.)),('rest 0-.6',S_(0.,.6)),('rest .6-1',S_(.6,1.)),('rest >= .6',S_(.6)),('rest >= 1',S_(1.)),('rest >= 1.25',S_(1.25)),('against the trend',gen2(900,0.,9.,side=-1,lastq=0)[0])]
        for n,f in J:
            P={}
            for k in FX:
                O=run2(900,f,EJ(k));P[k]=O;
            M={}
            for e in('13-14','21-22'): M[e]={q:np.concatenate([P[k][e][q] for k in FX]) for q in('d','t','cost','valid','stopi','hit')}
            sc('11 pairs '+n,M)
            if n in('trend, no rest needed','rest >= 1'):
                for k in FX: sc(f'     {k}',P[k])
