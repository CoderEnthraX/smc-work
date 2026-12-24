import sys
from mkea import *
F=EA(); F.src='../v25/new25.txt'; F.cut='// =====================================================================\n// DISPLAY (leg'; F.pyr=20; F.magic=2512251; F.warm=50000
F.subs=FR+[('math.floor(xRisk / rk / qs)','math.floor(xRisk / (rk * syminfo.pointvalue) / qs)'),('math.floor(xEq * xLev / w.en / qs)','math.floor(xEq * xLev / (w.en * syminfo.pointvalue) / qs)')]
F.head='''//+------------------------------------------------------------------+
//| SMC Fractal EA by EnthraX - v2.5 (Dec 2026)                       |
//| The TradingView strategy 'SMC Fractal Strategy by EnthraX v2.5'   |
//| for MetaTrader 5: the same rules and settings.                    |
//+------------------------------------------------------------------+'''
F.ver='2.50'; F.name='SMC Fractal EA v2.5'; F.d1='SMC Fractal EA by EnthraX v2.5 - the rules of the TradingView strategy v2.5 in MetaTrader 5.'; F.d2='Charts: M1, M5, M15, H1, H4, D1, W1. Hedging account. Test it on a demo account first.'
F.fixed={'iLtN':'0.0','iCbN':'0.0','iSec':'0.0','xCs':'g_contract','xStep':'MathMax(In_xStep,g_volStep)','dStudy':'false','dInt':'false','dInn':'false','dLbl':'false','dSig':'false','dSigN':'0.0','dRemN':'0.0','xWhTag':'""'}
F.fixin=('xStep',)
F.titles={'xFcT':'- force close time (IST, HH:MM)','xFriT':'- Friday close time (New York, HH:MM)'}
F.hooks='''
string LtfName()
{
   int c=(g_cs==60 ? 0 : (g_cs==300 ? 1 : (g_cs==900 ? 2 : (g_cs==3600 ? 3 : (g_cs==14400 ? 4 : (g_cs==86400 ? 5 : 6))))));
   int k=(g_iLegTf=="5m" ? 1 : (g_iLegTf=="15m" ? 2 : (g_iLegTf=="1h" ? 3 : (g_iLegTf=="4h" ? 4 : (g_iLegTf=="1D" ? 5 : (g_iLegTf=="1W" ? 6 : c))))));
   int b=(k<=2 ? 0 : k-2);
   if (b>=c) return("");
   return(b==0 ? "1" : (b==1 ? "5" : (b==2 ? "15" : (b==3 ? "60" : "240"))));
}
string StratCheck() { return(""); }
void StratRows()
{
   if (g_LG==NULL || g_LG->d==0.0) { Row("leg "+g_TFN->get(g_kG)+": none yet"); return; }
   Row("leg "+g_TFN->get(g_kG)+(g_LG->d>0.0 ? " up: " : " down: ")+TSf(g_LG->S,"mintick")+" -> "+TSf(g_LG->X,"mintick")+", line "+TSf(g_LG->ln,"mintick"));
   if (g_xBlk) Row("no new trades now (floor, pause, daily limit or time exit)");
}
'''
F.grp={}; F.out='SMC_Fractal_EA_by_EnthraX_v2.5.mq5'; F.cpp='ea_fr.inc'
O=EA(); O.src='ob_src.txt'; O.subs=(); O.cut=None; O.pyr=100; O.magic=2512101; O.warm=20000
O.head='''//+------------------------------------------------------------------+
//| SMC OB + FVG EA - v1.0 (Dec 2026)                                 |
//| The TradingView strategy 'SMC Order Block + FVG Strategy v1.0'    |
//| for MetaTrader 5: the same rules and settings.                    |
//+------------------------------------------------------------------+'''
O.ver='1.00'; O.name='SMC OB+FVG EA v1.0'; O.d1="SMC OB + FVG EA v1.0 - the rules of the TradingView strategy 'SMC Order Block + FVG Strategy v1.0' in MetaTrader 5."; O.d2='Charts: M1 to W1. Hedging account. Test it on a demo account first.'
O.fixed={'rkCs':'g_contract','rkStep':'MathMax(In_rkStep,g_volStep)'}
O.fixin=('rkStep',)
O.titles={'msPct':'- retracement (%)','tpR1':'TP1 (in R)','tpR2':'TP2 (in R)','tpR3':'TP3 (in R)','tpR4':'TP4 (in R)','tpP1':'Close % at TP1','tpP2':'Close % at TP2','tpP3':'Close % at TP3','obPip':'- pip size (0 = auto)'}
O.titles.update({'pbBodyOn':'Pullback rule 1 - body bigger than the longest wick','pbBodyRef':"Pullback rule 2 - close beyond the previous candle's body",'pbSwp2':'Pullback rule 3 - two candles after a sweep of the opposite level','altMode':'Alternate rule: a BOS is valid only after its IDM','aSes':'Asia (HHMM-HHMM)','lSes':'London (HHMM-HHMM)','nSes':'New York (HHMM-HHMM)','cSes':'London Close (HHMM-HHMM)','vpTz':'Time zone of these times','kaTz':'- own time zone of Asia (blank = the one above)','klTz':'- own time zone of London','knTz':'- own time zone of New York','kcTz':'- own time zone of London Close','kzShift':'Hour shift of all kill zones (+ / -)'})
O.grp={'altMode':'6. Structure engine','pbBodyOn':'6. Structure engine','pbBodyRef':'6. Structure engine','pbSwp2':'6. Structure engine','inPivK':'6. Structure engine'}
O.grp.update({k:'7. Kill zone times' for k in('vpTz','aSes','lSes','nSes','cSes','kaTz','klTz','knTz','kcTz','kzShift')})
O.hooks='''
string LtfName() { return(""); }
string StratCheck()
{
   if (g_cs>604800) return("charts from M1 to W1 only");
   if (InWarm<3000) return("History candles to read: 3,000 or more");
   TzOff(0,g_vpTz);
   TzOff(0,g_kaTz);
   TzOff(0,g_klTz);
   TzOff(0,g_knTz);
   TzOff(0,g_kcTz);
   if (g_rtErr) return(g_rtMsg);
   return("");
}
string Pct(double k)
{
   double a=g_taR->get(k),n=a+g_taF->get(k);
   return(n>0.0 ? DoubleToString(100.0*a/n,0)+"%" : "-");
}
void StratRows()
{
   LG *m=g_lgC->get(0.0);
   LG *w=g_lgN->get(0.0);
   string t="main structure: ";
   if (g_trendDir>0.0) t+="up";
   if (g_trendDir<0.0) t+="down";
   if (g_trendDir==0.0) t+="none yet";
   if (m->d!=0.0) t+=", leg "+TSf(m->p,"mintick")+" -> "+TSf(m->x,"mintick");
   Row(t);
   if (w->d!=0.0) Row("a new break waits for the close of its higher candle");
   Row("order blocks waiting: "+IntegerToString(g_obA->n));
   Row("TP1 / 2 / 3 / 4 reached: "+Pct(0.0)+" / "+Pct(1.0)+" / "+Pct(2.0)+" / "+Pct(3.0)+" of "+TS(g_obG->get(1.0))+" trades (history + now)");
}
'''
O.out='SMC_OB_FVG_EA_v1.0.mq5'; O.cpp='ea_ob.inc'
W=EA(); W.src='of_src_ea.txt'; W.subs=(); W.cut=None; W.pyr=1; W.magic=2512201; W.warm=20000
W.head='''//+------------------------------------------------------------------+
//| SMC OrderFlow EA by EnthraX - v1.0 (Dec 2026)                     |
//| The TradingView strategy 'SMC OrderFlow Strategy by EnthraX v1.0' |
//| for MetaTrader 5: the same rules and settings.                    |
//+------------------------------------------------------------------+'''
W.ver='1.00'; W.name='SMC OrderFlow EA v1.0'; W.d1='SMC OrderFlow EA by EnthraX v1.0 - the rules of the TradingView strategy v1.0 in MetaTrader 5.'; W.d2='Charts: M1 to W1. Hedging account. Test it on a demo account first.'
W.fixed={'xCs':'g_contract','xStep':'MathMax(In_xStep,g_volStep)'}; W.fixin=('xStep',); W.grp={}
W.titles={'xFcT':'- force close time (IST, HH:MM)','xFriT':'- Friday close time (New York, HH:MM)','tp1R':'TP1 (in R)','tp2R':'TP2 (in R)','tp3R':'TP3 (in R)','tp4R':'TP4 (in R)','ltfIn':'Smaller candles for delta (Auto: up to M30 = M1, H1 = M5, H4 = M15)','hbTf':'Higher timeframe: 1, 5, 15, 60, 240, D, W, M (blank = auto)'}
W.hooks='''
double VolOf(const MqlRates &r)
{
   if (StringFind(g_dMode,"Futures")==0 && r.real_volume>0) return((double)r.real_volume);
   return((double)r.tick_volume);
}
string LtfName()
{
   int s=(g_cs<=60 ? 0 : (g_cs<=1800 ? 1 : (g_cs<=7200 ? 5 : (g_cs<=14400 ? 15 : 60))));
   if (g_ltfIn=="1m") s=1;
   if (g_ltfIn=="5m") s=5;
   if (g_ltfIn=="15m") s=15;
   if (s==0 || s*60>=g_cs) return("");
   return(IntegerToString(s));
}
string StratCheck()
{
   if (g_cs>604800) return("charts from M1 to W1 only");
   if (InWarm<1000) return("History candles to read: 1,000 or more");
   if (g_hbTf!="") TfSecs0(g_hbTf);
   if (g_rtErr) return("HTF bias: "+g_rtMsg);
   if (g_oSymOn && g_oSym=="") return("Other symbol: its name is missing");
   if (g_oSymOn && !SymbolSelect(g_oSym,true)) return("Other symbol: your broker has no "+g_oSym);
   return("");
}
void StratRows()
{
   string t="higher timeframe ("+g_HTF+"): ";
   if (g_qTr>0.0) t+="up";
   if (g_qTr<0.0) t+="down";
   if (g_qTr==0.0) t+="none yet";
   Row(t);
   Row("points now: buy "+TS(g_toB)+", sell "+TS(g_toS)+" (a signal needs "+TS(g_scMin)+")");
   Row("order flow part: buy "+TS(g_ofB)+", sell "+TS(g_ofS)+" (needs "+TS(g_ofMin)+")");
   if (g_xBlk) Row("no new trades now (floor, pause, daily limit or time exit)");
}
'''
W.out='SMC_OrderFlow_EA_by_EnthraX_v1.0.mq5'; W.cpp='ea_of.inc'
if __name__=='__main__':
    for c in [globals()[x] for x in sys.argv[1:]]: write(c); print(c.out)
