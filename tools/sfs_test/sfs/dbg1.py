import sys, collections
import sfsrun as S
import ofrun as O
cs=60; n=int(sys.argv[2]) if len(sys.argv)>2 else 90000
n0=O.find_index(cs, sys.argv[1] if len(sys.argv)>1 else '2024-01-02')
env,d,br=S.make(cs,n0,n,{})
g=env.g
cnt=collections.Counter()
first=[]
def hook(env,i,fills):
    pass
# wrap f_evLog after the first bar defines it
orig={}
def run():
    for i in range(n):
        if i>0: br.bar(i,d.Ol[i],d.Hl[i],d.Ll[i],d.Cl[i])
        br.calls=[]
        env.step(i,n)
        if i==0:
            o=g['f_evLog']
            def w(e,dd,kind,sg,o=o):
                cnt[(e.k,dd,kind,bool(sg))]+=1
                if len(first)<10 and e.k>=4: first.append((i,e.k,dd,kind,sg,e.t))
                return o(e,dd,kind,sg)
            g['f_evLog']=w
run()
for k in sorted(cnt): print(k,cnt[k])
print(first)
print('R on',g['R'].on,'W on',g['W'].on,'armed',g['W'].armed,'HTR',list(g['HTR']))
for k in range(6):
    e=g['EN'][k]; print(k,'tr',e.tr,'ev',e.ev,'cl',None if S.isna(e.cl) else e.cl.price,'fl',None if S.isna(e.fl) else e.fl.price,'pend',e.pend)
