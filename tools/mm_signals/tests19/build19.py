# v1.9 from v1.8: a running main trade stays when the new setup has the same entry, star must be in the zone, CONT off / without hours and day end
import re
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.8.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
s=s.replace('EnthraX v1.8','EnthraX v1.9')
i=s.index('bool   iCon  = input.bool(');j=s.index('int    iCoP  = input.int(')
s=s[:i]+'''bool   iCon  = input.bool(false, "CONT trades (test: the rule is not right yet)", group = G2, tooltip = "Keep this OFF for now: the rule of the CONT trade is not found yet, so these trades come at wrong places.\\n\\nWhat it does when ON: only on forex pairs (EURUSD ...) and only below 1D, a second kind of trade with a small stop. Major Low = BUY, Major High = SELL.\\n\\nIt starts when a candle closes and\\n- no main trade and no other CONT runs (a waiting main order is removed)\\n- the last CONT ended some candles before (setting below)\\n- BUY: price is in the lower half of the range, SELL: in the upper half\\n\\nEntry: open of the next candle.\\nSL: low of the candle before the entry (SELL: its high) and the stop pips from above.\\nTP: a fixed number of pips.\\nNo main order is made while it runs.")
'''+s[j:]
i=s.index('string iCo1  = input.session(');j=s.index('string G3 = ')
s=s[:i]+'''bool   iKeT  = input.bool(true, "Main trade: a running trade stays when the new setup has the same entry price", group = G2, tooltip = "Example gold 1h: BUY 3550 with SL 3537.442 runs. Price makes a new Major Low at 3530.705 and a new BUY setup comes, also at 3550.\\n\\nON = the running trade stays, SL 3537.442.\\nOFF = the running trade ends and the new setup takes its place, SL 3530.702.\\n\\nA new setup of the same side with another entry price takes the place of the running trade in both cases, when its star is beyond the star of that trade.")
bool   iZon  = input.bool(true, "Main trade: the star must be inside the BUY / SELL zone", group = G2, tooltip = "BUY zone = the lowest 12.5% of the range, SELL zone = the highest 12.5%. It is checked on the candle of the star.\\n\\nExample Bitcoin: range 47640 to 49005, star (Major High) at 48826 = 86.9%. The SELL zone starts at 87.5%, so this star makes no main trade.\\nON = no main trade from such a star. OFF = every star can make one.\\n\\nOnly for the entry line 'Round number'. Stars and arrows stay the same.")

'''+s[j:]
i=s.index('f_in(string x, int m) =>');j=s.index('\n\n',i)
print('REMOVED:',s[i:j]);s=s[:i]+s[j+2:]
r('// is the minute m of the day inside hours like "1900-0500"? The same start and end = the whole day\n','')
r('is armed and its star is further out than the star of the trade.\\nExample','is armed, its star is further out than the star of the trade and its entry price is another one (settings below).\\nExample')
r('One order for each setup. While','One order for each setup. A star outside the BUY / SELL zone makes no setup (setting below). While')
r('var bool       swA = false                       // the newest Major swing was armed\n','var bool       swA = false                       // the newest Major swing was armed\nvar bool       swZ = true                        // its star is inside its zone of the range\n')
r('''    if eJ > 0
        swA := false
''','''    if eJ > 0
        swA := false
        swZ := not iZon or not (sB * (zJ.p - (sB == 1 ? wL : wH)) > (wH - wL) * 0.125 + syminfo.mintick * 0.001)
''')
r('    if sB != 0 and not swA and zJ.b < bar_index\n','    if sB != 0 and not swA and swZ and zJ.b < bar_index\n')
i=s.index('    if iCoD and nwDay and not na(mt)\n');j=s.index('    if not na(mt)\n        bool sH');s=s[:i]+s[j:]
r('sB * (zJ.p - mt.sp) < 0 and not mt.co and iEnt == "Round number"','sB * (zJ.p - mt.sp) < 0 and not mt.co and iEnt == "Round number" and not (iKeT and math.abs(suN - mt.en) < syminfo.mintick * 0.5)')
r(', price in its half of the range, the next candle opens inside the hours',', price in its half of the range')
r('        int mNy = hour(time_close, "America/New_York") * 60 + minute(time_close, "America/New_York")\n','')
r('syminfo.mintick * 0.001 and (f_in(iCo1, mNy) or f_in(iCo2, mNy))','syminfo.mintick * 0.001')
r('''        if iCoD and nwDay and mt.co and mt.t < time
            sN := 9                                                     // the trading day of this CONT is over
''','')
open(R+'Major_Minor_Signals_by_EnthraX_v1.9.txt','w',encoding='utf-8').write(s)
print(s.count('\n'),'lines',s.count('= input.'),'inputs','left',[x for x in('iCo1','iCo2','iCoD','f_in(','1.8') if x in s])
