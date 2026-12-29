from c13 import *
d=C.gold(60,'2026-03-02',9000);env=make(d,{},tick=.01,vis=(d.TMl[-150],d.TMl[-1]));g=env.g;S=[]
def each(en,i):
    m=g['ml']
    if not isna(m) and m.st==4 and (not S or S[-1][0]!=m.t): S.append((m.t,i,m.d,m.en,g['mt'].d,g['mt'].en,g['mt'].st))
al=run(env,each=each);print(S)
n=S[-1][1]+1;d=C.gold(60,'2026-03-02',9000)
for a in ('Tl','TMl','Ol','Hl','Ll','Cl','TCl'):
    if hasattr(d,a): setattr(d,a,getattr(d,a)[:n])
try:
    env=make(d,{},tick=.01,vis=(d.TMl[-150],d.TMl[-1]));al=run(env)
    for q,v in sorted(env.reg.objs['table'][0].d['cells'].items()):
        if q[1] in(1,2): print(q,repr(v['text']),'|',repr(v['tooltip']))
    print([o.d['text'] for o in env.reg.objs['label'] if not o.dead and o.d['style'] in('left','right') and not isna(o.d['x'])]);print(al[-1])
except Exception as e: import traceback;traceback.print_exc()
