from verdict import *;from openpyxl import Workbook;from openpyxl.styles import Font,PatternFill,Alignment,Border,Side;from openpyxl.formatting.rule import ColorScaleRule
TF={60:'1m',180:'3m',300:'5m',900:'15m',1800:'30m',3600:'1h',7200:'2h',10800:'3h',14400:'4h'};F='Arial';H=PatternFill('solid',fgColor='1F3A5F');V={'GOOD':'B7E1C0','HELPS, STILL WEAK':'FFF2C2','MAYBE':'CFE2F7','NOT PROVEN':'EEEEEE'}
VT={'GOOD':'GOOD: passed the luck test and the hidden years, makes a profit','HELPS, STILL WEAK':'HELPS, STILL WEAK: better than without volume, but about zero or a loss in the hidden years','MAYBE':'MAYBE: better in the hidden years, but luck is possible (5 - 25%)','NOT PROVEN':'NOT PROVEN: could easily be luck, or failed in the hidden years'}
wb=Workbook();W=wb.active;W.title='Read me first'
def put(w,r,c,v,b=False,fmt=None,fill=None,col=None,wrap=False,sz=10):
    x=w.cell(r,c,v);x.font=Font(name=F,size=sz,bold=b,color=col);x.alignment=Alignment(wrap_text=wrap,vertical='top' if wrap else 'center',horizontal=None if c==1 or isinstance(v,str) and not fmt else 'center')
    if fmt:x.number_format=fmt
    if fill:x.fill=PatternFill('solid',fgColor=fill)
    return x
def head(w,r,L):
    for i,t in enumerate(L):x=put(w,r,i+1,t,True,col='FFFFFF',wrap=True);x.fill=H;x.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center')
    w.row_dimensions[r].height=46
COL=['Signal','When','Last candles','Compared with','Limit','Signals','A month','Win 1R','Win 2R','Win 3R','R a trade','R without the surge','R of all signals','Hidden years: surge','Hidden years: no surge','Chance of luck','Good parts (of 6)','Currency pairs better','Result']
NM={'all':'always','big trend with':'big daily trend agrees','New York 08-12':'New York 08:00-12:00','higher tf structure with':'higher timeframe structure agrees','big trend + New York':'big trend + New York 08:00-12:00'}
def row(w,r,x,c0=1,lab=None):
    v=verdict(x);L=[(x['k'],None),(NM[x['nm']],None),(x['n'],'0'),(x['m'],'0'),(x['l'],'0.0"x"'),(x['c'],'#,##0'),(x['mo'],'0.0'),(x['w'][0]/100,'0.0%'),(x['w'][1]/100,'0.0%'),(x['w'][2]/100,'0.0%'),(x['R'],'+0.00;-0.00;0.00'),(x['Rno'],'+0.00;-0.00;0.00'),(x['base'][3],'+0.00;-0.00;0.00'),(x['hR'],'+0.00;-0.00;0.00'),(x['hno'],'+0.00;-0.00;0.00'),(x['luck'],'0%'),(x['parts'],'0'),('%d of %d'%x['fx'] if x['fx'][1] else 'not tested','@'),(v,None)]
    if lab:L=[(lab,None)]+L
    for i,(a,f) in enumerate(L):put(w,r,i+1,a,fmt=f,fill=V[v] if i==len(L)-1 else None)
FI={s:pickle.load(open(SP+'fin%d.pk'%s,'rb')) for s in TF}
def get(s,k,nm):return next((x for x in FI[s] if x['k']==k and x['nm']==nm),None)
S=wb.create_sheet('Best per timeframe')
put(S,1,1,'Best volume surge setting for each timeframe (gold)',True,sz=14);put(S,2,1,'Part 1: early Minor arrows (BO 1), always. This is the signal with the most trades, so it is the fairest test of the surge itself.',True)
head(S,3,['Chart']+COL);r=4
for s in TF:row(S,r,get(s,'Minor BO1','all'),lab=TF[s]);r+=1
r+=1;put(S,r,1,'Part 2: the best rule without volume (later Minor arrow, BO 3 up to 30m, BO 2 from 1h, only with the big daily trend) plus the surge.',True);r+=1;head(S,r,['Chart']+COL);r+=1
for s in TF:
    x=get(s,'Minor BO3' if s<3600 else 'Minor BO2','big trend with')
    if x:row(S,r,x,lab=TF[s])
    else:put(S,r,1,TF[s]);put(S,r,2,'fewer than 150 signals: not tested')
    r+=1
r+=1;put(S,r,1,'Part 3: everything that reached GOOD or MAYBE (out of %d signal types tested). A GOOD can still be wrong: with this many tests, a few are expected by luck.'%sum(map(len,FI.values())),True);r+=1;head(S,r,['Chart']+COL);r+=1
for s in TF:
    for x in FI[s]:
        if verdict(x) in('GOOD','MAYBE'):row(S,r,x,lab=TF[s]);r+=1
def wid(w,L):
    for i,a in enumerate(L):w.column_dimensions[w.cell(1,i+1).column_letter].width=a
