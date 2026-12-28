from all import *; from eng import run
j=at('2026-12-23T20:45'); l[j]=max(l[j],3567.94)
P,last,A=run(h,l,c,100)
i0=at('2026-11-16T04:30')
print('removed arrows since 16 Nov: signal, side, bars alive, body $')
for s,i,e,x in A:
    if i>=i0 and x>0: print(str(t[i])[5:16],'BUY' if s>0 else 'SELL','alive',x-i,'bars, body',round(abs(o[i]-c[i]),2))
print('kept:',sum(1 for a in A if a[1]>=i0 and a[3]<0))
