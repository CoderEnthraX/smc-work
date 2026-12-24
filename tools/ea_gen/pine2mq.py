# pine2mq.py - Pine v6 (pineparse tree) -> MQL5 text. Pointers are written '->' (hybrid text): '.' in the .mq5, '->' in C++.
# Every Pine number is a double (NaN = na). Objects = classes from GcObj, arrays = classes ArrD / ArrB / ArrS / Arr_T.
import re,sys
from pineparse import parse
DRAW={'color','line','label','box','table','linefill','polyline','footprint'}
RES=set('''new delete this input group color string int uint long ulong short ushort char uchar double float bool datetime void class struct enum const static virtual
operator private public protected template typename switch case default do for while if else return break continue true false NULL sizeof extern export import override final
interface union dynamic_cast vector matrix complex Digits Point Bid Ask Symbol Period sin cos tan log exp pow abs ceil floor round fmod min max rand sqrt ma sum'''.split())
class E(Exception): pass
def ty(t):
    if t is None: return None
    if isinstance(t,tuple):
        if t[0]=='array': return 'arr:'+ty(t[1])
        if t[0]=='map': return 'draw'
        raise E('type %r'%(t,))
    if t in('int','float'): return 'num'
    if t in DRAW: return 'draw'
    if t in('bool','string'): return t
    return 'obj:'+t
