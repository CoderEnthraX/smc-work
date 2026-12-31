# bench of v2.0 fix 2 + ta.wma, str.replace_all, f_hs for any timeframe (its own Pine, run on that timeframe's candles)
import sys;S='/tmp/claude-0/s/626716654269/scratchpad/';sys.path[:0]=[S+'opt2',S+'st31'];import b as B,numpy as np,cmp as C
def ta_wma(self,site,x,n):
    s=self.tas(site);h=self.push(s,x)
    if len(h)<n or any(B.isna(v) for v in h[-n:]):return B.NAN
    return sum(v*(k+1) for k,v in enumerate(h[-n:]))/(n*(n+1)/2)
B.Env.ta_wma=ta_wma;_i=B.Env.__init__
def init(self,*a,**k):
    _i(self,*a,**k);self.g['__ta_wma']=self.ta_wma;self.gp={};self.g['gh1']=lambda k:self.gp.get(k,B.NAN if k=='sgM' else False);self.g['str'].replace_all=lambda s,a,b:s.replace(a,b)
B.Env.__init__=init
_p=B.preprocess;B.preprocess=lambda t:_p(__import__('re').sub(r'\b(sg[MUV])\[1\]',r'gh1("\1")',t))
_st=B.Env.step
def step(self,i,n):
    _st(self,i,n);self.gp={k:self.g.get(k) for k in('sgM','sgU','sgV')}
B.Env.step=step
class HS:
    """f_hs results of a timeframe, made once with the file's own Pine and the run's settings"""
    def __init__(s,prog,d,ovr):s.p,s.d,s.o,s.c=prog,d,ovr,{}
    def __call__(s,tf,k):
        if tf not in s.c:
            hd=C.tfchart(s.d,tf);h=B.Env(s.p,hd,{**s.o,'sgOn':False,'mdSel':'Normal'},False,True);o=[]
            for i in range(s.d.tfdata(tf)['k'][-1]+1):
                h.setbar(i,10**9)
                if i==0:h.first()
                o.append(h.g['f_hs']())
            s.c[tf]=o
        return s.c[tf][k]
NEW='/home/user/smc-work/SMC_Structure_Fractal_FVG_OB_by_EnthraX_v2.1.txt';OLD=S+'opt2/new.txt'
def env(path,tag,d,ovr,live):
    p=B.Prog(path,tag);e=B.Env(p,d,ovr,live,True);e.hsf=HS(p,d,ovr);return e
