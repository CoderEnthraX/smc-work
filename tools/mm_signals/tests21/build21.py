# v1.11 from v1.10: real CONT rule (round number retest), arrow only when the average turns, order age 50 checked before the fill, ARM lines always, row 3 'Retest @'
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.10.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,a
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
s=s.replace('EnthraX v1.10','EnthraX v1.11')
# 1. arrows
cut('int    iAvg  = input.int(','int    iAtr  =','''int    iAvg  = input.int(14, "Average of the closes (candles)", minval = 2, maxval = 200, group = G1, tooltip = "A BUY arrow comes on the candle where this average (weighted average of the closes) turns up, a SELL arrow where it turns down. That candle must also close beyond the BO price. If it does not, the next turn is needed.")
''')
r('''bool  avDn = avS < -syminfo.mintick * 0.0001
''','''bool  avDn = avS < -syminfo.mintick * 0.0001
bool  avTu = avUp and not nz(avUp[1], true)      // the average turns up on this candle
bool  avTd = avDn and not nz(avDn[1], true)      // ... down
''')
r('((z.d == -1 and avUp and (not iBoOn or close > z.bo)) or (z.d == 1 and avDn and','((z.d == -1 and avTu and (not iBoOn or close > z.bo)) or (z.d == 1 and avTd and')
# 2. age of a waiting order
cut('int    iExp  = input.int(','bool   iCon  =','''int    iExp  = input.int(50, "Waiting order: cancel after N candles from the star (0 = never)", minval = 0, maxval = 5000, group = G2, tooltip = "Counted from the star = the candle of the Major swing.\\n\\nExample: star on candle 0, the order BUY 50000 waits from candle 20. It can still be filled on candle 50. When candle 51 comes back to 50000 there is no trade any more.\\n\\nA star that is already this old makes no new order.")
''')
r('=> iExp > 0 and i - b >= iExp','=> iExp > 0 and i - b > iExp')
r('''    if not na(mt)
        bool sH = mt.d''','''    if not na(mt)
        if mt.st == 0 and f_old(mt.b, bar_index)                        // too old: checked before the fill
            aT := "WAIT " + f_sd(mt.d) + " " + who + " " + f_px(mt.en) + " cancelled: too old"
            mt := na
    if not na(mt)
        bool sH = mt.d''')
r('''        else if mt.st == 0 and (nA or f_old(mt.b, bar_index))
''','''        else if mt.st == 0 and nA
''')
r(' cancelled: " + (nA ? "a new " + f_sd(sB) + " setup is armed" : "too old")',' cancelled: a new " + f_sd(sB) + " setup is armed"')
r('and mt.d * (mt.tp - mt.en) > 0\n        sN  :=','and mt.d * (mt.tp - mt.en) > 0 and not f_old(mt.b, bar_index)\n        sN  :=')
# 3. CONT
cut('bool   iCon  = input.bool(','float  iCoT  = input.float(','''bool   iCon  = input.bool(true, "CONT trades (only forex pairs)", group = G2, tooltip = "A second kind of trade with a small stop, only on forex pairs (EURUSD ...). On gold and Bitcoin it never comes. Side: the newest star. Major Low = BUY, Major High = SELL.\\n\\nCONT BUY = price comes back to a round number and holds it:\\n1. The candle before closed above the round number.\\n2. This candle goes down to the number (2.5 pips above it is near enough) or through it.\\n3. It closes above the number again.\\n4. The stop is small enough (setting below).\\n5. No other trade runs, no main order waits or is armed, and the last trade ended some candles before.\\nSELL: the same upside down.\\n\\nEntry: open of the next candle.\\nSL: low of the candle before the entry (SELL: its high) and the stop pips from above.\\nTP: a fixed number of pips.\\nRound numbers: the same step as the main trade.\\n\\nExample EURUSD 1W: number 1.05000. The candle goes to 1.04954 and closes at 1.05090. BUY 1.05090, SL 1.04924, TP 1.05590.\\n\\nWhile it runs, no main order is made and a star makes no main trade later.")
int    iCoP  = input.int(6, "CONT: earliest N candles after the last trade ended", minval = 1, maxval = 1000, group = G2, tooltip = "MAIN or CONT trade.\\nExample: the stop is hit in candle 100 -> the next CONT can start at the open of candle 106.")
float  iCoH  = input.float(100, "CONT: part of the range (%)", minval = 1, maxval = 100, step = 5, group = G2, tooltip = "100 = everywhere. 50 = BUY only in the lower half of the range, SELL only in the upper half.")
''')
r('string G3 = ','''float  iCoN  = input.float(2.5, "CONT: how near to the round number (pips)", minval = 0, maxval = 1000, step = 0.1, group = G2, tooltip = "Example with 2.5: round number 1.06000. A low of 1.06024 is near enough, 1.06030 is not. Going through the number is always enough.")
float  iCoX  = input.float(25, "CONT: biggest stop in pips (0 = no limit)", minval = 0, maxval = 100000, group = G2, tooltip = "Entry to SL, measured from the close of the candle before the entry. 25 = half of the target. A bigger stop = no CONT.")

string G3 = ''')
r('bool cOn = iCon and fxP and tfS < 86400          //','bool cOn = iCon and fxP                          //')
i=s.index('    // 5. CONT (setting');j=s.index('    bool sAl = ',i)
s=s[:i]+'''    // 5. CONT (setting, only forex pairs): no trade, no waiting order, no armed setup, enough candles after the last trade, price came back to a round number and closed on its good side
'''+s[j:]
r('''        if sB * (close - (sB == 1 ? wL : wH)) <= (wH - wL) * iCoH / 100 + syminfo.mintick * 0.001
''','''        float cN = sB * math.floor(sB * close / f_step() + 0.000001) * f_step()          // the round number behind the close
        float cW = sB == 1 ? low : high
        bool  c1 = sB * (cW - cN) <= iCoN * pipA + syminfo.mintick * 0.001 and sB * (close[1] - cN) > syminfo.mintick * 0.001
        bool  c2 = iCoX == 0 or sB * (close - cW) + iSl * pipA <= iCoX * pipA + syminfo.mintick * 0.001
        if c1 and c2 and sB * (close - (sB == 1 ? wL : wH)) <= (wH - wL) * iCoH / 100 + syminfo.mintick * 0.001
''')
# 4. lines of an armed setup
r('''(mV or arm and mg.size() > 0)                  // an armed setup gets its lines when the chart has a Major signal
''','''(mV or arm and (mg.size() > 0 or tfS < 5000000))         // also of an armed setup (3M: only when the chart has a Major signal)
''')
# 5. row 3
r('zJ.ok and not f_old(zJ.b, nC + 1)) or','zJ.ok and nC + 1 - zJ.b < 60) or')
r('''            nxC := #FF5D73
''','''            if mV and wai and m0.d == dZ
                nx  := "Retest @ " + f_px(m0.en)
                nxT := nx + "\\nThe order waits there, the trade starts when price comes back to it."
            nxC := #FF5D73
''')
open(R+'Major_Minor_Signals_by_EnthraX_v1.11.txt','w',encoding='utf-8').write(s);print(s.count('\n'),'lines',s.count('= input.'),'inputs',[x for x in('v1.10',) if x in s])
