# pineparse.py - a parser for the part of Pine v6 our strategies use -> a small tree (tuples)
import re
TOK=re.compile(r'''(?P<ws>[ \t]+)|(?P<num>\d+\.\d*(?:[eE][+-]?\d+)?|\.\d+|\d+(?:[eE][+-]?\d+)?)|(?P<str>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(?P<col>\#[0-9a-fA-F]{6,8})|(?P<id>[A-Za-z_]\w*)|(?P<op>=>|:=|==|!=|<=|>=|\+=|-=|\*=|/=|%=|[-+*/%<>=?:.,()\[\]])''',re.X)
def strip_c(l):
    q=None;i=0
    while i<len(l):
        c=l[i]
        if q:
            if c=='\\': i+=1
            elif c==q: q=None
        elif c in '"\'': q=c
        elif l.startswith('//',i): return l[:i]
        i+=1
    return l
class Line:
    __slots__=('ind','tk','no')
def lines(text):
    out=[]; dep=0
    for no,raw in enumerate(text.split('\n'),1):
        l=strip_c(raw).rstrip()
        if not l.strip(): continue
        ind=len(l)-len(l.lstrip(' ')); tk=[];i=ind
        while i<len(l):
            m=TOK.match(l,i)
            if not m: raise SyntaxError('line %d: %r'%(no,l[i:i+20]))
            if m.lastgroup!='ws': tk.append((m.lastgroup,m.group(),no))
            i=m.end()
        if dep>0 or (ind%4 and out): out[-1].tk+=tk
        else:
            L=Line();L.ind=ind;L.tk=tk;L.no=no;out.append(L)
        dep+=sum((t[1] in'([') - (t[1] in')]') for t in tk if t[0]=='op')
    return out
