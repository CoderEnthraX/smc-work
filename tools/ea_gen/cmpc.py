# converted code (C++) against the strategy's own run: every order call per bar and every trade
import sys,pickle,glob,os,subprocess
W,N=map(int,sys.argv[1:3]); exe=sys.argv[3] if len(sys.argv)>3 else './core'; pat=sys.argv[4] if len(sys.argv)>4 else '*'
f8=lambda x:'%.8g'%x; f10=lambda x:'nan' if x is None or x!=x else '%.10g'%x
def want(r):
    o=[]
    for i,c in enumerate(r['calls']):
        for x in c:
            if x[0]=='E': o.append('%d E %s %d %s %s'%(i,x[1],x[2],f8(x[3]),f10(x[4])))
            elif x[0]=='X': o.append('%d X %s %s %s %s'%(i,x[1],x[2],f10(x[3]),f10(x[4])))
            elif x[0]=='Q': o.append('%d Q %s %s'%(i,x[1],x[2]))
            else: o.append('%d C %s'%(i,x[1]))
    for t in r['trades']: o.append('T %s %d %s %s %d %s %s %d %s'%(t[0],t[1],f8(t[2]),f10(t[3]),t[4],t[5],f10(t[6]),t[7],'%.6f'%t[8]))
    for t in r['opn']: o.append('O %s %d %s %s %d'%(t[0],t[1],f8(t[2]),f10(t[3]),t[4]))
    return o
def near(a,b):
    a,b=a.split(' '),b.split(' ')
    if len(a)!=len(b): return False
    for x,y in zip(a,b):
        if x!=y:
            try:
                if abs(float(x)-float(y))>1.1e-5: return False
            except ValueError: return False
    return True
ok=bad=0
for j,f in enumerate(sorted(glob.glob((sys.argv[5] if len(sys.argv)>5 else 'dat')+'/%s.set'%pat))):
    if j%N!=W: continue
    b=f[:-4]; r=pickle.load(open(b+'.pkl' if os.path.exists(b+'.pkl') else '../v25/ref/'+os.path.basename(b)+'.pkl','rb')); out='/tmp/claude-0/s/626716654269/scratchpad/eat/out_%d.txt'%W
    p=subprocess.run([exe,b+'.bin',f,out],capture_output=True,text=True); g=[]
    for l in open(out).read().split('\n')[:-1]:
        if l[0]=='T': x=l.split(' '); x[-1]='%.6f'%float(x[-1]); l=' '.join(x)
        g.append(l)
    if 'datf' in sys.argv: import re; g=[re.sub(r'\b([LS])\d+(x?)\b',r'\1\2',l) for l in g]
    w=want(r); w=[l[:-9]+'0.000000' if l.endswith('-0.000000') else l for l in w]
    d=next((i for i in range(max(len(g),len(w))) if i>=len(g) or i>=len(w) or not near(g[i],w[i])),None)
    if d is None and p.returncode==0: ok+=1; print('OK ',os.path.basename(b),r['nm'],len(w),len(r['trades']),p.stderr.strip()[:90])
    else: bad+=1; print('BAD',os.path.basename(b),r['nm'],r['cs'],r['n'],'line',d,'want',w[d:d+2] if d is not None else '','got',g[d:d+2] if d is not None else '',p.stderr.strip()[-200:])
print('END ok',ok,'bad',bad)
