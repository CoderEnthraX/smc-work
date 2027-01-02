"""Excel result file"""
import warnings;warnings.filterwarnings('ignore')
from rep import *;from pool import GN,SE;from exam import PR;from fin import both,strong;from openpyxl import Workbook;from openpyxl.styles import Font,PatternFill,Alignment;from openpyxl.utils import get_column_letter as L_
SEC=[60,180,300,900,1800,3600,7200,10800,14400];NM=dict(zip(SEC,['1m','3m','5m','15m','30m','1h','2h','3h','4h']))
GT={'BO1':'All early arrows (original BO 1)','BO1 + big trend':'Early arrows, only with the big trend','Best BO':'Best BO (v3.0 setting 6)','Best BO + big trend':'Best BO + big trend (v3.0 settings 6 + 7)'}
F=lambda **k:Font(name='Arial',size=k.pop('size',10),**k);HD=PatternFill('solid',fgColor='1F3864');SB=PatternFill('solid',fgColor='D9E1F2');GR=PatternFill('solid',fgColor='C6EFCE');YL=PatternFill('solid',fgColor='FFF2CC')
wb=Workbook();ws=wb.active;ws.title='Read first'
def put(w,r,v,bold=False,fill=None,fmt=None,head=False):
    for j,x in enumerate(v,1):
        x=x.item() if hasattr(x,'item') else x;c=w.cell(r,j,None if isinstance(x,float) and x!=x else x);c.font=F(bold=bold or head,color='FFFFFF' if head else '000000')
        if head:c.fill=HD;c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center')
        elif fill:c.fill=fill
        if fmt and j<=len(fmt) and fmt[j-1]:c.number_format=fmt[j-1]
def widths(w,z):
    for j,x in enumerate(z,1):w.column_dimensions[L_(j)].width=x
SPX=['small candles, colour','small candles, close','chart candle, close'];R_='+0.00;-0.00;0.00';P_='0%'
# one setting for all charts
w1=wb.create_sheet('One setting, all charts');H=['Way','Version','Buy / sell split from','n (last candles)','m (candles before)','Limit','Gold 5m-4h 2011-18 + 2021-26: marked (R)','the rest (R)','Gold 15m-4h OTHER years (2004-11, 2018-20), not used for the choice: marked (R)','the rest (R)','Marked: reached 2R','Rest: reached 2R','Signals marked','Pairs: marked (R)','Pairs: rest (R)','Pairs better (of 11)','Verdict']
widths(w1,[52,26,22,9,9,8,13,10,16,10,10,10,10,10,10,10,24]);put(w1,1,['R = average result of the targets 0.5R, 1R, 1.5R and 2R after spread + commission. The setting was chosen on the first gold data only; the other years and the 11 currency pairs are the real test.'],True);r=3;D={s:load(s) for s in SE}
for z,gn in enumerate(GN):
    O=pickle.load(open(P+'pool%d.pk'%z,'rb'));E=pickle.load(open(P+'ex%d.pk'%z,'rb'));put(w1,r,[GT[gn]]+['']*16,True,SB);r+=1;put(w1,r,H,head=True);w1.row_dimensions[r].height=92;r+=1
    for k in sorted(O):
        _,sp,w,p,_=O[k]['B'];x=np.zeros(4)
        for s in SE:f,o=D[s];g=groups(f,s)[gn];q=sel(k,sp,w,p,g,o);a=g.a.values;x+=[a[q].sum(),q.sum(),a[~q].sum(),(~q).sum()]
        ag=lambda it:np.sum([E[k][i] for i in it],0);G=ag([('XK',s) for s in SE[1:]]);C=ag([(y,s) for y in PR for s in SE[1:]]);d=sum((lambda v:v[0]/max(v[1],1)>v[2]/max(v[3],1))(ag([(y,s) for s in SE[1:]])) for y in PR)
        m1,r1,m2,r2,m3,r3=x[0]/x[1],x[2]/x[3],G[0]/G[1],G[2]/G[3],C[0]/C[1],C[2]/C[3];t=(m2-r2)/np.sqrt(G[6]/(G[1]+G[3]))/np.sqrt(1/G[1]+1/G[3]);v='helps on new data too' if m1>r1 and t>2 and m3>r3 and d>=8 else 'failed on new data' if m1>r1 and m2<r2 else 'not proven'
        put(w1,r,[M[k][0],M[k][1][w],'total only' if k==19 else SPX[sp],int(NS[p[0]]),int(MS[p[1]]) if k not in(13,17) else '-',float(M[k][2][p[2]]),m1,r1,m2,r2,G[4]/G[1],G[5]/G[3],int(G[1]),m3,r3,d,v],fill=GR if v[0]=='h' else None,fmt=['']*6+[R_]*4+[P_,P_,'#,##0',R_,R_]);r+=1
    r+=1
