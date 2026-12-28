from rules import *
L=np.log1p
def base(rest,use=('mopen','mom610','rng50'),lo=0):
    def f(c):
        b=np.ones(len(c.at),bool);s=b.copy()
        for u in use: b&=c(u)>0;s&=c(u)<0
        r=c('u_za100')>=L(rest) if rest else np.ones(len(b),bool);return b&r,s&r
    return f
if __name__=='__main__':
    part=int(sys.argv[1])
    jobs=[(r,st) for st in(('atr',2.),('atr',3.),('atr',4.),('atr',6.),('low',50,0.),('low',100,0.),('low',20,.5)) for r in(0,32,48,64,90)]
    for r,st in jobs[part::4]: show(f'month+week+12h rest {r} stop {st}',run(900,base(r),st))
