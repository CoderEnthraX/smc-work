import sys,re
from gen import *
q=lambda s:'"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
def num(v): 
    s=repr(float(v)); return s
class EA: grp={}; fixin=(); titles={}; fixed={}
def build(c):
    t,h=hyb(open(c.src).read(),c.subs,c.cut); 
    sec=dict(zip(*[iter(re.split(r'^@(\w+)@$',h,flags=re.M)[1:])]*2)); sec={k:v.strip('\n')+'\n' for k,v in sec.items()}
    sec['BOOK']=re.sub(r'\n *//@LOG.*','',sec['BOOK'])
    glob=sec['GLOB']; code=sec['FUNC']
    used=set(re.findall(r'\bg_\w+',code+c.hooks))
    inp=[];load=[];chk=[];enums=[];en={};grp=None;keep=[]
    gof=lambda i:c.grp.get(i['n'],i['group']); G=[]
    for i in t.inputs:
        if 'g_'+i['n'] in used and gof(i) not in G: G.append(gof(i))
    G=sorted(G,key=lambda g:int(re.match(r'(?:STRATEGY )?(\d+)\. ',g).group(1)))
    for i in sorted(t.inputs,key=lambda i:G.index(gof(i)) if gof(i) in G else 99):
        g='g_'+i['n']
        if g not in used: glob=re.sub(r'^\w+ %s=.*\n'%g,'',glob,flags=re.M); continue
        if i['n'] in c.fixed and i['n'] not in c.fixin: load.append('   %s=%s;'%(g,c.fixed[i['n']])); continue
        keep.append(i['n']); ti=c.titles.get(i['n'],i['title']).strip(); assert ti,i['n']; assert ti.isascii()
        gn=re.sub(r'^STRATEGY ','',gof(i))
        if gn!=grp: inp.append('input group "%s"'%gn); grp=gn
        ty=t.g[i['n']]; v=i['d']; nm='In_'+i['n']
        if i['opts']:
            k=tuple(i['opts'])
            if k not in en:
                E='E_'+i['n']; en[k]=E
                enums.append('enum %s\n{\n%s\n};\nstring Tx(%s v)\n{\n%s\n   return(%s);\n}'%(E,',\n'.join('   %s_%d%s // %s'%(E,j,'',o) for j,o in enumerate(k)).replace(',\n','@@'),E,'\n'.join('   if (v==%s_%d) return(%s);'%(E,j,q(o)) for j,o in enumerate(k[:-1])),q(k[-1])))
                enums[-1]=re.sub(r'(   E_\w+)( // [^@\n]*)@@',r'\1,\2\n',enums[-1])
            E=en[k]; inp.append('input %s %s=%s_%d; // %s'%(E,nm,E,k.index(v),ti)); load.append('   %s=Tx(%s);'%(g,nm)); continue
        if ty=='bool': inp.append('input bool %s=%s; // %s'%(nm,str(v).lower(),ti)); load.append('   %s=%s;'%(g,nm))
        elif ty=='string': inp.append('input string %s=%s; // %s'%(nm,q(v),ti)); load.append('   %s=%s;'%(g,nm))
        elif i['t']=='int': inp.append('input int %s=%d; // %s'%(nm,int(v),ti)); load.append('   %s=(double)%s;'%(g,nm))
        else: inp.append('input double %s=%s; // %s'%(nm,num(v),ti)); load.append('   %s=%s;'%(g,c.fixed.get(i['n'],nm)))
        lo,hi=i['lo'],i['hi']
        if ty=='num' and (lo is not None or hi is not None):
            L=[]
            if lo is not None: L.append('%s<%s'%(nm,lo if i['t']=='int' else num(lo)))
            if hi is not None: L.append('%s>%s'%(nm,hi if i['t']=='int' else num(hi)))
            r=('%g or more'%lo if hi is None else '%g or less'%hi if lo is None else '%g to %g'%(lo,hi))
            chk.append('   if (%s) return(%s);'%(' || '.join(L),q(ti.lstrip('- ')+': '+r)))
    # reset: every variable of the strategy as at the start
    rs=[]
    for l in glob.split('\n'):
        m=re.match(r'(?:double|bool|string|\w+ \*)\s*(g_\w+)=([^;]*);',l)
        if m: rs.append('   %s=%s;'%m.groups())
        elif re.match(r'(Hist|Ta_\w+) (\w+);',l): rs.append('   %s.Reset();'%re.match(r'\w+ (\w+);',l).group(1))
        if l.startswith('void ') or l.startswith('GcRoots'): break
    def chunk(nm,L): return 'void %s()\n{\n%s\n}\n'%(nm,'\n'.join(L))
    head=c.head.strip('\n')+'\n\n#property copyright "Punit"\n#property version   "%s"\n#property description "%s"\n#property description "%s"\n\n#include <Trade\\Trade.mqh>\n#define NAME "%s"\n#define PYR %d\n'%(c.ver,c.d1,c.d2,c.name,c.pyr)
    dst='enum EDst\n{\n   DST_EU, // European summer time (FxPro)\n   DST_US, // US summer time\n   DST_NONE // no summer time\n};\n'
    own='''input group "MT5. Broker, orders, chart"
input long InMagic=%d; // Magic number (another one for each chart)
input double InSrvHours=2.0; // Broker clock: hours from UTC in winter
input EDst InSrvDst=DST_EU; // Broker clock: summer time
input int InWarm=%d; // History candles to read at the start
input int InSlip=50; // Largest slippage of market orders (points)
input bool InTbl=true; // Show the table
input bool InLin=true; // Show the entry / stop / target lines
'''%(c.magic,c.warm)
    rest=['void LoadInputs()\n{\n%s\n}\nstring CheckInputs()\n{\n%s\n   return("");\n}\n'%('\n'.join(load),'\n'.join(chk)),
      'void ResetAll()\n{\n%s\n   GcSweep(true);\n   g_gcLim=20000;\n   g_ltf0=0;\n   g_prevT=0.0;\n   LoadInputs();\n}\n'%'\n'.join(rs)]
    ban=lambda s:'//+------------------------------------------------------------------+\n//| %-65s|\n//+------------------------------------------------------------------+\n'%s
    ea=open('rt_ea.mqh').read(); i=ea.index('//+---',5); j=ea.index('// the smaller candles of the candle'); 
    body=[enumsec(enums),dst,ban('SETTINGS (the same as in the TradingView strategy)')+'\n'.join(inp)+'\n'+own,sec['BASE1'],ban('STRATEGY: objects')+sec['CLS'],sec['BODY'],sec['BOOK'],ban('STRATEGY: variables')+glob,
      ban('MT5: hooks')+(c.hooks if 'double VolOf(' in c.hooks else 'double VolOf(const MqlRates &r) { return((double)r.tick_volume); }\n'+c.hooks.strip('\n')).strip('\n')+'\n',ea,ban('STRATEGY: rules (converted from the TradingView file)')+sec['FUNC'],ban('MT5: settings')+'\n'.join(rest),open('rt_main.mqh').read()]
    txt=head+'\n'+'\n'.join(body); return t,txt,keep