w1.freeze_panes='B2'
# practical comparison
w2=wb.create_sheet('Compare arrows');widths(w2,[9,58,10,11,10,10,10,10,11,11]);put(w2,1,['Strong arrow candle = volume at or above the average of the 15 candles before AND close in the outer 1/6 of the candle on our side (own share at least 5 x the other side). 15m - 4h = 2004 - Oct 2026, 1m - 5m = 2011-18 + 2021-26.'],True);put(w2,3,['Chart','Arrows','Signals','A month','Reached 0.5R','1R','1.5R','2R','Result at 1R','Result at 2R'],head=True);r=4
for s in SEC:
    L=[];mo=0
    for f,o in both(s):f=f.copy();f['st']=strong(f,o);L.append(f);mo+=len(np.unique(f.t//2629800))
    f=pd.concat(L);A=f[f.k==1];T=A[A.big==1];TB=f[(f.k==best(s))&(f.big==1)]
    for n,g in(('All early arrows',A),('Early arrows + big trend',T),('Early arrows + big trend + strong arrow candle',T[T.st]),('Best BO + big trend (v3.0 settings 6 + 7)',TB),('Best BO + big trend + strong arrow candle',TB[TB.st])):put(w2,r,[NM[s],n,len(g),len(g)/mo]+[g[x].mean() for x in('w1','w2','w3','w4')]+[g.r1.mean(),g.r3.mean()],fill=YL if 'strong' in n and n[0]=='E' else SB if 'v3.0' in n and 'strong' not in n else None,fmt=['','','#,##0','0.0']+[P_]*4+[R_]*2);r+=1
w2.freeze_panes='C4';tot=0
# per chart
for s in SEC:
    w=wb.create_sheet(NM[s]);widths(w,[52,26,22,9,9,8,9,9,8,8,8,8,10,10,10,11,11,10,10,24]);f,o=load(s);O=pickle.load(open(P+'r%d.pk'%s,'rb'));G=groups(f,s);mo=len(np.unique(f.t//2629800));r=1
    for gn,z in O.items():
        g=G[gn].sort_values('t',kind='stable');put(w,r,['%s, %s: %d arrows, reached 1R %.0f%%, 2R %.0f%%, result at 2R %+.2fR'%(NM[s],GT[gn],len(g),100*g.w2.mean(),100*g.w4.mean(),g.r3.mean())]+['']*19,True,SB);r+=1
        put(w,r,['Way','Version','Buy / sell split from','n','m','Limit','Signals','A month','0.5R','1R','1.5R','2R','Result at 2R','Average of 4 targets','The rest','Hidden years: marked','Hidden years: rest','Chance of luck (this way)','Chance of luck (best of 19)','Verdict'],head=True);w.row_dimensions[r].height=48;r+=1
        for q in z['R']:
            x=row(q,g,o);tot+=x['nset'];good=x['fam']<=.05 and x['hR']>x['hrest'];v=('GOOD' if x['hR']>0 and x['a']>0 else 'helps, still loses') if good else 'not proven'
            put(w,r,[M[x['k']][0],M[x['k']][1][x['w']],'total only' if x['k']==19 else SPX[x['sp']],x['n'],x['m'] if x['k'] not in(13,17) else '-',x['l'],x['N'],x['N']/mo]+[y/100 for y in x['W']]+[x['R2'],x['a'],x['rest'],x['hR'],x['hrest'],x['luck'],x['fam'],v],fill=GR if v=='GOOD' else YL if good else None,fmt=['']*6+['#,##0','0.0']+[P_]*4+[R_]*5+[P_]*2);r+=1
        r+=1
    w.freeze_panes='B1'
# combinations
w=wb.create_sheet('Combinations');widths(w,[150]);r=1;put(w,r,['Every single way, pair, triple and "at least k of 19" (1,179 combinations a group). Marked as: average R of 4 targets, reached 2R, (signals) / the rest. "without part" = chosen on 5 time parts, checked on the hidden 6th.'],True);r=2
for z in '0123':
    for l in open(P+'c'+z):put(w,r,[' '.join(l.rstrip().replace('=====','').split())],l.startswith('='),SB if l.startswith('=') else None);r+=1
T_=['Buy / sell volume test for the Minor arrows, gold (2 Jan 2027)','','19 ways x up to 3 buy / sell estimates x last n (1-50) x m before (10-200) x 15 limits x 4 groups of arrows x 9 charts = %s settings with enough signals'%format(tot,','),'Entry next candle open, stop behind the swing, spread + commission included, swap not included. 1R = the risk of the trade.','Own side = buy volume for a BUY arrow, sell volume for a SELL arrow. Other side = the opposite.','Gold has no real bid / ask volume here: the split is an estimate from candle colour or the place of the close.','','RESULT','1. Early arrows: your three tests (own surge, aggression, absorption) help, also on years and pairs not used for the choice. But these arrows alone stay near zero or lose.','2. "Other side dries up" looked very good on 2011-26 with Best BO + big trend, but FAILED on 2004-11 + 2018-20 and on the 11 pairs.','3. Your idea (own average up and other average down) may help the early arrows a little (better on the other gold years, only 7 of 11 pairs = not proven); best on the arrow candle alone, not on long averages.','4. On top of v3.0 settings 6 + 7 no way and no combination was confirmed on new data.','5. One lead: early arrow + big trend + strong arrow candle (sheet Compare arrows). Good on 15m and 30m, not on 1m - 5m.','','Sheets: One setting, all charts = the most honest table | Compare arrows = practical choice | 1m .. 4h = best setting of every way | Combinations']
for j,x in enumerate(T_,1):ws.cell(j,1,x).font=F(bold=j in(1,8),size=14 if j==1 else 10);ws.cell(j,1).alignment=Alignment(wrap_text=True)
ws.column_dimensions['A'].width=130
wb.save('/home/user/smc-work/Buy_Sell_Volume_Test_Minor_Arrows.xlsx');print(tot)
for z,gn in enumerate(GN):print(gn)
for row_ in w1.iter_rows(min_row=3,values_only=True):
    if row_[16] and row_[16][0] in 'hf':print(row_[16],'|',row_[0],row_[3:6],['%.2f'%q for q in row_[6:12]],'%.2f %.2f'%row_[13:15],row_[15])
for n in wb.sheetnames[3:12]:
    for q in wb[n].iter_rows(values_only=True):
        if q[-1]=='GOOD':print(n,q[0],q[3:16])
