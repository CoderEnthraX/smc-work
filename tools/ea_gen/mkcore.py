import sys,re
from gen import *
def inputs_cpp(t,used):
    q=lambda s:'"'+s.replace('\\','\\').replace('"','\\"')+'"'
    d=[];s=[]
    for i in t.inputs:
        n='g_'+i['n']; ty=t.g[i['n']]; v=i['d']
        if n not in used: s.append('   if (k=="%s") return true;'%i['n']); continue
        d.append('   %s=%s;'%(n,q(v) if ty=='string' else str(v).lower() if ty=='bool' else repr(float(v))))
        s.append('   if (k=="%s") { %s=%s; return true; }'%(i['n'],n,'v' if ty=='string' else '(v=="True"||v=="true"||v=="1")' if ty=='bool' else 'atof(v.c_str())'))
    return 'void DefaultInputs()\n{\n%s\n}\nbool SetInput(string k,string v)\n{\n%s\n   return false;\n}\n'%('\n'.join(d),'\n'.join(s))
def build(src,out,subs=(),cut=None,pyr=20):
    t,h=hyb(open(src).read(),subs,cut); h=re.sub(r'^@\w+@$','',h,flags=re.M).replace('//@LOG ','')
    used=set(re.findall(r'\bg_\w+',h[h.index('void Part1()'):]+'\n'.join(t.fout)))
    a=h.index('class ArrD;'); b=h.index('//| RUNTIME: the orders'); c=h.index('Book bk;'); lit=lambda x:'\n'.join(l if l.lstrip().startswith(('//','#')) else STR.sub(lambda q:'S_('+q.group()+')',l) for l in x.split('\n')); c=h.index('void GcRoots()'); h=h[:c]+lit(h[c:]); h=cpp(h)
    k=h.index('void GcRoots()'); 
    hs='\n'.join('   h_%s.Push(g_%s);'%(n,n) for n in t.hist)
    extra='void FeedPre(string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c);\nvoid FeedLtf(string sy,string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c,ArrD *&e,ArrD *&v);\n'
    used|=set(re.findall(r'\\bg_\\w+',h)); i=h.index('void GcRoots()'); h=h[:i]+extra+h[i:]
    if '../v25' in src: h=h.replace('return(NormalizeDouble(MathFloor(a/b_tick+0.5)*b_tick,8))','return(MathFloor(a/b_tick+0.5)*b_tick)')   # the older reference runs used this
    open(out,'w').write('#define PYR %d\n'%pyr+h+'\n'+inputs_cpp(t,set(re.findall(r'^(?:double |bool |string )(g_\w+)=',h,re.M)))); return t
if __name__=='__main__' and sys.argv[1:]==['S']: build('of_src.txt','core_of.inc',pyr=1)
elif __name__=='__main__' and sys.argv[1:]==['O']: build('ob_src.txt','core_ob.inc',pyr=100)
elif __name__=='__main__': build('../v25/new25.txt','core.inc',FR,cut='// =====================================================================\n// DISPLAY (leg')
