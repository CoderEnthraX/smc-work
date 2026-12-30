from show import *
for n,t,d in K:
    r=agg(n);c=r.close.values;o=r.open.values;h=r.high.values;l=r.low.values;i=r.index.searchsorted(pd.Timestamp('2026-12-'+t,tz='Asia/Kolkata'))
    sl=lambda j:(c[j]-c[j-14:j].mean())*d*1e4
    w=lambda N:(c[i]-l[i-N+1:i+1].min())/(h[i-N+1:i+1].max()-l[i-N+1:i+1].min())
    print(n,t,'slope',*['%.1f'%sl(j) for j in range(i-3,i+3)],'| body %.1f'%((c[i]-o[i])*d*1e4),'sweep',(l[i]<l[i-1]) if d==1 else h[i]>h[i-1],'| place',*['%.2f'%(w(N) if d==1 else 1-w(N)) for N in(5,10,14,20,50,120)],'| close vs prev close %.1f'%((c[i]-c[i-1])*d*1e4),'entry bar body %.1f'%((c[i+1]-o[i+1])*d*1e4),'takes prev high',(h[i+1]>h[i]) if d==1 else l[i+1]<l[i])