TYPES={'int','float','bool','string','color','line','label','box','table','linefill','polyline','footprint'}
KW={'and','or','not','if','else','for','while','switch','to','by','in','true','false','var','varip','type','method','import','export','const','simple','series','input'}
class P:
    def __init__(s,text):
        s.L=lines(text); s.k=0; s.types=set()
        for L in s.L:
            if L.tk[0][1]=='type' and len(L.tk)==2: s.types.add(L.tk[1][1])
    def program(s): return s.block(0)
    def block(s,ind):
        out=[]
        while s.k<len(s.L) and s.L[s.k].ind>=ind:
            L=s.L[s.k]
            if L.ind!=ind: raise SyntaxError('indent line %d'%L.no)
            s.k+=1; out+=s.stmt(L.tk,ind)
        return out
    # ---- statements
    def stmt(s,tk,ind):
        # several statements on one line separated by commas
        r=[]; parts=[];d=0;a=0;g=False
        for i,t in enumerate(tk):
            if t[0]=='op':
                if t[1] in'([': d+=1
                elif t[1] in')]': d-=1
                elif t[1]=='<' and i and tk[i-1][1] in('map','matrix'): d+=1; g=True
                elif t[1]=='<' and i>2 and tk[i-1][1]=='new' and tk[i-3][1] in('map','matrix'): d+=1; g=True
                elif t[1]=='>' and g: d-=1; g=False
                elif t[1]==',' and d==0: parts.append(tk[a:i]);a=i+1
        parts.append(tk[a:])
        if len(parts)>1 and tk[0][1] not in('type',):
            for p in parts: r+=s.one(p,ind)
            return r
        return s.one(tk,ind)
    def one(s,tk,ind):
        no=tk[0][2]; w=tk[0][1]; s.t=tk; s.i=0
        if w=='type' and tk[0][0]=='id':
            nm=tk[1][1]; F=[]
            while s.k<len(s.L) and s.L[s.k].ind>ind:
                s.t=s.L[s.k].tk;s.i=0;s.k+=1
                ty=s.ptype(); fn=s.nx()[1]; df=None
                if s.pk()=='=': s.i+=1; df=s.expr()
                F.append((ty,fn,df))
            return [('type',nm,F,no)]
        if w in('if','while','for','switch') and tk[0][0]=='id': return [s.ctl(ind)]
        if w=='break': return [('break',no)]
        if w=='continue': return [('continue',no)]
        meth=False
        if w in('method','export'): s.i=1; meth=w=='method'
        # function?
        if s.isfunc(): return [s.func(meth,ind)]
        if w=='[':   # tuple declaration
            s.i=1; ns=[]
            while s.pk()!=']':
                if s.pk()!=',': ns.append(s.nx()[1])
                else: s.i+=1
            s.i+=1
            if s.pk()=='=' :
                s.i+=1; e=s.rhs(ind); return [('tdecl',ns,e,no)]
            s.t=tk;s.i=0
            return [('expr',s.expr(),no)]
        var=False
        if w in('var','varip'): var=True; s.i+=1
        sv=s.i; ty=None
        try:
            ty=s.ptype()
            if s.i>=len(s.t) or s.t[s.i][0]!='id': raise SyntaxError
            if s.i+1>=len(s.t) or s.t[s.i+1][1]!='=': raise SyntaxError
        except SyntaxError: ty=None; s.i=sv
        if s.t[s.i][0]=='id' and s.i+1<len(s.t) and s.t[s.i+1][1]=='=':
            nm=s.nx()[1]; s.i+=1; e=s.rhs(ind); return [('decl',var,ty,nm,e,no)]
        e=s.expr()
        if s.i<len(s.t) and s.pk() in(':=','+=','-=','*=','/=','%='):
            op=s.nx()[1]; r=s.rhs(ind); return [('asg',e,op,r,no)]
        s.end(); return [('expr',e,no)]
    def end(s):
        if s.i<len(s.t): raise SyntaxError('line %d: rest %r'%(s.t[s.i][2],[x[1] for x in s.t[s.i:s.i+6]]))
    def rhs(s,ind):
        if s.pk() in('if','switch','for','while'): return s.ctl(ind)
        e=s.expr(); s.end(); return e
    def isfunc(s):
        t=s.t;i=s.i
        if i+1>=len(t) or t[i][0]!='id' or t[i+1][1]!='(': return False
        d=0
        for j in range(i+1,len(t)):
            if t[j][1] in'([' and t[j][0]=='op': d+=1
            elif t[j][1] in')]' and t[j][0]=='op':
                d-=1
                if d==0: return j+1<len(t) and t[j+1][1]=='=>'
        return False
    def func(s,meth,ind):
        no=s.t[s.i][2]; nm=s.nx()[1]; s.i+=1; ps=[]
        while s.pk()!=')':
            if s.pk()==',': s.i+=1; continue
            sv=s.i; ty=None
            try:
                ty=s.ptype()
                if s.t[s.i][0]!='id': raise SyntaxError
            except SyntaxError: ty=None; s.i=sv
            pn=s.nx()[1]; df=None
            if s.pk()=='=': s.i+=1; df=s.expr()
            ps.append((ty,pn,df))
        s.i+=2
        if s.i<len(s.t):
            if s.pk() in('if','switch','for'): b=[('expr',s.ctl(ind),no)]
            else: b=[('expr',s.expr(),no)]; s.end()
        else: b=s.block(s.L[s.k].ind)
        return ('func',nm,ps,b,meth,no)
    def sub(s,ind): return s.block(s.L[s.k].ind) if s.k<len(s.L) and s.L[s.k].ind>ind else []
    def ctl(s,ind):
        no=s.t[s.i][2]; w=s.nx()[1]
        if w=='if':
            c=s.expr(); s.end(); br=[(c,s.sub(ind))]; el=None
            while s.k<len(s.L) and s.L[s.k].ind==ind and s.L[s.k].tk[0][1]=='else':
                s.t=s.L[s.k].tk; s.i=1; s.k+=1
                if s.i<len(s.t) and s.pk()=='if': s.i+=1; c=s.expr(); s.end(); br.append((c,s.sub(ind)))
                else: el=s.sub(ind); break
            return ('if',br,el,no)
        if w=='while': c=s.expr(); s.end(); return ('while',c,s.sub(ind),no)
        if w=='for':
            if s.pk()=='[':
                s.i+=1; a=s.nx()[1]; s.i+=1; b=s.nx()[1]; s.i+=2; e=s.expr(); s.end(); return ('forin',a,b,e,s.sub(ind),no)
            v=s.nx()[1]
            if s.pk()=='in': s.i+=1; e=s.expr(); s.end(); return ('forin',None,v,e,s.sub(ind),no)
            s.i+=1; a=s.expr(); s.i+=1; b=s.expr(); st=None
            if s.pk()=='by': s.i+=1; st=s.expr()
            s.end(); return ('for',v,a,b,st,s.sub(ind),no)
        if w=='switch':
            su=None
            if s.i<len(s.t): su=s.expr()
            s.end(); cs=[]; ci=s.L[s.k].ind
            while s.k<len(s.L) and s.L[s.k].ind==ci:
                L=s.L[s.k]; s.t=L.tk;s.i=0;s.k+=1
                c=None
                if s.pk()!='=>': c=s.expr()
                s.i+=1
                if s.i<len(s.t): b=[('expr',s.expr(),L.no)]
                else: b=s.sub(ci)
                cs.append((c,b))
            br=[((('bin','==',su,c) if su is not None else c),b) for c,b in cs if c is not None]; el=[b for c,b in cs if c is None]
            return ('if',br,el[0] if el else None,no)
    # ---- types
    def ptype(s):
        while s.pk() in('const','simple','series','input') and s.i+1<len(s.t) and s.t[s.i+1][0]=='id': s.i+=1
        k,v,n=s.nx()
        if k!='id': raise SyntaxError
        if v in('array','matrix','map') and s.pk()=='<':
            s.i+=1; a=[s.ptype()]
            while s.pk()==',': s.i+=1; a.append(s.ptype())
            if s.nx()[1]!='>': raise SyntaxError
            return (v,)+tuple(a)
        if v not in TYPES and v not in s.types: raise SyntaxError
        if s.pk()=='[' and s.i+1<len(s.t) and s.t[s.i+1][1]==']': s.i+=2; return ('array',v)
        return v
    # ---- expressions
    def pk(s): return s.t[s.i][1] if s.i<len(s.t) else None
    def nx(s):
        if s.i>=len(s.t): raise SyntaxError('end of line %d'%s.t[-1][2])
        r=s.t[s.i]; s.i+=1; return r
    def expr(s):
        c=s.orr()
        if s.pk()=='?':
            s.i+=1; a=s.expr()
            if s.nx()[1]!=':': raise SyntaxError('? : line %d'%s.t[0][2])
            b=s.expr(); return ('tern',c,a,b)
        return c
    def lv(s,ops,sub):
        a=sub()
        while s.i<len(s.t) and s.pk() in ops and s.t[s.i][0]!='str':
            o=s.nx()[1]; a=('bin',o,a,sub())
        return a
    def orr(s): return s.lv(('or',),s.andd)
    def andd(s): return s.lv(('and',),s.eq)
    def eq(s): return s.lv(('==','!='),s.rel)
    def rel(s): return s.lv(('<','>','<=','>='),s.add)
    def add(s): return s.lv(('+','-'),s.mul)
    def mul(s): return s.lv(('*','/','%'),s.un)
    def un(s):
        if s.pk() in('-','+','not') and s.t[s.i][0]!='str': o=s.nx()[1]; return ('un',o,s.un())
        return s.post()
    def post(s):
        k,v,n=s.nx()
        if k=='num': e=('num',float(v),not re.fullmatch(r'\d+',v))
        elif k=='str': e=('str',v[1:-1].replace('\\n','\n').replace('\\"','"').replace("\\'","'").replace('\\\\','\\'))
        elif k=='col': e=('col',v)
        elif v in('true','false'): e=('bool',v=='true')
        elif v=='na' and s.pk()!='(': e=('na',)
        elif k=='id' and v not in KW or v=='input': e=('id',v)
        elif v=='(':
            e=s.expr()
            if s.nx()[1]!=')': raise SyntaxError(') line %d'%n)
        elif v=='[':
            a=[]
            while s.pk()!=']':
                if s.pk()==',': s.i+=1
                else: a.append(s.expr())
            s.i+=1; e=('tuple',a)
        else: raise SyntaxError('line %d: %r'%(n,v))
        while s.i<len(s.t):
            p=s.pk()
            if s.t[s.i][0]!='op': break
            if p=='.': s.i+=1; e=('attr',e,s.nx()[1])
            elif p=='<' and e[0]=='attr' and e[2]=='new' and e[1][0]=='id' and e[1][1] in('array','map','matrix'):
                s.i+=1; ta=[s.ptype()]
                while s.pk()==',': s.i+=1; ta.append(s.ptype())
                s.i+=1; s.i+=1; e=('call',e,s.args(),tuple(ta),n)
            elif p=='(': s.i+=1; e=('call',e,s.args(),None,n)
            elif p=='[': s.i+=1; j=s.expr(); s.i+=1; e=('idx',e,j)
            else: break
        return e
    def args(s):
        r=[]
        while s.pk()!=')':
            if s.pk()==',': s.i+=1; continue
            kw=None
            if s.t[s.i][0]=='id' and s.i+1<len(s.t) and s.t[s.i+1][1]=='=': kw=s.nx()[1]; s.i+=1
            r.append((kw,s.expr()))
        s.i+=1; return r
def parse(text): return P(text).program()
if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:
        a=parse(open(f).read()); print(f,len(a),'top level items',sum(x[0]=='func' for x in a),'functions')
