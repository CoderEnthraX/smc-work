# gen.py - strategy text -> the strategy part (hybrid text with ->), and the C++ test build of it
import re,sys
from pine2mq import T
STR=re.compile(r'"(?:[^"\\]|\\.)*"')
def outside(l,f):
    o=[];i=0
    for m in STR.finditer(l): o+=[f(l[i:m.start()]),m.group()]; i=m.end()
    o.append(f(l[i:])); return ''.join(o)
def tomq(t): return '\n'.join(outside(l,lambda x:x.replace('->','.')) for l in t.split('\n'))
def prune(fout,main):
    """only the functions the main part needs"""
    nm={re.match(r'[^\n(]*?(\w+)\(',f).group(1):f for f in fout}; use=set(); st=[main]
    while st:
        for w in set(re.findall(r'\b\w+(?=\()',st.pop())):
            if w in nm and w not in use: use.add(w); st.append(nm[w])
    return [f for n,f in nm.items() if n in use]
def strat(src,subs=(),cut=None):
    if cut: src=src[:src.index(cut)]
    for a,b in subs:
        assert a in src,a; src=src.replace(a,b)
    t=T(src).run(); main='\n'.join(t.main); fs=prune(t.fout,main)
    body='\n'.join(fs)+'\n'+main
    # dead variables: globals never read in the kept code
    used=set(re.findall(r'\b(?:g_|h_|ta_)\w+',body))
    return t,fs,main,used
def parts(t,fs,main,used,tpl):
    t.shapes={q:L for q,L in t.shapes.items()}
    cls=t.classes(); mk=t.marks()
    body='\n'.join(fs)+main
    # New_x_n / Pick_x that nobody calls
    keep=[]
    for blk in re.split(r'\n(?=\S)',mk): keep.append(blk)
    g=[l for l in t.globs().split('\n') if (re.search(r'\b((?:g_|h_|ta_)\w+)',l).group(1) in used)]
    # a global that is only an unused note is left out of the GC roots too
    drop=[n for n,_ in t.glob_decl if 'g_'+n not in used]
    for n in drop: mk=re.sub(r'\n   if \(g_%s!=NULL.*'%n,'',mk)
    return g,cls,mk
def split_main(t,n=70):
    """the main part in several functions, never inside a statement"""
    out=[];cur=[]
    for q in t.mst:
        cur+=q
        if len(cur)>=n: out.append(cur);cur=[]
    if cur: out.append(cur)
    return ['void Part%d()\n{\n%s\n}'%(i+1,'\n'.join(p)) for i,p in enumerate(out)]+['void PushHist()\n{\n@HIST@}','void StrategyBar()\n{\n'+'\n'.join('   Part%d();\n   if (g_rtErr) return;'%(i+1) for i in range(len(out)))+'\n}']
def cpp(t):
    """hybrid text -> C++"""
    t=re.sub(r'^(\s*)(\w+(?: \*)?)\s*(\w+)\[\];',r'\1MqlArr<\2> \3;',t,flags=re.M)
    return re.sub(r'\b(\w+) &(\w+)\[\]',r'MqlArr<\1> &\2',t)
FR=[('''                if not TAGM.contains(id)
                    xSer += 1
                    TAGM.put(id, xTagB + "-" + f_xB36(xSer))
                string tg = TAGM.get(id)
''',''),('''    for id in nId
        TAGM.remove(id)
''',''),('                dStN * 2','                dStN * 2')][:2]
def hyb(src,subs=(),cut=None,base='rt_base.mqh'):
    t,fs,main,used=strat(src,subs,cut); tpl=open('rt_arr.mqh').read(); g,cls,mk=parts(t,fs,main,used,tpl); b=open(base).read()
    i=b.index('//+------------------------------------------------------------------+\n//| RUNTIME: the orders'); 
    ad=t.arrdefs(tpl); nw='\n'.join('%s *New%s(double m,%sx);'%(m,m,k) for m,k in re.findall(r'^class (\w+) : public GcObj\n\{\npublic:\n   ((?:\w+ \*|\w+ ))v\[\];',ad,re.M))
    return t,'\n'.join(['@BASE1@',b[:i],open('rt_ser.mqh').read() if t.hist or t.tas else '','@CLS@',t.classes(),ad,nw,'@BODY@',t.arrbody(tpl),'@BOOK@',b[i:],'@GLOB@','\n'.join(g),mk,'@FUNC@','\n'.join(fs),'\n'.join(split_main(t)).replace('@HIST@',t.pushes())])