SER={'open':'b_open','high':'b_high','low':'b_low','close':'b_close','time':'b_time','time_close':'b_tclose','bar_index':'b_index','volume':'b_vol','last_bar_index':'b_last','timenow':'b_time','hl2':'((b_high+b_low)/2.0)','hlc3':'((b_high+b_low+b_close)/3.0)'}
class T:
    def __init__(s,text,inputs_const=()):
        s.tree=parse(text); s.udt={}; s.funcs={}; s.g={}; s.gn={}; s.inputs=[]; s.out=[]; s.fout=[]; s.arrs=set(['num','bool','string']); s.hist={}; s.shapes={}; s.pick=set()
        s.ntmp=0; s.tas=[]; s.lazy=0; s.pre=None; s.fn=None; s.nngl=None; s.pn={}; s.hs=0; s.glob_decl=[]; s.taunk=set()
        for x in s.tree:
            if x[0]=='type': s.udt[x[1]]=[(ty(t),f,d) for t,f,d in x[2]]
        for F in s.udt.values():
            for t,f,d in F: s.need(t)
    def need(s,t):
        if t and t.startswith('arr:'): s.arrs.add(t[4:])
    def ct(s,t):
        if t=='num': return 'double '
        if t in('bool','string'): return t+' '
        if t.startswith('obj:'): return t[4:]+' *'
        if t.startswith('arr:'): s.need(t); return s.an(t[4:])+' *'
        if t=='map': return 'MapSS *'
        raise E('ctype '+str(t))
    def an(s,t): return {'num':'ArrD','bool':'ArrB','string':'ArrS'}.get(t) or 'Arr_'+t[4:]
    def nul(s,t): return {'num':'NA','bool':'false','string':'""'}.get(t,'NULL')
    # ---- which numbers can never be na (name -> bool) for one function / the main body
    def nnscan(s,body,params,outer):
        A={}
        def w(b):
            for x in b:
                k=x[0]
                if k=='decl': A.setdefault(x[3],[]).append(x[4])
                elif k=='tdecl':
                    for n in x[1]: A.setdefault(n,[]).append(None)
                elif k=='asg' and x[1][0]=='id': A.setdefault(x[1][1],[]).append(x[3] if x[2]==':=' else ('bin',x[2][0],x[1],x[3]))
                if k in('decl','asg'):
                    e=x[4] if k=='decl' else x[3]
                    if isinstance(e,tuple) and e and e[0] in('if','for','while','forin'): A[x[3] if k=='decl' else x[1][1]].append(None); w([e])
                if k=='expr' and x[1][0] in('if','for','while','forin'): w([x[1]])
                if k=='if':
                    for c,bb in x[1]: w(bb)
                    if x[2]: w(x[2])
                elif k=='while': w(x[2])
                elif k=='for': A.setdefault(x[1],[]).append(('num',0,0)); w(x[5])
                elif k=='forin':
                    A.setdefault(x[2],[]).append(None)
                    if x[1]: A.setdefault(x[1],[]).append(('num',0,0))
                    w(x[4])
        w(body); nn={n:True for n in A}
        for p in params: nn[p]=False
        ch=True
        while ch:
            ch=False
            for n,L in A.items():
                if nn[n] and not all(e is not None and s.nn(e,nn,outer) for e in L): nn[n]=False; ch=True
        return nn
    def nn(s,e,nn=None,outer=None):
        if nn is None: nn,outer=s.nnl,s.nngl
        k=e[0]
        if k=='num': return True
        if k=='id':
            n=e[1]
            if n in nn: return nn[n]
            if n in SER: return n!='volume'
            return bool(outer and outer.get(n))
        if k=='un': return e[1]!='not' and s.nn(e[2],nn,outer)
        if k=='bin': return e[1] in '+-*' and s.nn(e[2],nn,outer) and s.nn(e[3],nn,outer) or (e[1] in'/%' and s.nn(e[2],nn,outer) and e[3][0]=='num' and e[3][1]!=0)
        if k=='tern': return s.nn(e[2],nn,outer) and s.nn(e[3],nn,outer)
        if k=='call':
            f=e[1]
            if f[0]=='attr':
                if f[2]=='size': return True
                if f[1]==('id','math') and f[2] in('max','min','abs','floor','ceil','round'): return all(s.nn(a,nn,outer) for _,a in e[2])
                if f[2] in('indexof','lastindexof'): return True
            if f==('id','int'): return s.nn(e[2][0][1],nn,outer)
        if k=='attr' and e[1]==('id','strategy') and e[2] in('opentrades','closedtrades','position_size','initial_capital','netprofit','equity'): return True
        return False
    # ---- names
    def look(s,n):
        for sc in reversed(s.sc):
            if n in sc: return sc[n]
        if n in s.g: return ('g_'+n,s.g[n])
        return None
    def loc(s,n,t):
        c=n if n not in RES and n not in s.used and not n.startswith('g_') and n not in s.macro else n+'_'
        i=2
        while c in s.used or c in RES: c='%s_%d'%(n,i); i+=1
        s.used.add(c); s.sc[-1][n]=(c,t); return c
    macro={'LT','GT','LE','GE','EQ','NQ','NA','Mx','Mn','TrI','Nz','TS','bk'}
    def tmp(s,p='h'): s.ntmp+=1; return '%s_%d'%(p,s.ntmp)
    def hoist(s,l):
        if s.pre is None: raise E('cannot hoist here')
        s.pre.append(l)
    # ---- types of expressions
    def et(s,e):
        k=e[0]
        if k=='num': return 'num'
        if k=='str': return 'string'
        if k=='bool': return 'bool'
        if k=='col': return 'draw'
        if k=='na': return None
        if k=='tuple': return ('tuple',[s.et(x) for x in e[1]])
        if k=='id':
            r=s.look(e[1])
            if r: return r[1]
            if e[1] in SER: return 'num'
            raise E('unknown name '+e[1])
        if k=='un': return 'bool' if e[1]=='not' else 'num'
        if k=='bin':
            if e[1] in('and','or','==','!=','<','>','<=','>='): return 'bool'
            if e[1]=='+' and 'string' in(s.et(e[2]),s.et(e[3])): return 'string'
            return 'num'
        if k=='tern': return s.et(e[2]) or s.et(e[3])
        if k=='idx': return s.et(e[1])
        if k=='attr':
            b=e[1]
            if b[0]=='id' and not s.look(b[1]):
                n=b[1]+'.'+e[2]
                if b[1] in('color','line','label','box','table','size','position','text','xloc','extend','font','shape','location','yloc','display','plot','barmerge'): return 'draw'
                if n in s.NS: return s.NS[n][0]
                if b[1]=='dayofweek': return 'num'
                raise E('attr '+n)
            if b[0]=='attr' and b[1]==('id','line'): return 'draw'
            t=s.et(b)
            if t=='draw': return 'draw'
            if not t or not t.startswith('obj:'): raise E('field of %r (%r)'%(e,t))
            for ft,fn,_ in s.udt[t[4:]]:
                if fn==e[2]: return ft
            raise E('field %s.%s'%(t,e[2]))
        if k=='call': return s.callt(e)
        raise E('et %r'%(e,))
    NS={'barstate.isfirst':('bool','(b_index==0)'),'barstate.isconfirmed':('bool','true'),'barstate.islast':('bool','(b_index==b_last)'),'syminfo.mintick':('num','b_tick'),'syminfo.ticker':('string','b_sym'),'syminfo.tickerid':('string','b_sym'),'syminfo.type':('string','b_symtype'),'syminfo.volumetype':('string','"tick"'),
        'session.islastbar':('bool','SesLast()'),'session.isfirstbar':('bool','SesFirst()'),'timeframe.period':('string','b_per'),'timeframe.isintraday':('bool','(b_csec<86400.0)'),
        'strategy.long':('num','1.0'),'strategy.short':('num','-1.0'),'strategy.opentrades':('num','bk.NOpen()'),'strategy.closedtrades':('num','bk.NClosed()'),'strategy.position_size':('num','bk.Pos()'),
        'strategy.netprofit':('num','bk.net'),'strategy.initial_capital':('num','bk.cap'),'strategy.equity':('num','bk.Equity()'),'order.ascending':('num','1.0'),'order.descending':('num','-1.0'),'format.mintick':('string','"mintick"'),
        'math.pi':('num','3.141592653589793'),'syminfo.pointvalue':('num','b_fx'),'syminfo.currency':('string','b_cur'),'syminfo.timezone':('string','"America/New_York"')}
    AM={'size':'num','indexof':'num','lastindexof':'num','includes':'bool','get':0,'first':0,'last':0,'pop':0,'shift':0,'remove':0,'max':0,'min':0,'sum':'num','avg':'num','slice':1,'copy':1,'concat':1,'push':'void','set':'void','unshift':'void','insert':'void','clear':'void','fill':'void','sort':'void','sort_indices':'arr:num','reverse':'void'}
    def callt(s,e):
        f=e[1]
        if f[0]=='id':
            n=f[1]
            if n in s.funcs: return s.funcs[n]['rt']
            if n in('na',): return 'bool'
            if n in('nz','fixnan'): return s.et(e[2][0][1])
            if n in('int','float','time','time_close','hour','minute','second','dayofweek','dayofmonth','month','year','timestamp','weekofyear','x_time'): return 'num'
            if n=='bool': return 'bool'
            if n=='string': return 'string'
            if n in('max_bars_back','alert','alertcondition','plot','plotshape','bgcolor','barcolor','hline','fill'): return 'draw'
            raise E('function '+n)
        b,m=f[1],f[2]
        if b[0]=='id' and not s.look(b[1]):
            q=b[1]
            if q in s.udt: return 'draw' if q in DRAW else 'obj:'+q
            if q in('line','label','box','table','color','linefill'): return 'draw'
            if q=='math': return 'num'
            if q=='ta': return 'num'if m not in('crossover','crossunder','change_') else 'bool'
            if q=='str':
                if m in('contains','startswith','endswith'): return 'bool'
                if m in('length','tonumber','pos'): return 'num'
                if m=='split': return 'arr:string'
                return 'string'
            if q=='array':
                if m=='new': t='arr:'+ty(e[3][0]); s.need(t); return t
                if m.startswith('new_'): t='arr:'+ty(m[4:]); s.need(t); return t
                if m=='from': t='arr:'+(s.et(e[2][0][1]) or 'num'); s.need(t); return t
                return s.amt(s.et(e[2][0][1]),m)
            if q=='map': return 'draw'
            if q=='timeframe': return 'num' if m in('in_seconds',) else 'bool'
            if q=='strategy': return 'void'
            if q=='runtime': return 'void'
            if q=='input': return 'input'
            raise E('call %s.%s'%(q,m))
        if b[0]=='attr' and b[1]==('id','strategy'):
            return 'string' if m in('entry_id','exit_id','entry_comment','exit_comment') else 'num'
        t=s.et(b)
        if t=='draw': return 'draw'
        if t and t.startswith('arr:'): return s.amt(t,m)
        if t=='map': return {'get':'string','contains':'bool'}.get(m,'void')
        if t and t.startswith('obj:'): return s.funcs['m_%s_%s'%(t[4:],m)]['rt']
        raise E('method %s of %r'%(m,t))
    def amt(s,t,m):
        r=s.AM[m]
        return t[4:] if r==0 else t if r==1 else r
    # ---- expressions -> text
    def tt(s,e,want=None):
        r,t=s.ex(e,want); return r
    def cond(s,e): return s.ex(e,'bool')[0]
    def cmp(s,o,a,b):
        ta,tb=s.et(a),s.et(b); t=ta or tb
        if t=='num':
            x,y=s.tt(a,'num'),s.tt(b,'num')
            if s.nn(a) and s.nn(b): return '(%s %s %s)'%(x,o,y)
            return '%s(%s,%s)'%({'<':'LT','>':'GT','<=':'LE','>=':'GE','==':'EQ','!=':'NQ'}[o],s.unp(x),s.unp(y))
        return '(%s %s %s)'%(s.tt(a,t),o,s.tt(b,t))
    @staticmethod
    def unp(x):
        if x[:1]=='(' and x[-1]==')':
            d=0
            for i,c in enumerate(x):
                if c=='(': d+=1
                elif c==')':
                    d-=1
                    if d==0: return x[1:-1] if i==len(x)-1 else x
        return x
    def const(s,e):
        """constant conditions: na(drawing) is always true"""
        if e[0]=='bool': return e[1]
        if e[0]=='un' and e[1]=='not': c=s.const(e[2]); return None if c is None else not c
        if e[0]=='call' and e[1]==('id','na') and s.et(e[2][0][1])=='draw': return True
        if e[0]=='bin' and e[1] in('and','or'):
            a,b=s.const(e[2]),s.const(e[3]); k=e[1]=='or'
            if a is k or b is k: return k
            if a is not None and b is not None: return not k
        return None
    def safe(s,e): return e[0] in('na','id') or (e[0]=='attr' and s.safe(e[1])) or (e[0]=='tern' and all(s.safe(x) for x in e[2:]))
    def ex(s,e,want=None):
        k=e[0]
        if k=='num':
            v=e[1]; r=repr(v)
            if v==int(v) and abs(v)<1e15: r='%d.0'%int(v)
            return r,'num'
        if k=='str': return '"'+e[1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"','string'
        if k=='bool': return str(e[1]).lower(),'bool'
        if k=='na': return s.nul(want or 'num'),want or 'num'
        if k=='id':
            r=s.look(e[1])
            if r:
                if r[1]=='draw': raise E('drawing value '+e[1])
                return r
            return SER[e[1]],'num'
        if k=='un':
            if e[1]=='not': return '!'+s.par(s.cond(e[2])),'bool'
            return ('-' if e[1]=='-' else '')+s.par(s.tt(e[2],'num')),'num'
        if k=='bin':
            o=e[1]
            if o in('and','or'):
                c=s.const(e)
                if c is not None: return str(c).lower(),'bool'
                ca,cb=s.const(e[2]),s.const(e[3])
                if ca is not None: return s.ex(e[3],'bool')
                if cb is not None: return s.ex(e[2],'bool')
                a=s.cond(e[2]); s.lazy+=1; b=s.cond(e[3]); s.lazy-=1
                return '(%s %s %s)'%(a,'&&' if o=='and' else '||',b),'bool'
            if o in('==','!=','<','>','<=','>='): return s.cmp(o,e[2],e[3]),'bool'
            if o=='+' and s.et(e)=='string': return '(%s + %s)'%(s.tt(e[2],'string'),s.tt(e[3],'string')),'string'
            a,b=s.tt(e[2],'num'),s.tt(e[3],'num')
            if o=='/' and not(e[3][0]=='num' and e[3][1]!=0): return 'Div(%s,%s)'%(s.unp(a),s.unp(b)),'num'
            if o=='%': return 'Mod(%s,%s)'%(s.unp(a),s.unp(b)),'num'
            return '(%s %s %s)'%(a,o,b),'num'
        if k=='tern':
            c=s.const(e[1])
            if c is not None: return s.ex(e[2] if c else e[3],want)
            t=s.et(e) or want
            if t=='draw': raise E('drawing ternary')
            if t in('num','bool','string'):
                c=s.cond(e[1]); s.lazy+=1; a,b=s.tt(e[2],t),s.tt(e[3],t); s.lazy-=1
                return '(%s ? %s : %s)'%(c,a,b),t
            if s.safe(e[2]) and s.safe(e[3]):
                c=s.cond(e[1]); s.pick.add(t); return 'Pick_%s(%s,%s,%s)'%(s.ct(t).strip(' *'),s.unp(c),s.tt(e[2],t),s.tt(e[3],t)),t
            if s.lazy: raise E('object ?: inside a lazy part %r'%(e,))
            h=s.tmp(); s.hoist('%s%s=NULL;'%(s.ct(t),h)); s.objt(e,h,t); return h,t
        if k=='idx': return s.index(e)
        if k=='attr':
            b=e[1]
            if b[0]=='id' and not s.look(b[1]):
                if b[1]=='dayofweek': return str('sunday monday tuesday wednesday thursday friday saturday'.split().index(e[2])+1)+'.0','num'
                n=b[1]+'.'+e[2]
                if n not in s.NS: raise E('name '+n)
                return s.NS[n][1],s.NS[n][0]
            t=s.et(e)
            if t=='draw': raise E('drawing field')
            return s.tt(b)+'->'+s.fld(e[2]),t
        if k=='call': return s.call(e,want)
        raise E('ex %r'%(e,))
    def fld(s,n): return n+'_' if n in RES else n
    def objt(s,e,h,t):
        if e[0]=='tern':
            c=s.cond(e[1]); s.hoist('if (%s) {'%s.unp(c)); s.objt(e[2],h,t); s.hoist('} else {'); s.objt(e[3],h,t); s.hoist('}')
        else: s.hoist('%s=%s;'%(h,s.tt(e,t)))
    def par(s,x): return x if re.fullmatch(r'[\w.]+',x) or (x[0]=='(' and s.unp(x)!=x) or re.fullmatch(r'\w+\([^()]*\)',x) else '('+x+')'
    def index(s,e):
        b,j=e[1],e[2]; n=s.tt(j,'num')
        if b[0]=='id':
            if b[1] in('open','high','low','close','time','volume') and not s.look(b[1]): s.hist['#'+b[1]]='num'; return 'HAt(h_%s,%s,%s)'%(b[1],SER[b[1]],n),'num'
            r=s.look(b[1])
            if r and b[1] in s.g and r[0]=='g_'+b[1]:
                s.hist[b[1]]=r[1]; x='HAt(h_%s,g_%s,%s)'%(b[1],b[1],n) if r[1]=='num' else 'HAtB(h_%s,g_%s,%s)'%(b[1],b[1],n)
                return x,r[1]
        if s.fn is None and b[0]=='call':
            t=s.et(b); s.hs+=1; nm='s%d'%s.hs; s.g[nm]=t; s.glob_decl.append((nm,t)); s.hist[nm]=t
            lz,s.lazy=s.lazy,0; x=s.tt(b); s.lazy=lz; s.hoist('g_%s=%s;'%(nm,x)); return 'HAt(h_%s,g_%s,%s)'%(nm,nm,n),t
        raise E('history of %r'%(b,))
    def amap(s,args,names):
        r={};p=0
        for kw,a in args:
            if kw is None: kw=names[p]; p+=1
            r[kw]=a
        return r
    def news(s,q,args):
        F=s.udt[q]; A=s.amap(args,[f for _,f,_ in F]); have=tuple(f for t,f,_ in F if f in A and t!='draw')
        ft={f:t for t,f,_ in F}; s.shapes.setdefault(q,[])
        if have not in s.shapes[q]: s.shapes[q].append(have)
        return 'New_%s_%d(%s)'%(q,s.shapes[q].index(have)+1,', '.join(s.unp(s.tt(A[f],ft[f])) for f in have)),'obj:'+q
    def ufn(s,name,first,args):
        F=s.funcs[name]; A=s.amap(args,[p for _,p,_ in F['ps']][len(first):]); o=[]
        for i,(t,p,d) in enumerate(F['ps']):
            if t in('draw','arr:draw'): continue
            if i<len(first): o.append(first[i])
            else:
                a=A.get(p,d)
                if a is None: raise E('argument %s of %s'%(p,name))
                o.append(s.unp(s.tt(a,t)))
        return o
    def call(s,e,want=None):
        f,args=e[1],e[2]
        if f[0]=='id':
            n=f[1]
            if n in s.funcs:
                rt=s.funcs[n]['rt']
                if isinstance(rt,tuple): raise E('tuple function in an expression '+n)
                return '%s(%s)'%(s.funcs[n]['cn'],', '.join(s.ufn(n,[],args))),rt
            a0=args[0][1] if args else None
            if n=='na':
                t=s.et(a0)
                if t=='draw': return 'true','bool'
                if t=='num': return 'IsNa(%s)'%s.unp(s.tt(a0)),'bool'
                if t=='string': return '(%s=="")'%s.tt(a0),'bool'
                return '(%s==NULL)'%s.tt(a0),'bool'
            if n=='nz': return 'Nz(%s,%s)'%(s.unp(s.tt(a0,'num')),s.unp(s.tt(args[1][1],'num')) if len(args)>1 else '0.0'),'num'
            if n=='int': return 'TrI(%s)'%s.unp(s.tt(a0,'num')),'num'
            if n=='float': return s.tt(a0,'num'),'num'
            if n=='bool': return s.tt(a0,'bool'),'bool'
            if n=='string': return s.tt(a0,'string'),'string'
            if n=='time':
                if len(args)==1: return 'TfOpen(%s)'%s.tt(a0),'num'
            if n=='x_time': return 'XTime(%s)'%s.tt(a0),'num'
            if n=='time_close' : return 'TfClose(%s)'%s.tt(a0),'num'
            if n in('hour','minute','second','dayofweek','dayofmonth','month','year'): return 'Cal_%s(%s,%s)'%(n,s.unp(s.tt(a0,'num')),s.tt(args[1][1]) if len(args)>1 else '"America/New_York"'),'num'
            if n=='timestamp' and s.et(a0)=='string' and len(args)>=6: return 'TStamp(%s)'%', '.join(s.unp(s.tt(a)) for _,a in args[:6]),'num'
            raise E('function '+n)
        b,m=f[1],f[2]
        if b[0]=='id' and not s.look(b[1]):
            q=b[1]
            if q in s.udt and m=='new': return s.news(q,args)
            if q=='math':
                A=[s.unp(s.tt(a,'num')) for _,a in args]; nn=all(s.nn(a) for _,a in args)
                if m in('max','min'):
                    fn=('MathMax' if m=='max' else 'MathMin') if nn else ('Mx' if m=='max' else 'Mn'); r=A[0]
                    for x in A[1:]: r='%s(%s,%s)'%(fn,r,x)
                    return r,'num'
                if m=='avg': return '((%s)/%d.0)'%(' + '.join(s.par(a) for a in A),len(A)),'num'
                fn={'abs':'MathAbs','floor':'MathFloor','ceil':'MathCeil','round':'Rnd','sqrt':'MathSqrt','round_to_mintick':'RTick','sign':'Sgn','pow':'MathPow','log':'MathLog','exp':'MathExp'}.get(m)
                if m=='sum': return s.ta('sum',args)
                if not fn: raise E('math.'+m)
                return '%s(%s)'%(fn,', '.join(A)),'num'
            if q=='ta': return s.ta(m,args)
            if q=='str':
                if m=='tostring':
                    t=s.et(args[0][1])
                    if t=='string': return s.ex(args[0][1])
                    if t=='bool': return '(%s ? "true" : "false")'%s.tt(args[0][1]),'string'
                    return ('TSf(%s,%s)'%(s.unp(s.tt(args[0][1],'num')),s.tt(args[1][1])) if len(args)>1 else 'TS(%s)'%s.unp(s.tt(args[0][1],'num'))),'string'
                fn={'length':'SLen','substring':'SSub','contains':'SHas','startswith':'SStart','upper':'SUp','lower':'SLow','trim':'STrim','tonumber':'SNum','split':'SSplit','replace_all':'SRepl','format_time':'SFmtT','pos':'SPos'}.get(m)
                if not fn: raise E('str.'+m)
                if m=='substring' and len(args)==2: h=s.tmp(); s.hoist('string %s=%s;'%(h,s.tt(args[0][1]))); return 'SSub(%s,%s,SLen(%s))'%(h,s.unp(s.tt(args[1][1])),h),'string'
                return '%s(%s)'%(fn,', '.join(s.unp(s.tt(a)) for _,a in args)),s.callt(e)
            if q=='array':
                if m=='new' or m.startswith('new_'):
                    t=s.callt(e); A=s.amap(args,['size','initial_value']); el=t[4:]
                    return 'New%s(%s,%s)'%(s.an(el),s.tt(A['size'],'num') if 'size' in A else '0',s.tt(A['initial_value'],el) if 'initial_value' in A else s.nul(el)),t
                if m=='from':
                    t=s.callt(e)
                    if s.lazy: raise E('array.from in a lazy part')
                    h=s.tmp(); s.hoist('%s%s=New%s(0,%s);'%(s.ct(t),h,s.an(t[4:]),s.nul(t[4:])))
                    for _,a in args: s.hoist('%s->push(%s);'%(h,s.tt(a,t[4:])))
                    return h,t
                return s.arr(args[0][1],m,args[1:])
            if q=='map': return 'NewMapSS()','map'
            if q=='timeframe':
                if m=='in_seconds': return ('TfSecs(%s)'%s.tt(args[0][1]) if args else 'b_csec'),'num'
                if m=='change': return s.ex(('bin','!=',('call',('id','time'),args,None,0),('idx',('call',('id','time'),args,None,0),('num',1,0))))
            if q=='strategy': return s.strat(m,args)
            if q=='runtime': return 'RtErr(%s)'%s.tt(args[0][1]),'void'
            raise E('call %s.%s'%(q,m))
        if b[0]=='attr' and b[1]==('id','strategy'):
            return 'bk.%s_%s(%s)'%('O' if b[2]=='opentrades' else 'C',m,s.tt(args[0][1],'num')),s.callt(e)
        t=s.et(b)
        if t=='arr:draw' and m=='size': return '0.0','num'
        if t.startswith('arr:'): return s.arr(b,m,args)
        if t=='map': return '%s->%s(%s)'%(s.tt(b),m,', '.join(s.tt(a) for _,a in args)),s.callt(e)
        if t.startswith('obj:'):
            n='m_%s_%s'%(t[4:],m); rt=s.funcs[n]['rt']
            return '%s(%s)'%(n,', '.join(s.ufn(n,[s.tt(b)],args))),rt
        raise E('method '+m)
    def arr(s,b,m,args):
        t=s.et(b); el=t[4:]; o=s.tt(b); rt=s.amt(t,m); A=[]
        for i,(_,a) in enumerate(args):
            w='num'
            if m in('push','unshift','includes','indexof','lastindexof','fill') and i==0: w=el
            if m in('set','insert') and i==1: w=el
            if m=='concat': w=t
            A.append(s.unp(s.tt(a,w)))
        if m=='slice' and len(A)==1: A.append('%s->size()'%o)
        if m=='sort_indices' and not A: A=['1.0']
        if m=='sort' and not A: A=['1.0']
        mm={'max':'vmax','min':'vmin'}.get(m,m)
        return '%s->%s(%s)'%(o,mm,', '.join(A)),rt
    def ta(s,m,args):
        s.tas.append(m); n='ta_%s_%d'%(m,len(s.tas)); lz,s.lazy=s.lazy,0
        if s.fn is not None: raise E('ta.%s inside a function'%m)
        A=[s.unp(s.tt(a,'num')) for _,a in args]; s.lazy=lz
        v=s.tmp('v'); s.hoist('double %s=%s.Upd(%s);'%(v,n,', '.join(A))); return v,'num'
    def strat(s,m,args):
        N={'entry':['id','direction','qty','limit','stop'],'exit':['id','from_entry','qty','qty_percent','profit','limit','loss','stop'],'close':['id','comment'],'cancel':['id']}[m]
        A=s.amap(args,N); g=lambda k,d='NA':s.unp(s.tt(A[k],'num')) if k in A else d; st=lambda k:s.unp(s.tt(A[k],'string')) if k in A else '""'
        if m=='entry': return 'bk.Entry(%s,%s,%s,%s,%s)'%(st('id'),g('direction'),g('qty'),g('limit'),g('stop')),'void'
        if m=='exit': return 'bk.Exit(%s,%s,%s,%s)'%(st('id'),st('from_entry'),g('stop'),g('limit')),'void'
        if m=='close': return 'bk.Close(%s,%s)'%(st('id'),st('comment')),'void'
        return 'bk.Cancel(%s)'%st('id'),'void'
    # ---- statements -> lines
    def emit(s,l): s.out.append('   '*s.dep+l)
    def st(s,fn):
        """run fn with a place for hoisted lines before it"""
        old=s.pre; s.pre=[]; r=fn()
        for l in s.pre: s.emit(l)
        s.pre=old; return r
    def dry(s,fn):
        old,s.pre,n=s.pre,[],s.ntmp; r=fn(); r=' '.join(s.pre+[r]); s.pre=old; s.ntmp=n; return r
    def isdraw(s,e):
        try: return s.et(e)=='draw'
        except E: 
            if e[0]=='call' and e[1][0]=='attr' and s.root(e) in DRAW|{'chart'}: return True
            raise
    def root(s,e):
        while e[0] in('call','attr','idx'): e=e[1]
        return e[1] if e[0]=='id' else None
    def block(s,b,ret=False,new=True):
        if new: s.sc.append({})
        s.dep+=1
        for i,x in enumerate(b):
            try: s.stmt(x,ret and i==len(b)-1)
            except E as er:
                if not getattr(er,'ln',None): er.ln=x[-1]; er.args=('line %s: %s'%(x[-1],er.args[0]),)
                raise
        if ret and not b: s.emit('return(@RN@);')
        s.dep-=1
        if new: s.sc.pop()
    def retv(s,e):
        if e[0] in('if','for','while','forin'): return s.stmt(e,True)
        if e[0]=='tuple':
            ts=[s.et(x) for x in e[1]]; rt=s.fn['rt']
            if rt is None: s.fn['rt']=rt=('tuple',ts)
            else:
                for i,t in enumerate(ts):
                    if rt[1][i] is None: rt[1][i]=t
            def f():
                return [s.unp(s.tt(x,t)) for x,t in zip(e[1],rt[1])]
            v=s.st(f)
            for i,x in enumerate(v): s.emit('r%d_=%s;'%(i,x))
            s.emit('return;'); return
        t=s.et(e)
        if t=='draw': s.fn['rt']='draw'; return
        if t=='void': v=s.st(lambda:s.tt(e)); s.emit(v+';'); s.fn['rt']='void'; return
        if s.fn['rt'] is None: s.fn['rt']=t
        if isinstance(t,tuple):
            if s.fn['rt'][1] is not t[1]: s.fn['rt']=('tuple',list(t[1]))
            F=s.funcs[e[1][1]]; A=s.st(lambda:s.ufn(e[1][1],[],e[2])); s.emit('%s(%s);'%(F['cn'],', '.join(A+['r%d_'%i for i in range(len(t[1]))]))); s.emit('return;'); return
        v=s.st(lambda:s.unp(s.tt(e,s.fn['rt'] or 'num'))); s.emit('return(%s);'%v)
    def assign(s,target,t,x,ret):
        """target = x where x may be an if / for block"""
        if x[0]=='if':
            for i,(c,bb) in enumerate(x[1]):
                c=s.st(lambda:s.unp(s.cond(c))); s.emit(('if (%s) {' if i==0 else '} else if (%s) {')%c); s.blkval(bb,target,t)
            if x[2]: s.emit('} else {'); s.blkval(x[2],target,t)
            else: s.emit('} else {'); s.emit('   %s=%s;'%(target,s.nul(t)))
            s.emit('}'); return
        v=s.st(lambda:s.unp(s.tt(x,t))); s.emit('%s=%s;'%(target,v))
    def blkval(s,b,target,t):
        s.sc.append({}); s.dep+=1
        for x in b[:-1]: s.stmt(x)
        l=b[-1]
        if l[0]=='expr': s.assign(target,t,l[1],False)
        elif l[0]=='if': s.assign(target,t,l,False)
        else: raise E('block value')
        s.dep-=1; s.sc.pop()
    def btype(s,x):
        if x[0]!='if': return s.et(x)
        for b in [bb for _,bb in x[1]]+([x[2]] if x[2] else []):
            t=s.btype(b[-1][1] if b[-1][0]=='expr' else b[-1])
            if t: return t
    def stmt(s,x,ret=False):
        k=x[0]
        if k=='expr':
            e=x[1]
            if e[0] in('if','for','while','forin'): return s.stmt(e,ret)
            if ret: return s.retv(e)
            if e[0]=='call' and s.isdraw(e): return
            if e[0]=='call' and e[1][0]=='attr' and e[1][2] in('push','unshift','set') and s.et(e[2][0][1] if e[1][1]==('id','array') else e[1][1])=='arr:draw': return
            t=s.et(e)
            if isinstance(t,tuple): return s.stmt(('tdecl',['_']*len(t[1]),e,x[2]))
            if e[0] in('id','bool','num','attr'): return
            if s.ispure(s.dry(lambda:s.tt(e))): return
            v=s.st(lambda:s.tt(e)); s.emit(s.unp(v)+';'); return
        if k=='decl':
            _,var,tp,n,e,no=x; t=ty(tp)
            if e[0]=='call' and e[1][0]=='attr' and e[1][1]==('id','input') or e[0]=='call' and e[1]==('id','input'): return s.inp(n,e,no)
            bt=s.btype(e)
            t='draw' if bt=='draw' else t or bt
            if t in('draw','arr:draw'):
                if s.fn is None and s.dep<=1: s.g[n]=t
                else: s.sc[-1][n]=(n,t)
                return
            if t is None: raise E('type of '+n)
            s.need(t)
            if s.fn is None and len(s.sc)==0:
                s.g[n]=t; s.glob_decl.append((n,t))
                if var: s.emit('if (b_index==0) {'); s.dep+=1; s.assign('g_'+n,t,e,False); s.dep-=1; s.emit('}')
                else: s.assign('g_'+n,t,e,False)
                return
            if var: raise E('var inside a function: '+n)
            if e[0]=='if':
                c=s.tmp('d'); s.emit('%s%s=%s;'%(s.ct(t),c,s.nul(t))); s.assign(c,t,e,False); cn=s.loc(n,t); s.emit('%s%s=%s;'%(s.ct(t),cn,c))
            else:
                v=s.st(lambda:s.unp(s.tt(e,t))); cn=s.loc(n,t); s.emit('%s%s=%s;'%(s.ct(t),cn,v))
            if ret:
                if s.fn['rt'] is None: s.fn['rt']=t
                s.emit('return(%s);'%cn)
            return
        if k=='tdecl':
            _,ns,e,no=x
            if e[0]!='call': raise E('tuple source')
            if e[1]==('attr',('id','request'),'security_lower_tf'):
                for n in ns: s.g[n]='arr:num'; s.glob_decl.append((n,'arr:num'))
                s.emit('FeedLtf(%s, %s, %s);'%(s.tt(e[2][0][1]),s.tt(e[2][1][1]),', '.join('g_'+n for n in ns))); return
            if e[1]==('id','x_pre'):
                for n in ns: s.g[n]='arr:num'; s.glob_decl.append((n,'arr:num'))
                s.emit('FeedPre(%s, %s);'%(s.tt(e[2][0][1]),', '.join('g_'+n for n in ns))); return
            f=e[1]
            if f[0]=='id' and f[1] in s.funcs: nm,first=f[1],[]
            elif f[0]=='attr' and s.root(f)!='request': 
                t=s.et(f[1]); nm='m_%s_%s'%(t[4:],f[2]); first=[f[1]]
            else: raise E('tuple from %r'%(f,))
            F=s.funcs[nm]; A=s.st(lambda:s.ufn(nm,[s.tt(q) for q in first],e[2])); R=[]
            top=s.fn is None and len(s.sc)==0
            for n,t in zip(ns,F['rt'][1]):
                if n=='_' : c=s.tmp('u'); s.emit('%s%s=%s;'%(s.ct(t),c,s.nul(t))); R.append(c)
                elif top: s.g[n]=t; s.glob_decl.append((n,t)); s.emit('g_%s=%s;'%(n,s.nul(t))); R.append('g_'+n)
                else: c=s.loc(n,t); s.emit('%s%s=%s;'%(s.ct(t),c,s.nul(t))); R.append(c)
            s.emit('%s(%s);'%(F['cn'],', '.join(A+R))); return
        if k=='asg':
            _,tg,op,e,no=x; t=s.et(tg)
            if t in('draw','arr:draw'): return
            def f():
                l=s.tt(tg)
                return l
            l=s.st(f)
            if op==':=': s.assign(l,t,e,False)
            else:
                if op=='/=': v=s.st(lambda:s.tt(('bin','/',tg,e),t)); s.emit('%s=%s;'%(l,v))
                else: v=s.st(lambda:s.unp(s.tt(e,t))); s.emit('%s%s%s;'%(l,op,v))
            if ret:
                if s.fn['rt'] is None: s.fn['rt']=t
                s.emit('return(%s);'%l)
            return
        if k=='if':
            br=[]
            for c,b in x[1]:
                v=s.const(c)
                if v is False: continue
                br.append((None if v else c,b))
                if v: break
            el=x[2]
            if br and br[-1][0] is None: el=br.pop()[1]
            if not br:
                if el: s.emit('{'); s.block(el,ret); s.emit('}')
                elif ret: s.emit('return(@RN@);')
                return
            n=0
            for i,(c,b) in enumerate(br):
                if i==0: v=s.st(lambda:s.unp(s.cond(c))); s.emit('if (%s) {'%v)
                else:
                    old,s.pre=s.pre,[]; v=s.unp(s.cond(c)); pr=s.pre; s.pre=old
                    if pr: s.emit('} else {'); n+=1; s.dep+=1; [s.emit(l) for l in pr]; s.emit('if (%s) {'%v)
                    else: s.emit('} else if (%s) {'%v)
                s.block(b,ret)
            if el or ret: s.emit('} else {'); s.block(el or [],ret)
            s.emit('}')
            for _ in range(n): s.dep-=1; s.emit('}')
            return
        if k=='while':
            old,s.pre=s.pre,[]; c=s.unp(s.cond(x[1]))
            if s.pre: raise E('hoist in while')
            s.pre=old; s.emit('while (%s) {'%c); s.block(x[2]); s.emit('}')
        elif k=='for':
            _,v,a,b,sp,body,no=x
            if sp is not None: raise E('for by')
            A,B=s.st(lambda:(s.unp(s.tt(a,'num')),s.unp(s.tt(b,'num')))); s.sc.append({}); 
            if a[0]=='num' and b[0]=='num': i=s.loc(v,'num'); s.emit('for (double %s=%s; %s%s%s; %s%s) {'%(i,A,i,'<=' if a[1]<=b[1] else '>=',B,i,'++' if a[1]<=b[1] else '--'))
            else:
                h=s.tmp('e'); q=s.tmp('q'); w=s.tmp('w'); s.emit('double %s=%s, %s=%s, %s=(%s<=%s ? 1.0 : -1.0);'%(w,A,h,B,q,w,h)); i=s.loc(v,'num')
                s.emit('for (double %s=%s; %s>0.0 ? %s<=%s : %s>=%s; %s+=%s) {'%(i,w,q,i,h,i,h,i,q))
            s.block(body); s.emit('}'); s.sc.pop()
        elif k=='forin':
            _,iv,v,e,body,no=x; t=s.et(e)
            if t=='arr:draw': return
            a=s.st(lambda:s.tt(e)); 
            if not re.fullmatch(r'\w+',a): h=s.tmp('a'); s.emit('%s%s=%s;'%(s.ct(t),h,a)); a=h
            j=s.tmp('j'); s.emit('for (int %s=0; %s<%s->n; %s++) {'%(j,j,a,j)); s.sc.append({})
            if iv: c=s.loc(iv,'num'); s.emit('   double %s=%s;'%(c,j))
            c=s.loc(v,t[4:]); s.emit('   %s%s=%s->at(%s);'%(s.ct(t[4:]),c,a,j)); s.block(body); s.emit('}'); s.sc.pop()
        elif k in('break','continue'): s.emit(k+';'); return
        elif k=='type': return
        else: raise E('statement '+k)
        if ret: s.emit('return(@RN@);')
    def func(s,x):
        _,n,ps,b,meth,no=x; P=[(ty(t),p,d) for t,p,d in ps]
        for t,p,_ in P:
            if t is None: raise E('line %d: no type for %s'%(no,p))
        key='m_%s_%s'%(P[0][0].replace('obj:','').replace('arr:','A'),n) if meth else n
        F=dict(ps=P,rt=None,cn=key); s.fn=F; s.funcs[key]=F
        if meth and n not in s.funcs: s.funcs[n]=F
        so,s.out=s.out,[]; s.used=set(); s.sc=[{}]; s.dep=0; a=[]
        for t,p,_ in P:
            if t in('draw','arr:draw'): s.sc[0][p]=(p,t); continue
            a.append(s.ct(t)+s.loc(p,t))
        s.nnl=s.nnscan(b,[p for _,p,_ in P],s.nngl); s.block(b,True,False); body=s.out; s.out=so; rt=F['rt']
        if rt=='draw' : rt=None
        if rt is None: F['rt']='void'
        if isinstance(rt,tuple):
            rt[1][:]=[t or 'num' for t in rt[1]]; a+=[s.ct(t)+'&r%d_'%i for i,t in enumerate(rt[1])]; h='void '
        else: h='void ' if rt in(None,'void') else s.ct(rt)
        rn='' if h=='void ' else s.nul(rt)
        body=[l.replace('return(@RN@);','return;' if h=='void ' else 'return(%s);'%rn) for l in body]
        body=s.dead(body); F['pure']=s.ispure('\n'.join(body)); s.pn[key]=F['pure']
        s.fout.append('%s%s(%s)\n{\n%s\n}'%(h,key,', '.join(a),'\n'.join(body)))
        s.fn=None
    def ispure(s,x):
        if re.search(r'->\w+\s*[-+*/]?=(?!=)|\bg_\w+\s*[-+*/]?=(?!=)|->(?:push|set|pop|shift|remove|unshift|clear|concat|insert|sort|fill)\(|\bbk\.(?:Entry|Exit|Close|Cancel)|RtErr|ta_',x): return False
        return all(s.pn.get(n,True) for n in re.findall(r'\b((?:f_|m_)\w+)\(',x))
    def dead(s,L):
        """drops locals that nothing reads"""
        while True:
            tx='\n'.join(L); cnt={}
            for w in re.findall(r'(?<![>\w])[A-Za-z_]\w*\b',re.sub(r'"(?:[^"\\\\]|\\\\.)*"','""',tx)): cnt[w]=cnt.get(w,0)+1
            N=[]
            for l in L:
                m=re.match(r'\s*(?:(?:double|bool|string) |\w+ \*)(\w+)=(.*);$',l)
                if m and cnt[m.group(1)]==1:
                    if s.ispure(m.group(2)): continue
                    f=re.match(r'\s*',l).group(); N.append(f+m.group(2)+';'); continue
                N.append(l)
            if len(N)==len(L): return N
            L=N
    def inp(s,n,e,no):
        f=e[1]; kind=f[2] if f[0]=='attr' else 'auto'; A=s.amap(e[2],['defval','title']); lit=lambda q:s.lit(q)
        if kind=='color' : s.g[n]='draw'; return
        d=lit(A['defval'])
        t={'int':'int','float':'float','bool':'bool','string':'string','timeframe':'string','session':'string','text_area':'string','symbol':'string','time':'time'}[kind]
        s.inputs.append(dict(n=n,t=t,d=d,title=lit(A['title']) if 'title' in A else '',opts=[lit(o) for o in A['options'][1]] if 'options' in A else None,lo=lit(A['minval']) if 'minval' in A else None,hi=lit(A['maxval']) if 'maxval' in A else None,group=lit(A['group']) if 'group' in A else '',tip=lit(A['tooltip']) if 'tooltip' in A else '',no=no))
        s.g[n]='num' if t in('int','float','time') else 'bool' if t=='bool' else 'string'
    def lit(s,e):
        if e[0] in('num','str','bool'): return e[1]
        if e[0]=='un' and e[1]=='-': return -s.lit(e[2])
        if e[0]=='id' and e[1] in s.gstr: return s.gstr[e[1]]
        if e[0]=='bin' and e[1]=='+': return s.lit(e[2])+s.lit(e[3])
        if e[0]=='attr': return e[2]
        raise E('not a constant %r'%(e,))
    def run(s):
        s.gstr={}
        for x in s.tree:
            if x[0]=='decl' and x[4][0]=='str': s.gstr[x[3]]=x[4][1]
        main=[x for x in s.tree if x[0] not in('func','type')]
        # constant inputs are never na
        s.nnl={}; s.nngl=s.nnscan(main,[],{}); s.sc=[]; s.dep=0; s.used=set(); s.fn=None; mo=[]
        for x in s.tree:
            if x[0]=='type': continue
            if x[0]=='expr' and x[1][0]=='call' and x[1][1] in(('id','strategy'),('id','indicator')): continue
            try:
                if x[0]=='func': s.func(x); s.sc=[]; s.dep=0
                else:
                    s.out=[]; s.dep=1; s.nnl=s.nngl; s.used=s.used if 0 else getattr(s,'mused',set()); s.stmt(x); s.mused=s.used; mo.append(s.dead(s.out))
            except E as er: raise E(('line %s: '%x[-1] if not getattr(er,'ln',None) else '')+er.args[0])
        s.mst=mo; s.main=[l for q in mo for l in q]; return s
    # ---- the pieces of the file
    def pushes(s): return ''.join('   h_%s.Push(%s);\n'%(n.strip('#'),SER[n[1:]] if n[0]=='#' else 'g_'+n if s.hist[n]=='num' else '(g_%s ? 1.0 : 0.0)'%n) for n in s.hist)
    def classes(s):
        o=[]; names=list(s.udt)
        for q in ['ArrD','ArrB','ArrS']+names: o.append('class %s;'%q)
        for el in sorted(s.arrs-{'num','bool','string','draw'}): o.append('class %s;'%s.an(el))
        for q in names:
            F=[(t,f,d) for t,f,d in s.udt[q] if t not in('draw','arr:draw')]
            o.append('class %s : public GcObj\n{\npublic:'%q)
            for t,f,d in F: o.append('   %s%s;'%(s.ct(t),s.fld(f)))
            o.append('   %s()\n   {'%q)
            for t,f,d in F: o.append('      %s=%s;'%(s.fld(f),s.nul(t) if d is None else s.dflt(d,t)))
            o.append('   }\n   virtual void Mark();\n};')
        return '\n'.join(o)
    def dflt(s,d,t):
        s.sc=[];s.lazy=0;s.pre=[]; s.nnl={}; return s.tt(d,t)
    def marks(s):
        o=[]
        for q in s.udt:
            F=[(t,s.fld(f)) for t,f,d in s.udt[q] if t.startswith('obj:') or (t.startswith('arr:') and t!='arr:draw') or t=='map']
            o.append('void %s::Mark()\n{\n   mk=true;'%q)
            for t,f in F: o.append('   if (%s!=NULL && !%s->mk) %s->Mark();'%(f,f,f))
            o.append('}')
        for t in sorted(s.pick): o.append('%sPick_%s(bool c, %sa, %sb) { if (c) return(a); return(b); }'%(s.ct(t),s.ct(t).strip(' *'),s.ct(t),s.ct(t)))
        for q,L in s.shapes.items():
            ft={f:t for t,f,_ in s.udt[q]}
            for i,h in enumerate(L):
                o.append('%s *New_%s_%d(%s)\n{\n   %s *o_=new %s;\n   GcAdd(o_);'%(q,q,i+1,', '.join(s.ct(ft[f])+'p_'+f for f in h),q,q))
                for f in h: o.append('   o_->%s=p_%s;'%(s.fld(f),f))
                o.append('   return(o_);\n}')
        o.append('void GcRoots()\n{')
        for n,t in s.glob_decl:
            if t.startswith('obj:') or t.startswith('arr:') or t=='map': o.append('   if (g_%s!=NULL && !g_%s->mk) g_%s->Mark();'%(n,n,n))
        o.append('}'); return '\n'.join(o)
    def arrdefs(s,tpl):
        A,B=tpl.split('//==BODY=='); o=[]
        for el in ['num','bool','string']+sorted(s.arrs-{'num','bool','string','draw'}):
            x=A.replace('@A@',s.an(el)).replace('@T@',s.ct(el)).replace('@NA@',s.nul(el)); x=re.sub(r'//@num\n(.*?)//@end\n',r'\1' if el=='num' else '',x,flags=re.S); o.append(x)
        return '\n'.join(o)
    def arrbody(s,tpl):
        A,B=tpl.split('//==BODY=='); o=[]
        for el in ['num','bool','string']+sorted(s.arrs-{'num','bool','string','draw'}):
            x=B.replace('@A@',s.an(el)).replace('@T@',s.ct(el)).replace('@NA@',s.nul(el))
            x=re.sub(r'//@num\n(.*?)//@end\n',r'\1' if el=='num' else '',x,flags=re.S); x=re.sub(r'//@str\n(.*?)//@end\n',r'\1' if el=='string' else '',x,flags=re.S); x=re.sub(r'//@obj\n(.*?)//@end\n',r'\1' if el.startswith('obj:') else '',x,flags=re.S); o.append(x)
        return '\n'.join(o)
    def globs(s):
        o=[]
        for i in s.inputs: t=s.g[i['n']]; o.append('%sg_%s=%s;'%(s.ct(t),i['n'],s.nul(t) if t!='num' else '0.0'))
        for n,t in s.glob_decl:
            if t!='draw': o.append('%sg_%s=%s;'%(s.ct(t),n,s.nul(t) if t!='num' else '0.0'))
        for n in s.hist: o.append('Hist h_%s;'%n.strip('#'))
        for i,m in enumerate(s.tas): o.append('Ta_%s ta_%s_%d;'%(m,m,i+1))
        return '\n'.join(o)
