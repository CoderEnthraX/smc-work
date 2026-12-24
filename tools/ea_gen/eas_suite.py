# whole EA (fake MT5, the chart candle's path) against the strategy: all settings of the reference runs on their charts
import subprocess,glob,pickle,os,sys; from concurrent.futures import ThreadPoolExecutor as X
exe,extra,W,N=(sys.argv[1],sys.argv[2].split(),int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else ('','',0,1)
from cmpe import rd
D=os.environ.get('DD','dat'); REF='../v25/ref/%s.pkl' if D=='dat' else D+'/%s.pkl'
def go(f,extra=extra,exe=exe,tag=''):
    b=os.path.basename(f)[:-4]; cs=pickle.load(open(REF%b,'rb'))['cs']; n={60:(60000,20000),300:(200000,60000),900:(420000,120000),3600:(700000,300000),14400:(1300000,600000),86400:(2030000,900000)}[cs]
    s='ew/%s.set'%b; open(s,'w').write('\n'.join(l for l in open(f).read().split('\n') if l.split(' ')[0] not in('iLtN','iCbN','iSec','dStudy','dInt','dInn','dInK','dPoi','dSig','dRemN','dTrd','dStr','dLeg','dLbl','dOrd','dTbl','xWhOn')))
    a=['cs=%d'%cs,'from=%d'%(2037534-n[0]),'start=%d'%n[1]]
    r=subprocess.run([exe,'m1v.bin',s,'ew/%s.r'%b]+a+['ref=1'],capture_output=True,text=True); e=subprocess.run([exe,'m1v.bin',s,'ew/%s.e'%(b+tag)]+a+extra,capture_output=True,text=True)
    A,B=set(rd('ew/%s.r'%b)),set(rd('ew/%s.e'%(b+tag))); return b,len(A),len(B),len(A&B),(r.stderr+e.stderr).strip().replace('\n',' | ')
if __name__=='__main__':
    F=sorted(glob.glob(D+'/[ors][0-9]*.set'))[W::N]; R=list(X(2).map(go,F))
    print('runs',len(R),'identical',sum(r[1]==r[2]==r[3] for r in R),'trades',sum(r[1] for r in R),'EA',sum(r[2] for r in R),'same',sum(r[3] for r in R))
    for r in R:
        if not r[1]==r[2]==r[3]: print(r)
