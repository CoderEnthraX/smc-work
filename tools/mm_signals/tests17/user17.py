# the file's own Pine on the user's two charts (Coinbase candles up to the moment of the picture): table + lines + trade
from c17 import *
sys.path.insert(0,S_:='/tmp/claude-0/s/626716654269/scratchpad/fix17');import importlib.util as U
sp=U.spec_from_file_location('fbase',S_+'/base.py');fb=U.module_from_spec(sp)
if __name__=='__main__':
    a_=os.getcwd();sp.loader.exec_module(fb);os.chdir(a_)
    for k,src,rule,cut,cs in(('2h','1h','2h','2026-12-29 14:00',7200),('3m','1m','3min','2026-12-29 14:24',180)):
        r=fb.bars(src,rule,cut);n=5000;CS[k]=cs;d=Data(cs,r.t.as_unit('s').asi8[-n:],r.o[-n:],r.h[-n:],r.l[-n:],r.c[-n:])
        bad,env,al=test(k,d,'the user chart',sym='btc');c=env.reg.objs['table'][0].d['cells'];g=env.g
        for q in((0,1),(0,2),(0,3)):print('   ',repr(c[q]['text']),'|',repr(c[q].get('tooltip','')))
        print('    lines',[g[x].lb.d['text'] for x in('rTp','rSl','rEn') if not isna(g[x].lb.d['x'])],'alerts',[(fb.ist(r.t[-n:][i]),x[1] if isinstance(x,tuple) else x) for i,x in al if 'WAIT' in str(x) or 'MAIN' in str(x)][-6:])
