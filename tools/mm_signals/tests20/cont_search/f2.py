import re
t=open('f1.py').read()
t=re.sub(r"NEG=\{.*?\}\n","""NEG={1:['29 13:31','29 13:32','30 01:13'],3:[],5:['29 21:50','29 21:55','29 22:00','29 22:50'],15:['30 00:45']}
""",t,flags=re.S)
i=t.index("for z in R[:14]")
t=t[:i]+"""
for z in R:
    if z[0]<=2:print(z[0],z[1:4],[N.t[i]+'/%d'%N.n[i] for i in z[4]])
print(D[['n','t','y','risk','body','clv','rng','tr/atr','rsi3','rsi14','c-ema20','low-minlow5','chg1']].round(2).to_string())
"""
open('f2x.py','w').write(t.replace("f1.pkl","f2.pkl"))
