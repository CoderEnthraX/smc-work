# builds v1.7 from v1.6 (exact replacements, each must be found once)
R='/home/user/smc-work/';s=open(R+'Major_Minor_Signals_by_EnthraX_v1.6.txt',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r('EnthraX v1.6','EnthraX v1.7',3)
# ---- texts of the settings
r('A running trade ends at its SL or TP, or when a new setup on the SAME side is armed.','A running trade ends at its SL or TP, or when a new setup on the SAME side is armed and its star is further out than the star of the trade.\\nExample: BUY from the Major Low 1.06627. A new Major Low 1.06615 is lower -> the old BUY ends. A new Major Low 1.06640 is higher -> the old BUY goes on.')
r('1h = 2 weeks, 2h to 4h = 1 month, daily','1h = 2 weeks, 2h to 4h = 30 days, daily')
r('int    iExp  = input.int(50, "Waiting order: cancel after N candles (0 = never)"','int    iExp  = input.int(50, "Waiting order: cancel N candles after the star (0 = never)"')
r('tooltip = "Example on 1W: WAIT SELL 120000 made 50 weeks ago and price never came back -> the order is cancelled.")','tooltip = "Counted from the star = the candle of the Major swing.\\n\\nExample on 2h: star at 49000 on candle 0, the order BUY 50000 waits from candle 20. On candle 50 it is cancelled, also when price comes back on candle 51.\\n\\nA star that is already this old makes no new order.")')
r('"CONT trades (second trade type, test)"','"CONT trades: only forex pairs (second trade type, test)"')
r('tooltip = "OFF = only the main trade.\\n\\nON = also this trade:','tooltip = "OFF = only the main trade.\\n\\nWorks only on forex pairs (EURUSD ...). On gold, Bitcoin and everything else this setting does nothing.\\n\\nON = also this trade:')
r('TP 1.07121.\\n\\nMade for forex pairs. How close','TP 1.07121.\\n\\nHow close')
# ---- the trade remembers its star
r('    int   b                 // the candle that made the order (number)\n    bool  co = false        // a CONT trade\n','    int   b                 // its star = the candle of the Major swing (number)\n    bool  co = false        // a CONT trade\n    float sp                // price of its star\n')
r('                nw.b := bar_index\n','                nw.b  := zJ.b\n                nw.sp := zJ.p\n')
# ---- range 2h to 4h: 30 days
i=s.index('int   mL   = mN == 1');j=s.index('int   DAY  = 86400000')
s=s[:i]+'''int   tB   = timestamp(xTz, yN, mN, dN, 12, 0, 0) - (tfS <= 3600 ? 14 : 30) * 86400000    // 1h: 14 days before, 2h to 4h: 30 days before, at noon (safe when the clock changes)
int   hB   = tfS <= 3600 ? 0 : hN                                    // 1h: from midnight, 2h to 4h: from the same time of the day
'''+s[j:]
r(': tfS <= 3600 ? timestamp(xTz, year(t14, xTz), month(t14, xTz), dayofmonth(t14, xTz), 0, 0, 0) : timestamp(xTz, yL, mL, math.min(dN, dL), int(hN / 60), hN % 60, 0)',': timestamp(xTz, year(tB, xTz), month(tB, xTz), dayofmonth(tB, xTz), int(hB / 60), hB % 60, 0)')
r('// it never goes back (29th to 31st of a month after a shorter month)','// it never goes back (when the clock changes)')
r('tfS < 86400 ? "1M" : "90D"','tfS < 86400 ? "30D" : "90D"')
# ---- age of the star
r('f_left(int ms) =>','// the star (candle b) is too old for an order at candle i\nf_old(int b, int i) => iExp > 0 and i - b >= iExp\n\nf_left(int ms) =>')
r('        else if not na(suT) and not suX and not dnJ\n','        else if not na(suT) and not suX and not dnJ and not f_old(zJ.b, bar_index)\n')
r('not na(suT) and not suX and not dnJ      // the setup is armed, its order is not there yet','not na(suT) and not suX and not dnJ and not f_old(zJ.b, nC + 1)      // the setup is armed, its order can still come')
# ---- a running trade ends only by a star further out
r('mt.d == sB and not mt.co and iEnt == "Round number"','mt.d == sB and sB * (zJ.p - mt.sp) < 0 and not mt.co and iEnt == "Round number"')
r('setup is armed"\n            mt := na','setup is armed (" + f_px(zJ.p) + " is beyond " + f_px(mt.sp) + ")"\n            mt := na')
# ---- CONT only on forex pairs
r('    // 6. CONT (setting): nothing','    // 6. CONT (setting, only forex pairs): nothing')
r('    if iCon and fr and na(mt) and sB != 0\n','    if iCon and fxP and fr and na(mt) and sB != 0\n')
open(R+'Major_Minor_Signals_by_EnthraX_v1.7.txt','w',encoding='utf-8').write(s)
print(s.count('\n'),'lines',s.count('= input.')+s.count('=input.'),'inputs')