def enumsec(e): return '//---- choices\n'+'\n'.join(e)+'\n'
def write(c):
    t,txt,keep=build(c); mq=tomq(txt); assert mq.isascii(); open(c.out,'w').write(mq.replace('\n','\r\n'))
    # C++ for the fake MT5
    x=txt.replace('#include <Trade\\Trade.mqh>','#include "sim2.h"').replace('#property strict\n','')
    x=re.sub(r'^#property.*\n','',x,flags=re.M); x=re.sub(r'^input group.*\n','',x,flags=re.M); x=re.sub(r'^input ','',x,flags=re.M)
    x=re.sub(r'#define NAME (.*)',r'const string NAME=\1;',x)
    i=x.index('//| STRATEGY: rules'); L=x[i:].split('\n'); x=x[:i]+'\n'.join(l if l.lstrip().startswith(('//','#')) else STR.sub(lambda m:'S_('+m.group()+')',l) for l in L)
    x=cpp(x); pro=[]
    for m in re.finditer(r'^((?:[A-Za-z_]\w* ?\*?)) ?(\w+)\(([^;{}\n]*)\)(?= *\n?\{)',x,re.M):
        if m.group(1).strip() in('else','return','struct','class','enum') : continue
        pro.append((m.group(1).strip()+(' ' if not m.group(1).strip().endswith('*') else ' '))+'%s(%s);'%m.groups()[1:])
    # prototypes after the objects (the runtime parts call later ones)
    k=x.index('//| RUNTIME: the orders'); k=x.rindex('//+--',0,k); pro=[p for p in pro if '::' not in p and ' OnInit' not in p]
    late=x[k:]; vs=re.findall(r'^(?:string|int|double|bool|long|datetime|ENUM_TIMEFRAMES|ulong) +(?:g_|b_)[^(\n]*;.*$',late[late.index('//| MT5: broker clock'):late.index('bool MyDst')],re.M)
    for v in vs: late=late.replace(v+'\n','',1)
    pp=[p for p in pro if re.search(re.escape(p[:-1]).replace(r'\*\ ',r'\*\ ?')+r'\s*\{',late)]
    i=late.index('struct RCls'); sr=re.search(r'struct RCls.*?;\s*\};|struct RCls \{.*?\};',late); late=late.replace(sr.group(),'',1)
    x=x[:k]+'\n'.join(vs)+'\n'+sr.group()+'\n'+'\n'.join(pp)+'\n'+late
    sets='bool SetIn(string k,string v)\n{\n'
    for n in keep:
        ty=re.search(r'^(\w+) In_%s='%n,x,re.M).group(1)
        if ty.startswith('E_'): sets+='   if (k=="%s") { for (int i=0;i<20;i++) if (Tx((%s)i)==v) { In_%s=(%s)i; return true; } return false; }\n'%(n,ty,n,ty)
        else: sets+='   if (k=="%s") { In_%s=%s; return true; }\n'%(n,n,{'bool':'(v=="True"||v=="true"||v=="1")','string':'v','int':'atoi(v.c_str())','double':'atof(v.c_str())'}[ty])
    open(c.cpp,'w').write(x+'\n'+sets+'   return false;\n}\n'); return t
