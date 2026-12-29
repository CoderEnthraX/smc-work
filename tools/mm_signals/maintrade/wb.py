import pandas as pd,numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.formatting.rule import CellIsRule
from openpyxl.utils import get_column_letter as L
OUT='/home/user/smc-work/Major_Minor_Main_Trade_Test_2021-2026.xlsx'
F=lambda **k:Font(name='Arial',size=k.pop('size',10),**k)
HD=PatternFill('solid',fgColor='1F3864');SEC=PatternFill('solid',fgColor='D9E2F3');TOT=PatternFill('solid',fgColor='F2F2F2');line=Border(bottom=Side(style='thin',color='D9D9D9'))
H=['Period','Trades','Stopped before 1R','Reached 1R','Reached 2R','Reached 3R','Reached 4R','Reached 5R or more','1R %','2R %','3R %','4R %','5R %','Net R, target 1R','Net R, target 2R','Net R, target 3R','Net R, target 4R','Net R, target 5R',"Indicator's own TP hit","Net R, indicator's own TP"]
wb=Workbook();S=wb.active;S.title='Summary';tfs=['15m','30m','1h','2h','3h','4h','5m','1m'];pos={};allT=[]
def head(w,r,h):
    for j,x in enumerate(h,1):
        c=w.cell(r,j,x);c.font=F(bold=True,color='FFFFFF');c.fill=HD;c.alignment=Alignment(wrap_text=True,horizontal='center',vertical='center')
    w.row_dimensions[r].height=48
def fmt(w,r,bold=False):
    for j in range(1,21):
        c=w.cell(r,j);c.font=F(bold=bold);c.border=line
        if j>1:c.alignment=Alignment(horizontal='center')
        if 9<=j<=13:c.number_format='0%'
        if j in(14,15,16,17,18,20):c.number_format='+0.0;-0.0;0.0'
        if bold:c.fill=TOT
def pct(w,r):
    for j in range(5):w.cell(r,9+j,f'=IF($B{r}=0,"",{L(4+j)}{r}/$B{r})')
SUMC=[2,3,4,5,6,7,8,14,15,16,17,18,19,20]
for k in tfs:
    D=pd.read_pickle(k+'.pkl');D['i']=D.t.dt.tz_convert('Asia/Kolkata');D['p']=D.i.dt.strftime('%Y-%m');allT.append(D)
    w=wb.create_sheet(k+' chart');w['A1']=f'Main trade on the {k} chart, XAUUSD';w['A1'].font=F(bold=True,size=14)
    w['A2']='"Reached 2R" = price went 2 times the stop distance into profit before the stop was hit. A trade that reached 3R is also counted in 1R and 2R. Net R = after costs. Months in IST, by entry time.';w['A2'].font=F(italic=True,color='595959')
    end={'1m':'2026-10','5m':'2026-12'}.get(k,'2026-12');P=[str(x) for x in pd.period_range('2021-01',end,freq='M')];Y=sorted({p[:4] for p in P})
    a=4;yr=a+4;mr=yr+len(Y)+3
    for r,t in((a,'ALL YEARS TOGETHER'),(yr-1,'EACH YEAR'),(mr-1,'EACH MONTH')):
        for j in range(1,21):w.cell(r,j).fill=SEC
        w.cell(r,1,t).font=F(bold=True)
    w.cell(a+0,1);head(w,a+1,H);yr0=yr;mrow={}
    for i,p in enumerate(P):
        r=mr+i;mrow[p]=r;g=D[D.p==p];w.cell(r,1,pd.Period(p).strftime('%b %Y'))
        v=[len(g),int((g.r1==-1).sum())]+[int((g[f'r{j}']==1).sum()) for j in range(1,6)]
        for j,x in enumerate(v):w.cell(r,2+j,x)
        for j in range(1,6):w.cell(r,13+j,round(float(g[f'r{j}n'].sum()),2))
        w.cell(r,19,int((g.own==1).sum()));w.cell(r,20,round(float(g.ownn.sum()),2));pct(w,r);fmt(w,r)
    for i,y in enumerate(Y):
        r=yr+i;m=[mrow[p] for p in P if p[:4]==y];w.cell(r,1,int(y))
        for c in SUMC:w.cell(r,c,f'=SUM({L(c)}{m[0]}:{L(c)}{m[-1]})')
        pct(w,r);fmt(w,r,True);w.cell(r,1).alignment=Alignment(horizontal='left')
    r=a+2;w.cell(r,1,'2021 to 2026')
    for c in SUMC:w.cell(r,c,f'=SUM({L(c)}{yr}:{L(c)}{yr+len(Y)-1})')
    pct(w,r);fmt(w,r,True);pos[k]=r
    w.column_dimensions['A'].width=22
    for c in range(2,21):w.column_dimensions[L(c)].width=12
    w.freeze_panes='B6';red=Font(name='Arial',color='C00000');gr=Font(name='Arial',color='00803C')
    for rg in(f'N6:R{mr+len(P)}',f'T6:T{mr+len(P)}'):
        w.conditional_formatting.add(rg,CellIsRule(operator='lessThan',formula=['0'],font=red));w.conditional_formatting.add(rg,CellIsRule(operator='between',formula=['0.001','99999'],font=gr))
