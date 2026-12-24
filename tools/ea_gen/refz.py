import subprocess,glob,os,sys,pickle; from cmpe import rd
W,N=map(int,sys.argv[1:3])
def one(f):
    b=os.path.basename(f)[:-4]; cs=pickle.load(open('datf/%s.pkl'%b,'rb'))['cs']; n={60:(60000,20000),300:(200000,60000),900:(420000,120000),3600:(700000,300000),14400:(1300000,600000),86400:(2030000,900000)}[cs]
    r=subprocess.run(['./easim_wz','m1v.bin','ew/%s.set'%b,'ew/%s.z'%b,'cs=%d'%cs,'from=%d'%(2037534-n[0]),'start=%d'%n[1],'ref=1'],capture_output=True,text=True)
    A,B=set(rd('ew/%s.z'%b)),set(rd('ew/%s.e'%b)); return b,len(A),len(B),len(A&B),sorted((x for x in A^B),key=str)[:4]
F=sorted(glob.glob('datf/s*.set'))[W::N]; R=[one(f) for f in F]
print('runs',len(R),'identical',sum(r[1]==r[2]==r[3] for r in R),'trades',sum(r[1] for r in R),'EA',sum(r[2] for r in R),'same',sum(r[3] for r in R))
for r in R:
    if not r[1]==r[2]==r[3]: print(r)
