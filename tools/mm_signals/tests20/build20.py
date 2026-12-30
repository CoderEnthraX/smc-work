# v1.10 from v1.9: a running main trade is never replaced; CONT ON with the rule fitted to the user's EURUSD pictures
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.9.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
s=s.replace('EnthraX v1.9','EnthraX v1.10')
cut('A running trade ends at its SL or TP, or when','\\n\\nSignal close / BO price:','A running trade ends only at its SL or TP. A new setup never takes its place (setting below).')
cut('bool   iCon  = input.bool(','float  iCoH  = input.float(','''bool   iCon  = input.bool(true, "CONT trades (only forex pairs, below 1D)", group = G2, tooltip = "A second kind of trade with a small stop, only on forex pairs (EURUSD ...) and only below 1D. On gold and Bitcoin it never comes. Side: the newest star. Major Low = BUY, Major High = SELL.\\n\\nIt starts when a candle closes and\\n- no trade runs and no main order waits or is armed\\n- the last trade (MAIN or CONT) ended some candles before (setting below)\\n- BUY: price is in the lower half of the range, SELL: in the upper half\\n\\nEntry: open of the next candle.\\nSL: low of the candle before the entry (SELL: its high) and the stop pips from above.\\nTP: a fixed number of pips.\\n\\nWhile it runs, no main order is made and a star makes no main trade later.\\n\\nThis rule is worked out from pictures, it is close but not exact: the entry can come some candles earlier or later than expected.")
int    iCoP  = input.int(8, "CONT: earliest N candles after the last trade ended", minval = 1, maxval = 1000, group = G2, tooltip = "MAIN or CONT trade.\\nExample: the stop is hit in candle 100 -> the next CONT can start at the open of candle 108.")
''')
cut('bool   iKeT  = input.bool(','bool   iZon  = ','''bool   iKeT  = input.bool(true, "Main trade: a running trade is never replaced by a new setup", group = G2, tooltip = "Example gold 1h: BUY 3550 with SL 3537.442 runs. Price makes a new Major Low at 3530.705 and a new BUY setup comes.\\n\\nON = the running trade stays with its SL and TP until one of them is reached.\\nOFF = a new setup on the same side takes its place when its star is further out than the star of the running trade.")
''')
r('''            suB := zJ.b
            suU := false
''','''            suB := zJ.b
            suU := cOn and not na(mt) ? mt.st == 1 : false              // CONT charts: a setup that comes while a trade runs is used up
''')
r('''f_nm(Trd x) => x.co ? "CONT " : "MAIN "
''','''f_nm(Trd x) => x.co ? "CONT " : "MAIN "

bool cOn = iCon and fxP and tfS < 86400          // CONT trades on this chart
''')
r('''            if mt.co
                coE := bar_index
''','''            coE := bar_index
''')
r('the candle in which the last CONT ended','the candle in which the last trade ended')
r(' and iEnt == "Round number" and not (iKeT and math.abs(suN - mt.en) < syminfo.mintick * 0.5)',' and iEnt == "Round number" and not iKeT')
i=s.index('    // 5. CONT (setting');j=s.index('        if sB * (close - (sB == 1 ? wL : wH)) <=',i)
s=s[:i]+'''    // 5. CONT (setting, only forex pairs below 1D): no trade, no waiting order, no armed setup, enough candles after the last trade, price in its half of the range
    bool sAl = iEnt == "Round number" and not suU and not f_old(suB, bar_index + 1)
    if cOn and na(mt) and not sAl and sB != 0 and (na(coE) or bar_index - coE >= iCoP - 1)
'''+s[j:]
r('''            coD := sB
            mt  := na
''','''            coD := sB
''')
open(R+'Major_Minor_Signals_by_EnthraX_v1.10.txt','w',encoding='utf-8').write(s);print(s.count('\n'),'lines',s.count('= input.'),'inputs',[x for x in('v1.9',) if x in s])