S['A1']='Major Minor Signals v1.5: main trade test on gold, January 2021 to December 2026';S['A1'].font=F(bold=True,size=14)
S['A2']='All years together, one row per chart timeframe. Open a chart sheet for each year and each month.';S['A2'].font=F(italic=True,color='595959')
h=H[:];h[0]='Chart';head(S,4,h)
for i,k in enumerate(tfs):
    r=5+i;S.cell(r,1,k)
    for c in SUMC:S.cell(r,c,f"='{k} chart'!{L(c)}{pos[k]}")
    pct(S,r);fmt(S,r)
r=13;S.cell(r,1,'Break-even before costs')
for j in range(5):S.cell(r,9+j,f'=1/(1+{j+1})')
fmt(S,r,True)
N=['How the test works',
'Every main trade of the v1.5 rules is counted: buy or sell at the round number, stop 3 pips beyond the Major swing.',
'1R = profit equal to the stop distance. Example: entry 3580, stop 3568 = 12 of risk. 1R = 3592, 2R = 3604, 5R = 3640.',
'Results are followed on 1-minute candles. If the stop and a target are in the same minute, the stop counts first. Targets in the entry minute are not counted.',
'The 1R to 5R columns ignore the indicator\'s own TP, so they show how far price really went.',
'The entries follow the indicator, which allows one main trade at a time and frees the place when its own TP or SL is hit.',
'Costs in the net R columns: real spread of the entry minute (0.20 where not known) + 0.07 per ounce commission + a swap guess (buys 4%, sells 1% a year).',
'Net R is the sum for the period with the same risk on every trade. Example: +5.0 with 50 risk per trade = +250.',
'Prices: FxPro 1-minute candles 4 Jan 2021 to 2 Oct 2026, then OANDA 5-minute and 15-minute candles. The last days (after 22 Dec 2026) were read from the chart pictures.',
'The 1m chart ends on 2 Oct 2026 and the 5m chart on 22 Dec 2026, because smaller candles are missing after that. The other charts end on 28 Dec 2026.',
'A few trades were still open at the end of the data (at most 3 per chart). They count as trades, but not as won or lost.',
'Past results do not promise future results.']
for i,x in enumerate(N):
    c=S.cell(16+i,1,x);c.font=F(bold=i==0)
S.column_dimensions['A'].width=24
for c in range(2,21):S.column_dimensions[L(c)].width=12
S.freeze_panes='B5'
w=wb.create_sheet('All trades');head(w,1,['Chart','Entry time (IST)','Side','Entry','Stop','Indicator TP','Risk (price)','Best R reached (5 = 5 or more)',"Own TP result"]);A=pd.concat(allT)
for z in A.itertuples():w.append([z.tf,z.i.tz_localize(None).to_pydatetime(),'BUY' if z.d==1 else 'SELL',round(z.en,3),round(z.sl,3),round(z.tp,3),round(z.risk,3),sum(getattr(z,f'r{j}')==1 for j in range(1,6)),{1:'TP',-1:'SL',0:'open'}[z.own]])
for c,q in zip('ABCDEFGHI',(8,19,8,11,11,13,12,16,13)):w.column_dimensions[c].width=q
for rr in w.iter_rows(min_row=2):
    for c in rr:c.font=F()
    rr[1].number_format='dd mmm yyyy hh:mm'
w.freeze_panes='A2';w.auto_filter.ref=w.dimensions
wb.save(OUT)