wid(S,[8,12,31]+[11]*16+[22]);S.freeze_panes='D4'
rn=[1,2,3,4,5,6,7,8,9,10,12,15,20,25,30,35,40,45,50];lm=[1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.,2.2,2.5,3.,3.5,4.,4.5,5.];ms=list(range(20,151,10))
for s in TF:
    O=pickle.load(open(SP+'gr%d.pk'%s,'rb'));w=wb.create_sheet(TF[s]);put(w,1,1,'%s chart: volume surge on gold'%TF[s],True,sz=14);put(w,2,1,'Best setting of each signal type. Chosen where the neighbouring settings also work, not at the single luckiest number.',True);head(w,3,COL);r=4
    for x in FI[s]:row(w,r,x);r+=1
    for k,nm in(('Minor BO1','all'),('Minor BO3' if s<3600 else 'Minor BO2','big trend with')):
        if (k,nm) not in O:continue
        o=O[k,nm];x=get(s,k,nm);j=x['m']-20;li=int(round(x['l']*10))-12
        for ttl,rows,cols,ix in(('compared with the %d candles before: rows = last candles, columns = limit'%x['m'],rn,lm,lambda a,b:(a-1,j,int(round(b*10))-12)),('limit %.1fx: rows = last candles, columns = candles compared with'%x['l'],rn,ms,lambda a,b:(a-1,b-20,li))):
            for what,fmt in(('R a trade (after costs, target 2R)','+0.00;-0.00;0.00'),('Win rate at 2R','0%'),('Number of signals','#,##0')):
                r+=2;put(w,r,1,'%s, %s. %s, %s. Empty = fewer than 30 signals'%(k,NM[nm],what,ttl),True);r+=1;head(w,r,['Last candles']+[('%.1fx'%c if cols is lm else c) for c in cols]);w.row_dimensions[r].height=18;r0=r+1
                for a in rn:
                    r+=1;put(w,r,1,a)
                    for i,b in enumerate(cols):
                        q=ix(a,b);c=o['cnt'][q]
                        if c<30 and what[0]!='N':continue
                        put(w,r,i+2,float(o['R'][q]/c if what[0]=='R' else o['W'][1][q]/c if what[0]=='W' else c),fmt=fmt)
                a_='B%d:%s%d'%(r0,w.cell(1,len(cols)+1).column_letter,r)
                if what[0]!='N':
                    mid=o['base'][3] if what[0]=='R' else o['base'][1];d=.25 if what[0]=='R' else .08
                    w.conditional_formatting.add(a_,ColorScaleRule(start_type='num',start_value=mid-d,start_color='E8998D',mid_type='num',mid_value=mid,mid_color='FFFFFF',end_type='num',end_value=mid+d,end_color='7CC08A'))
    wid(w,[14,31]+[11]*16+[22]);w.freeze_panes='A4'
T=['Volume surge test on gold','',
'WHAT WAS TESTED',
'Surge rule: average volume of the LAST n candles divided by the average volume of the m candles BEFORE them. Signal counts when this is at or above the limit.',
'n = 1 to 50 (every number), m = 20 to 150 (every number), limit = 1.2x to 5.0x (steps of 0.1) = 255,450 settings.',
'Each setting on up to 30 signal types: Minor arrows BO 1 / 2 / 3, Major arrows BO 1 / 3 and the 50% pullback signal, each one always / with the big daily trend / New York morning / with the higher timeframe structure / trend + New York. Types with fewer than 150 signals were left out.',
'Charts: 1m, 3m, 5m (May 2011 - Jun 2018 and 2021 - Oct 2026); 15m, 30m, 1h, 2h, 3h, 4h (June 2004 - Oct 2026). 15m to 4h also on 11 currency pairs (the setting found on gold).','',
'HOW TO READ THE COLUMNS',
'Win 1R / 2R / 3R = reached that target before the stop. R a trade = average result with target 2R after spread and commission (no swap). Example: +0.10R with 50 risk = +5 a trade.',
'R without the surge = the same signals when the volume was NOT above the limit.',
'Hidden years = the setting was chosen on 5 parts of the history and then used on the 6th part it had not seen. This is the most honest number.',
'Chance of luck = how often shuffled results gave an equally good best setting. Below 5% is good.',
'Good parts = in how many of the 6 parts of the history the surge signals did better than the others.',
'In the coloured tables white = the same as all signals, green = better, red = worse.','',
'RESULT WORDS']+list(VT.values())+['',
'LIMITS',
'Volume is tick volume (number of price changes) from broker data. TradingView OANDA counts are different. Two brokers compared on the same candles: 73 - 87% of the marked 15m and 1h candles were the same, 66 - 72% on 4h.',
'Volume is always higher in the London / New York hours. On 15m to 1h, when signals are compared only with signals of the same hour, most of the gain is no longer clear.',
'Many settings were tried, so the best number in any table is too good to be true. Past results do not promise future profit.']
for i,t in enumerate(T):put(W,i+1,1,t,b=(t.isupper() or i==0) and bool(t),wrap=True,sz=14 if i==0 else 10)
W.column_dimensions['A'].width=125
for w in wb:w.sheet_view.showGridLines=False;w.page_setup.orientation='landscape';w.page_setup.fitToHeight=0;w.sheet_properties.pageSetUpPr=__import__('openpyxl').worksheet.properties.PageSetupProperties(fitToPage=True)
wb.save('/home/user/smc-work/Volume_Surge_Test_Gold_All_Timeframes.xlsx')
for s in TF:
    for x in(get(s,'Minor BO1','all'),get(s,'Minor BO3' if s<3600 else 'Minor BO2','big trend with')):
        if x:print(TF[s],x['k'],x['nm'],x['n'],x['m'],x['l'],x['c'],'%.1f'%x['mo'],['%.0f'%z for z in x['w']],'%+.2f rest %+.2f base %+.2f n%d hid %+.2f/%+.2f luck %.2f'%(x['R'],x['Rno'],x['base'][3],x['N'],x['hR'],x['hno'],x['luck']),x['fx'],verdict(x))
