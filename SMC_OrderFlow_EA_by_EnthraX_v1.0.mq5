//+------------------------------------------------------------------+
//| SMC OrderFlow EA by EnthraX - v1.0 (Dec 2026)                     |
//| The TradingView strategy 'SMC OrderFlow Strategy by EnthraX v1.0' |
//| for MetaTrader 5: the same rules and settings.                    |
//+------------------------------------------------------------------+

#property copyright "Punit"
#property version   "1.00"
#property description "SMC OrderFlow EA by EnthraX v1.0 - the rules of the TradingView strategy v1.0 in MetaTrader 5."
#property description "Charts: M1 to W1. Hedging account. Test it on a demo account first."

#include <Trade\Trade.mqh>
#define NAME "SMC OrderFlow EA v1.0"
#define PYR 1

//---- choices
enum E_xTgt
{
   E_xTgt_0, // Final TP of the box
   E_xTgt_1, // TP1
   E_xTgt_2, // TP2
   E_xTgt_3, // TP3
   E_xTgt_4 // TP4
};
string Tx(E_xTgt v)
{
   if (v==E_xTgt_0) return("Final TP of the box");
   if (v==E_xTgt_1) return("TP1");
   if (v==E_xTgt_2) return("TP2");
   if (v==E_xTgt_3) return("TP3");
   return("TP4");
}
enum E_xRkM
{
   E_xRkM_0, // Fixed amount
   E_xRkM_1 // % of equity
};
string Tx(E_xRkM v)
{
   if (v==E_xRkM_0) return("Fixed amount");
   return("% of equity");
}
enum E_xRcM
{
   E_xRcM_0, // Off
   E_xRcM_1 // Rule C (base + loss carried / split)
};
string Tx(E_xRcM v)
{
   if (v==E_xRcM_0) return("Off");
   return("Rule C (base + loss carried / split)");
}
enum E_xCapM
{
   E_xCapM_0, // Clamp to the cap and carry on
   E_xCapM_1 // Start again from the base risk (forget the losses)
};
string Tx(E_xCapM v)
{
   if (v==E_xCapM_0) return("Clamp to the cap and carry on");
   return("Start again from the base risk (forget the losses)");
}
enum E_grMode
{
   E_grMode_0, // A and B
   E_grMode_1 // A only
};
string Tx(E_grMode v)
{
   if (v==E_grMode_0) return("A and B");
   return("A only");
}
enum E_dMode
{
   E_dMode_0, // Auto
   E_dMode_1, // Futures (real volume)
   E_dMode_2, // Estimated (tick volume)
   E_dMode_3 // Off
};
string Tx(E_dMode v)
{
   if (v==E_dMode_0) return("Auto");
   if (v==E_dMode_1) return("Futures (real volume)");
   if (v==E_dMode_2) return("Estimated (tick volume)");
   return("Off");
}
enum E_ltfIn
{
   E_ltfIn_0, // Auto
   E_ltfIn_1, // 1m
   E_ltfIn_2, // 5m
   E_ltfIn_3 // 15m
};
string Tx(E_ltfIn v)
{
   if (v==E_ltfIn_0) return("Auto");
   if (v==E_ltfIn_1) return("1m");
   if (v==E_ltfIn_2) return("5m");
   return("15m");
}
enum E_splitIn
{
   E_splitIn_0, // Close position in range
   E_splitIn_1 // Close vs open
};
string Tx(E_splitIn v)
{
   if (v==E_splitIn_0) return("Close position in range");
   return("Close vs open");
}
enum E_exCmp
{
   E_exCmp_0, // Both
   E_exCmp_1, // Volume
   E_exCmp_2 // Delta
};
string Tx(E_exCmp v)
{
   if (v==E_exCmp_0) return("Both");
   if (v==E_exCmp_1) return("Volume");
   return("Delta");
}
enum E_cvR
{
   E_cvR_0, // Day (17:00 New York)
   E_cvR_1, // Session
   E_cvR_2, // Week
   E_cvR_3 // Never
};
string Tx(E_cvR v)
{
   if (v==E_cvR_0) return("Day (17:00 New York)");
   if (v==E_cvR_1) return("Session");
   if (v==E_cvR_2) return("Week");
   return("Never");
}
enum E_scMode
{
   E_scMode_0, // Score
   E_scMode_1 // All must agree
};
string Tx(E_scMode v)
{
   if (v==E_scMode_0) return("Score");
   return("All must agree");
}
enum E_bfU
{
   E_bfU_0, // Price
   E_bfU_1, // Pips
   E_bfU_2 // % of price
};
string Tx(E_bfU v)
{
   if (v==E_bfU_0) return("Price");
   if (v==E_bfU_1) return("Pips");
   return("% of price");
}

enum EDst
{
   DST_EU, // European summer time (FxPro)
   DST_US, // US summer time
   DST_NONE // no summer time
};

//+------------------------------------------------------------------+
//| SETTINGS (the same as in the TradingView strategy)               |
//+------------------------------------------------------------------+
input group "1. Trades"
input bool In_xRev=false; // Close and reverse on an opposite signal
input E_xTgt In_xTgt=E_xTgt_0; // Take profit at
input bool In_xFcOn=false; // Force close every day at (IST)
input string In_xFcT="02:00"; // - force close time (IST, HH:MM)
input bool In_xFriOn=false; // Close before the weekend: Friday at (New York)
input string In_xFriT="16:00"; // - Friday close time (New York, HH:MM)
input group "2. Position size"
input E_xRkM In_xRkM=E_xRkM_0; // Base risk per trade
input double In_xRkA=50.0; // - amount
input double In_xRkP=0.5; // - % of equity
input double In_xStep=0.01; // Lot step
input double In_xLev=100.0; // Max leverage (0 = no limit)
input group "3. Loss recovery"
input E_xRcM In_xRcM=E_xRcM_0; // Loss-recovery sizing
input double In_xSplit=3.0; // Split the carried loss over N trades
input bool In_xCapOn=false; // Hard cap on the risk per trade
input double In_xCap=300.0; // - most risk per trade
input E_xCapM In_xCapM=E_xCapM_0; // - when the next risk is above the cap
input group "4. Account protection"
input bool In_xFlOn=false; // Account floor - only cap the risk
input double In_xFlMost=3000.0; // - most to lose
input double In_xFlLock=50.0; // - lock % of the best profit
input double In_xFlPct=10.0; // - risk at most % of the cushion
input bool In_xPsOn=false; // Pause after losses in a row
input int In_xPsN=4; // - losses in a row
input int In_xPsD=3; // - pause days
input bool In_xDlOn=false; // Daily loss limit
input double In_xDlA=200.0; // - amount
input group "5. SMC structure (the legs)"
input bool In_uM=true; // Main structure
input bool In_uI=false; // Internal structure
input bool In_uN=false; // Inner structure
input bool In_altMode=false; // Alternate rule (a BOS needs its IDM taken first)
input bool In_sgOn=true; // Strong mark: extra points for a leg started by a strong BOS
input int In_sgPt=1; // Strong leg points
input bool In_sgOnly=false; // CONT signals only on legs started by a strong BOS
input double In_lvPct=50.0; // Pullback line (% of the leg)
input group "6. Signal types"
input bool In_ctOn=true; // CONT: with the leg after a pullback
input int In_ctPt=2; // CONT points
input bool In_hpOn=true; // HTF PB: the chart turns back with the HTF at an HTF zone
input int In_hpPt=3; // HTF PB points
input bool In_hpEarly=false; // HTF PB early: no chart CHOCH back needed
input bool In_pbOn=true; // PB: against the leg before the line, only at a supply / demand point
input int In_pbPt=0; // PB points
input bool In_pbTp50=false; // PB: the final TP = the pullback line
input int In_poiWin=10; // A zone touch / sweep / the line counts for N candles
input E_grMode In_grMode=E_grMode_0; // Grades shown
input int In_ofMin=4; // Order flow trigger: at least N order-flow points (sections 9 to 22)
input group "7. Context points (supply / demand points)"
input bool In_dpOn=true; // Deep: the pullback reached the line
input int In_dpPt=2; // Deep points
input bool In_haOn=true; // HTF trend agrees
input int In_haPt=2; // HTF trend points
input bool In_p0On=true; // Chart order block touched
input int In_p0Pt=2; // Chart order block points
input bool In_p1On=true; // Chart FVG touched
input int In_p1Pt=1; // Chart FVG points
input bool In_p2On=true; // HTF order block / FVG touched
input int In_p2Pt=3; // HTF zone points
input bool In_p3On=true; // Swing sweep (wick beyond a swing / leg level, close back)
input int In_p3Pt=2; // Swing sweep points
input bool In_p4On=true; // Previous day / week / month high / low sweep
input int In_p4Pt=3; // Day / week / month sweep points
input bool In_p5On=true; // Equal highs / lows sweep
input int In_p5Pt=2; // Equal highs / lows points
input group "8. Data engine"
input E_dMode In_dMode=E_dMode_0; // Data type
input bool In_oSymOn=false; // Read order flow from another symbol
input string In_oSym=""; // Other symbol (its name at your broker)
input E_ltfIn In_ltfIn=E_ltfIn_0; // Smaller candles for delta (Auto: up to M30 = M1, H1 = M5, H4 = M15)
input E_splitIn In_splitIn=E_splitIn_0; // How a small candle is split
input int In_aLen=20; // Average length (candles) for volume and range
input int In_atLen=14; // ATR length
input group "9. Volume spike"
input bool In_spOn=true; // Volume spike
input double In_spX=2.0; // Spike = volume at least x the average
input int In_spPt=1; // Score points
input bool In_spMu=false; // Must have (no signal without it)
input group "10. Absorption"
input bool In_abOn=true; // Absorption (big volume, small candle)
input double In_abX=1.8; // Volume at least x the average
input double In_abR=0.6; // Range at most x the ATR
input int In_abPt=2; // Score points
input bool In_abMu=false; // Must have (no signal without it)
input group "11. Exhaustion"
input bool In_exOn=true; // Exhaustion (new lows / highs with less and less force)
input int In_exN=3; // Pushes
input int In_exLook=10; // New low / high = beyond the last N candles
input int In_exGap=20; // A push more than N candles after the last one starts a new run
input E_exCmp In_exCmp=E_exCmp_0; // Compare
input int In_exPt=2; // Score points
input bool In_exMu=false; // Must have (no signal without it)
input group "12. Delta per candle"
input bool In_sdOn=true; // Strong delta candle
input double In_sdP=30.0; // Strong = delta at least % of volume
input int In_sdPt=1; // Score points
input bool In_sdMu=false; // Must have (no signal without it)
input group "13. Cumulative delta (CVD)"
input E_cvR In_cvR=E_cvR_0; // CVD starts again every
input group "14. Delta divergence (pivots also used by MFI / OBV / RSI)"
input bool In_dvOn=true; // Delta (CVD) divergence
input int In_pvL=5; // Pivot: candles to the left
input int In_pvR=2; // Pivot: candles to the right (signal delay)
input int In_pvMax=60; // Two pivots at most N candles apart
input int In_dvPt=2; // Score points
input bool In_dvMu=false; // Must have (no signal without it)
input group "15. Stopping volume"
input bool In_stOn=true; // Stopping volume
input double In_stX=2.5; // Volume at least x the average
input int In_stLook=20; // At the lowest low / highest high of N candles
input int In_stC=3; // Candles with no new low / high after it
input int In_stPt=2; // Score points
input bool In_stMu=false; // Must have (no signal without it)
input group "16. Effort vs result (VSA)"
input bool In_evOn=true; // Effort vs result
input double In_evX=1.5; // Volume at least x the average
input double In_evR=0.7; // Range at most x the average range
input int In_evPt=1; // Score points
input bool In_evMu=false; // Must have (no signal without it)
input group "17. No supply / no demand"
input bool In_nsOn=true; // No supply / no demand candles
input double In_nsR=0.7; // Narrow = range at most x the average range
input int In_nsPt=1; // Score points
input bool In_nsMu=false; // Must have (no signal without it)
input group "18. Delta flip"
input bool In_flOn=true; // Delta flip
input double In_flP=30.0; // Both candles: delta at least % of volume
input int In_flPt=1; // Score points
input bool In_flMu=false; // Must have (no signal without it)
input group "19. Imbalance stacking"
input bool In_skOn=true; // Imbalance stacking
input int In_skN=3; // Candles in a row
input double In_skP=25.0; // Each with delta at least % of volume
input int In_skPt=1; // Score points
input bool In_skMu=false; // Must have (no signal without it)
input group "20. MFI divergence"
input bool In_mfOn=true; // MFI divergence
input int In_mfLen=14; // MFI length
input int In_mfPt=1; // Score points
input bool In_mfMu=false; // Must have (no signal without it)
input group "21. OBV divergence"
input bool In_obOn=true; // OBV divergence
input int In_obPt=1; // Score points
input bool In_obMu=false; // Must have (no signal without it)
input group "22. RSI divergence"
input bool In_rsOn=true; // RSI divergence
input int In_rsLen=14; // RSI length
input int In_rsPt=1; // Score points
input bool In_rsMu=false; // Must have (no signal without it)
input group "23. Kill zones (New York clock)"
input bool In_kzOn=false; // Signals only inside the ticked kill zones
input bool In_kzA=false; // Asia 20:00-24:00 NY (IST 06:30-10:30 winter, 05:30-09:30 summer)
input bool In_kzL=true; // London 02:00-05:00 NY (IST 12:30-15:30 winter, 11:30-14:30 summer)
input bool In_kzN=true; // New York 07:00-10:00 NY (IST 17:30-20:30 winter, 16:30-19:30 summer)
input bool In_kzC=false; // London close 10:00-12:00 NY (IST 20:30-22:30 winter, 19:30-21:30 summer)
input group "24. News filter (US high-impact)"
input bool In_nwOn=false; // No signals around news
input int In_nwB=10; // Minutes before
input int In_nwAft=20; // Minutes after
input bool In_nwAuto=true; // Automatic US news list
input bool In_nw1On=false; // Manual window 1
input string In_nw1T="2027.01.01 13:30"; // Window 1 news time (UTC, YYYY.MM.DD HH:MM)
input bool In_nw2On=false; // Manual window 2
input string In_nw2T="2027.01.01 13:30"; // Window 2 news time (UTC, YYYY.MM.DD HH:MM)
input bool In_nw3On=false; // Manual window 3
input string In_nw3T="2027.01.01 13:30"; // Window 3 news time (UTC, YYYY.MM.DD HH:MM)
input group "25. ATR filter"
input bool In_atOn=false; // ATR filter
input double In_atBig=3.0; // Skip a candle bigger than x the ATR (0 = off)
input double In_atDead=0.5; // Dead market: ATR below x its 100-candle average (0 = off)
input group "26. Session / day filter (IST)"
input bool In_ssOn=false; // Signals only in these hours and days
input string In_ssWin="0600-2300"; // Hours (IST)
input bool In_dMon=true; // Monday
input bool In_dTue=true; // Tuesday
input bool In_dWed=true; // Wednesday
input bool In_dThu=true; // Thursday
input bool In_dFri=true; // Friday
input bool In_dSat=false; // Saturday
input bool In_dSun=false; // Sunday
input group "27. Signal logic"
input E_scMode In_scMode=E_scMode_0; // Mode
input int In_scMin=15; // Minimum points for a signal (order flow + SMC context)
input int In_scWin=3; // A condition counts for N candles (this one included)
input bool In_nrOn=true; // No repeats: wait N candles after a signal
input int In_nrN=10; // Candles to wait
input bool In_nrOpp=true; // An opposite signal ends the wait
input group "28. HTF bias (EMA)"
input bool In_hbOn=true; // HTF bias: price above / below the HTF EMA
input string In_hbTf=""; // Higher timeframe: 1, 5, 15, 60, 240, D, W, M (blank = auto)
input int In_hbLen=50; // EMA length
input int In_hbPt=1; // Score points
input bool In_hbMu=false; // Must have (no signal without it)
input group "29. Stop and targets (TP1-TP4)"
input E_bfU In_bfU=E_bfU_0; // Stop buffer unit
input double In_bfV=1.0; // Stop buffer
input double In_pipIn=0.0; // Pip size (0 = auto: 10 x tick, gold 0.10)
input int In_tpN=4; // Number of targets (the last one = final TP)
input double In_tp1R=1.0; // TP1 (in R)
input double In_tp2R=2.0; // TP2 (in R)
input double In_tp3R=3.0; // TP3 (in R)
input double In_tp4R=4.0; // TP4 (in R)
input group "MT5. Broker, orders, chart"
input long InMagic=2512201; // Magic number (another one for each chart)
input double InSrvHours=2.0; // Broker clock: hours from UTC in winter
input EDst InSrvDst=DST_EU; // Broker clock: summer time
input int InWarm=20000; // History candles to read at the start
input int InSlip=50; // Largest slippage of market orders (points)
input bool InTbl=true; // Show the table
input bool InLin=true; // Show the entry / stop / target lines

//+------------------------------------------------------------------+
//| RUNTIME: numbers with "no value" (NA), like Pine                  |
//+------------------------------------------------------------------+
// the candle the strategy is working on (times: UTC in milliseconds)
double b_open=0.0,b_high=0.0,b_low=0.0,b_close=0.0,b_time=0.0,b_tclose=0.0,b_vol=0.0,b_index=0.0,b_last=1.0e9;
double b_tick=0.01,b_csec=900.0,b_fx=1.0;
string b_sym="XAUUSD",b_symtype="cfd",b_per="15",b_cur="USD";

double NA=0.0;                 // set at the start (not a number)
bool   g_rtErr=false;          // the strategy code stopped with an error
string g_rtMsg="";
void   RtErr(string s) { if (!g_rtErr) { g_rtErr=true; g_rtMsg=s; } }
bool   IsNa(double a) { return(!MathIsValidNumber(a)); }
bool   LT(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false); return(a<b); }
bool   GT(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false); return(a>b); }
bool   LE(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false); return(a<=b); }
bool   GE(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false); return(a>=b); }
bool   EQ(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false); return(a==b); }
bool   NQ(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false); return(a!=b); }
double Nz(double a,double b) { if (MathIsValidNumber(a)) return(a); return(b); }
double Div(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || b==0.0) return(NA); return(a/b); }
double Mod(double a,double b)
{
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || b==0.0) return(NA);
   double q=a/b;
   return(a-b*(q<0.0 ? MathCeil(q) : MathFloor(q)));
}
double TrI(double a) { if (!MathIsValidNumber(a)) return(NA); if (a<0.0) return(MathCeil(a)); return(MathFloor(a)); }
double Mx(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(NA); if (a>b) return(a); return(b); }
double Mn(double a,double b) { if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(NA); if (a<b) return(a); return(b); }
double Rnd(double a) { if (!MathIsValidNumber(a)) return(NA); return(MathFloor(a+0.5)); }
double Sgn(double a) { if (GT(a,0.0)) return(1.0); if (LT(a,0.0)) return(-1.0); return(0.0); }
double RTick(double a) { if (!MathIsValidNumber(a)) return(NA); return(NormalizeDouble(MathFloor(a/b_tick+0.5)*b_tick,8)); }

//+------------------------------------------------------------------+
//| RUNTIME: text                                                     |
//+------------------------------------------------------------------+
string TS(double a)
{
   if (!MathIsValidNumber(a)) return("NaN");
   if (a==MathFloor(a) && MathAbs(a)<1.0e15) return(DoubleToString(a,0));
   string s=DoubleToString(a,8);
   int    n=StringLen(s);
   while (n>1 && StringSubstr(s,n-1,1)=="0") n--;
   return(StringSubstr(s,0,n));
}
string TSf(double a,string f)
{
   if (!MathIsValidNumber(a)) return("NaN");
   if (f=="mintick") { int d=0; double t=b_tick; while (d<8 && MathAbs(t-MathRound(t))>1.0e-9) { t*=10.0; d++; } return(DoubleToString(a,d)); }
   int p=StringFind(f,".");
   return(DoubleToString(a,p<0 ? 0 : StringLen(f)-p-1));
}
double SLen(string s) { return((double)StringLen(s)); }
string SSub(string s,double a,double b) { if (b<=a) return(""); return(StringSubstr(s,(int)a,(int)(b-a))); }
bool   SHas(string s,string f) { return(StringFind(s,f)>=0); }
bool   SStart(string s,string f) { return(StringFind(s,f)==0); }
double SPos(string s,string f) { int k=StringFind(s,f); if (k<0) return(NA); return((double)k); }
string SUp(string s) { string r=s; StringToUpper(r); return(r); }
string STrim(string s) { string r=s; StringTrimLeft(r); StringTrimRight(r); return(r); }
double SNum(string s)
{
   string r=STrim(s);
   int    n=StringLen(r),dots=0;
   if (n<1) return(NA);
   for (int i=0; i<n; i++)
   {
      int c=(int)StringGetCharacter(r,i);
      if (c==46) dots++;
      else if ((c<48 || c>57) && !(i==0 && (c==45 || c==43))) return(NA);
   }
   if (dots>1) return(NA);
   return(StringToDouble(r));
}

//+------------------------------------------------------------------+
//| RUNTIME: clocks (New York, India, London, UTC)                    |
//+------------------------------------------------------------------+
long FDiv(long a,long b) { long q=a/b; if (a%b!=0 && ((a<0)!=(b<0))) q--; return(q); }
long DaysOf(long y,long m,long d)
{
   long yy=(m<=2 ? y-1 : y), era=FDiv(yy,400), yoe=yy-era*400, mp=(m>2 ? m-3 : m+9);
   long doy=(153*mp+2)/5+d-1;
   return(era*146097+yoe*365+yoe/4-yoe/100+doy-719468);
}
void CivOf(long z0,long &y,long &m,long &d)
{
   long z=z0+719468, era=FDiv(z,146097), doe=z-era*146097;
   long yoe=(doe-doe/1460+doe/36524-doe/146096)/365, doy=doe-(365*yoe+yoe/4-yoe/100), mp=(5*doy+2)/153;
   d=doy-(153*mp+2)/5+1;
   m=(mp<10 ? mp+3 : mp-9);
   y=yoe+era*400+(m<=2 ? 1 : 0);
}
long Wday(long days) { return(((days+4)%7+7)%7); }                 // 0 = Sunday
long g_dstY=0,g_usA=0,g_usB=0,g_euA=0,g_euB=0;
void DstYear(long u)
{
   long y=0,m=0,d=0;
   CivOf(FDiv(u,86400),y,m,d);
   if (y==g_dstY) return;
   g_dstY=y;
   long a=DaysOf(y,3,1), b=DaysOf(y,11,1), c=DaysOf(y,3,31), e=DaysOf(y,10,31);
   g_usA=(a+(7-Wday(a))%7+7)*86400+7*3600;                         // 2nd Sunday of March, 02:00 New York
   g_usB=(b+(7-Wday(b))%7)*86400+6*3600;                           // 1st Sunday of November
   g_euA=(c-Wday(c))*86400+3600;                                   // last Sunday of March, 01:00 UTC
   g_euB=(e-Wday(e))*86400+3600;                                   // last Sunday of October
}
long NyOff(long u) { DstYear(u); if (u>=g_usA && u<g_usB) return(-14400); return(-18000); }
bool EuDst(long u) { DstYear(u); return(u>=g_euA && u<g_euB); }
long TzOff(long u,string z)
{
   if (z=="America/New_York" || z=="Exchange" || z=="") return(NyOff(u));
   if (z=="Asia/Kolkata") return(19800);
   if (z=="Europe/London") { if (EuDst(u)) return(3600); return(0); }
   if (z=="UTC" || z=="GMT" || z=="Etc/UTC") return(0);
   if (z=="Asia/Tokyo") return(32400);
   if (z=="Asia/Dubai") return(14400);
   if (z=="Asia/Singapore" || z=="Asia/Hong_Kong") return(28800);
   if (z=="Europe/Berlin" || z=="Europe/Paris" || z=="Europe/Zurich") { if (EuDst(u)) return(7200); return(3600); }
   if (z=="America/Chicago") return(NyOff(u)-3600);
   string p=StringSubstr(z,0,4);
   if (p=="UTC+" || p=="UTC-" || p=="GMT+" || p=="GMT-")
   {
      int  c=StringFind(z,":");
      long h=StringToInteger(c<0 ? StringSubstr(z,4) : StringSubstr(z,4,c-4)),m=(c<0 ? 0 : StringToInteger(StringSubstr(z,c+1)));
      return((StringSubstr(z,3,1)=="-" ? -1 : 1)*(h*3600+m*60));
   }
   RtErr("unknown time zone "+z);
   return(0);
}
long MsLoc(double t,string z) { long u=FDiv((long)t,1000); return(u+TzOff(u,z)); }
double Cal_hour(double t,string z) { if (IsNa(t)) return(NA); long s=MsLoc(t,z); return((double)((s-FDiv(s,86400)*86400)/3600)); }
double Cal_minute(double t,string z) { if (IsNa(t)) return(NA); long s=MsLoc(t,z); return((double)((s-FDiv(s,3600)*3600)/60)); }
double Cal_second(double t,string z) { if (IsNa(t)) return(NA); long s=MsLoc(t,z); return((double)(s-FDiv(s,60)*60)); }
double Cal_dayofweek(double t,string z) { if (IsNa(t)) return(NA); return((double)(Wday(FDiv(MsLoc(t,z),86400))+1)); }
double Cal_dayofmonth(double t,string z) { if (IsNa(t)) return(NA); long y=0,m=0,d=0; CivOf(FDiv(MsLoc(t,z),86400),y,m,d); return((double)d); }
double Cal_month(double t,string z) { if (IsNa(t)) return(NA); long y=0,m=0,d=0; CivOf(FDiv(MsLoc(t,z),86400),y,m,d); return((double)m); }
double Cal_year(double t,string z) { if (IsNa(t)) return(NA); long y=0,m=0,d=0; CivOf(FDiv(MsLoc(t,z),86400),y,m,d); return((double)y); }
long LocUtc(long loc,string z) { long u=loc-TzOff(loc,z); return(loc-TzOff(u,z)); }
double TStamp(string z,double y,double mo,double d,double h,double mi)
{
   if (IsNa(y) || IsNa(mo) || IsNa(d) || IsNa(h) || IsNa(mi)) return(NA);
   long loc=(DaysOf((long)y,(long)mo,1)+(long)d-1)*86400+(long)h*3600+(long)mi*60;
   return((double)LocUtc(loc,z)*1000.0);
}
// trading days: 17:00 New York to 17:00 New York
// "YYYY.MM.DD HH:MM" (UTC) . milliseconds
double XTime(string s)
{
   if (StringLen(s)<16) return(NA);
   double y=SNum(StringSubstr(s,0,4)),m=SNum(StringSubstr(s,5,2)),d=SNum(StringSubstr(s,8,2)),h=SNum(StringSubstr(s,11,2)),n=SNum(StringSubstr(s,14,2));
   if (IsNa(y+m+d+h+n)) return(NA);
   return((double)(DaysOf((long)y,(long)m,(long)d)*86400+(long)(h*3600.0+n*60.0))*1000.0);
}
long DayStart(long u) { long l=u+NyOff(u); long d=FDiv(l-61200,86400)*86400+61200; return(LocUtc(d,"America/New_York")); }
long NextDay(long u) { long l=u+NyOff(u); long d=FDiv(l-61200,86400)*86400+61200+86400; return(LocUtc(d,"America/New_York")); }
int  TfSecs0(string tf)
{
   if (tf=="D" || tf=="1D") return(86400);
   if (tf=="W" || tf=="1W") return(604800);
   if (tf=="M" || tf=="1M") return(2628000);
   int m=(int)StringToInteger(tf);
   if (m>0) return(m*60);
   RtErr("unknown timeframe "+tf);
   return(60);
}
double TfSecs(string tf) { if (tf=="") return(b_csec); return((double)TfSecs0(tf)); }
void TfSpan(string tf,long u,long &a,long &b)
{
   int  s=TfSecs0(tf);
   if (s<86400)
   {
      if ((double)s<=b_csec) { a=(long)(b_time/1000.0); b=(long)(b_tclose/1000.0); return; }
      long d=DayStart(u), e=NextDay(u);
      a=d+((u-d)/s)*s;
      b=a+s;
      if (b>e) b=e;
      return;
   }
   if (s==86400) { a=DayStart(u); b=NextDay(u); return; }
   long l=u+NyOff(u), td=FDiv(l,86400);
   if (l-td*86400>=61200) td++;                                    // the trading date
   if (s==604800)
   {
      long mon=td-(Wday(td)+6)%7;
      a=LocUtc((mon-1)*86400+61200,"America/New_York");
      b=LocUtc((mon+4)*86400+61200,"America/New_York");
      return;
   }
   long y=0,m=0,d1=0;
   CivOf(td,y,m,d1);
   long f=DaysOf(y,m,1), nx=(m==12 ? DaysOf(y+1,1,1) : DaysOf(y,m+1,1)), la=nx-1;
   while (Wday(la)==0 || Wday(la)==6) la--;
   a=LocUtc((f-1)*86400+61200,"America/New_York");
   b=LocUtc(la*86400+61200,"America/New_York");
}
double TfOpen(string tf) { long a=0,b=0; TfSpan(tf,(long)(b_time/1000.0),a,b); return((double)a*1000.0); }
double TfClose(string tf) { long a=0,b=0; TfSpan(tf,(long)(b_time/1000.0),a,b); return((double)b*1000.0); }
// the close time of a candle that opens at u (seconds, UTC)
long BarEnd(long u,int s)
{
   if (s<14400) return(u+s);
   long e=NextDay(u);
   if (s==14400) { if (u+s<e) return(u+s); return(e); }
   if (s==86400) return(e);
   long l=u+NyOff(u), td=FDiv(l,86400);
   if (l-td*86400>=61200) td++;
   return(LocUtc((td-(Wday(td)+6)%7+4)*86400+61200,"America/New_York"));
}
double g_prevT=0.0;            // open time of the candle before (0 = none)
bool SesLast() { return((long)(b_tclose/1000.0)==NextDay((long)(b_time/1000.0))); }
bool SesFirst() { return(g_prevT<=0.0 || DayStart((long)(b_time/1000.0))!=DayStart((long)(g_prevT/1000.0))); }

//+------------------------------------------------------------------+
//| RUNTIME: memory (objects that nothing points to any more are      |
//| deleted between two candles)                                      |
//+------------------------------------------------------------------+
class GcObj
{
public:
   GcObj *nx;
   bool   mk;
   GcObj() { nx=NULL; mk=false; }
   virtual ~GcObj() { }
   virtual void Mark() { mk=true; }
};
GcObj *g_gc=NULL;
int    g_gcN=0,g_gcLim=20000;
void GcAdd(GcObj *o) { o.nx=g_gc; g_gc=o; g_gcN++; }
void GcSweep(bool all)
{
   GcObj *k=NULL,*o=g_gc;
   int    n=0;
   while (o!=NULL)
   {
      GcObj *x=o.nx;
      if (o.mk && !all) { o.mk=false; o.nx=k; k=o; n++; }
      else delete o;
      o=x;
   }
   g_gc=k;
   g_gcN=n;
}


//+------------------------------------------------------------------+
//| RUNTIME: values of the candles before                             |
//+------------------------------------------------------------------+
class Hist
{
public:
   double v[];
   int    n,p,cap;
   Hist() { n=0; p=0; cap=0; }
   void   Reset() { n=0; p=0; }
   void   Push(double x)
   {
      if (cap==0) { cap=5200; ArrayResize(v,cap); }
      v[p]=x;
      p++;
      if (p>=cap) p=0;
      if (n<cap) n++;
   }
   double At(double k)                // 1 = the candle before
   {
      if (!MathIsValidNumber(k) || k<1.0 || k>(double)n) return(NA);
      int i=p-(int)k;
      if (i<0) i+=cap;
      return(v[i]);
   }
};
double HAt(Hist &h,double now,double k) { if (k==0.0) return(now); return(h.At(k)); }
bool   HAtB(Hist &h,bool now,double k) { if (k==0.0) return(now); return(h.At(k)==1.0); }

//+------------------------------------------------------------------+
//| STRATEGY: objects                                                |
//+------------------------------------------------------------------+
class ArrD;
class ArrB;
class ArrS;
class Sq;
class Rm;
class Hx;
class SLine;
class SwingTracker;
class TLvl;
class Tier;
class Eng;
class ZA;
class ZS;
class Cd;
class Arr_Tier;
class Sq : public GcObj
{
public:
   ArrD *a;
   Sq()
   {
      a=NULL;
   }
   virtual void Mark();
};
class Rm : public GcObj
{
public:
   double v;
   double s;
   double n;
   Rm()
   {
      v=NA;
      s=0.0;
      n=0.0;
   }
   virtual void Mark();
};
class Hx : public GcObj
{
public:
   string tf;
   double t0;
   double o;
   double h;
   double l;
   double c;
   double h1;
   double l1;
   double o1;
   double c1;
   double h2;
   double l2;
   double o2;
   double c2;
   double h3;
   double l3;
   double o3;
   double c3;
   bool nw;
   bool dn;
   Rm *em;
   Hx()
   {
      tf="";
      t0=NA;
      o=NA;
      h=NA;
      l=NA;
      c=NA;
      h1=NA;
      l1=NA;
      o1=NA;
      c1=NA;
      h2=NA;
      l2=NA;
      o2=NA;
      c2=NA;
      h3=NA;
      l3=NA;
      o3=NA;
      c3=NA;
      nw=false;
      dn=false;
      em=NULL;
   }
   virtual void Mark();
};
class SLine : public GcObj
{
public:
   double x1;
   double price;
   double sid;
   double born;
   double swpP;
   double swpB;
   double refP;
   double idmP;
   double idmB;
   bool idmHit;
   bool swpT;
   SLine()
   {
      x1=NA;
      price=NA;
      sid=NA;
      born=NA;
      swpP=NA;
      swpB=NA;
      refP=NA;
      idmP=NA;
      idmB=NA;
      idmHit=false;
      swpT=false;
   }
   virtual void Mark();
};
class SwingTracker : public GcObj
{
public:
   bool isHigh;
   double potential;
   double potentialBar;
   double count;
   double refLevel;
   bool swept;
   SwingTracker()
   {
      isHigh=false;
      potential=NA;
      potentialBar=NA;
      count=NA;
      refLevel=NA;
      swept=false;
   }
   virtual void Mark();
};
class TLvl : public GcObj
{
public:
   double p;
   double b;
   double born;
   double swp;
   double swpB;
   bool swpT;
   double ref;
   double idmP;
   bool idmHit;
   TLvl()
   {
      p=NA;
      b=NA;
      born=NA;
      swp=NA;
      swpB=NA;
      swpT=false;
      ref=NA;
      idmP=NA;
      idmHit=false;
   }
   virtual void Mark();
};
class Tier : public GcObj
{
public:
   double tr;
   double anc;
   TLvl *c;
   TLvl *f;
   double eu;
   double ed;
   double hi;
   double lo;
   bool sg;
   Tier()
   {
      tr=0.0;
      anc=NA;
      c=NULL;
      f=NULL;
      eu=0.0;
      ed=0.0;
      hi=NA;
      lo=NA;
      sg=false;
   }
   virtual void Mark();
};
class Eng : public GcObj
{
public:
   ArrD *bH;
   ArrD *bL;
   ArrD *bD;
   ArrD *msLP;
   ArrD *msLB;
   ArrD *msHP;
   ArrD *msHB;
   ArrD *mnHB;
   ArrD *mnLB;
   ArrD *pvHP;
   ArrD *pvHB;
   ArrD *pvLP;
   ArrD *pvLB;
   SwingTracker *hT;
   SwingTracker *lT;
   SwingTracker *aHT;
   SwingTracker *aLT;
   bool hH;
   bool hL;
   double lAH;
   double lAL;
   double tr;
   SLine *c;
   SLine *f;
   double aH;
   double aL;
   Tier *tM;
   Tier *tI;
   Tier *tN;
   double phP;
   double plP;
   double aPhP;
   double aPhB;
   double aPlP;
   double aPlB;
   Eng()
   {
      bH=NULL;
      bL=NULL;
      bD=NULL;
      msLP=NULL;
      msLB=NULL;
      msHP=NULL;
      msHB=NULL;
      mnHB=NULL;
      mnLB=NULL;
      pvHP=NULL;
      pvHB=NULL;
      pvLP=NULL;
      pvLB=NULL;
      hT=NULL;
      lT=NULL;
      aHT=NULL;
      aLT=NULL;
      hH=true;
      hL=true;
      lAH=NA;
      lAL=NA;
      tr=0.0;
      c=NULL;
      f=NULL;
      aH=NA;
      aL=NA;
      tM=NULL;
      tI=NULL;
      tN=NULL;
      phP=NA;
      plP=NA;
      aPhP=NA;
      aPhB=NA;
      aPlP=NA;
      aPlB=NA;
   }
   virtual void Mark();
};
class ZA : public GcObj
{
public:
   ArrD *t;
   ArrD *b;
   ArrD *id;
   ZA()
   {
      t=NULL;
      b=NULL;
      id=NULL;
   }
   virtual void Mark();
};
class ZS : public GcObj
{
public:
   ZA *fu;
   ZA *fd;
   ZA *ou;
   ZA *od;
   ZA *wu;
   ZA *wd;
   bool pU;
   bool pD;
   ZS()
   {
      fu=NULL;
      fd=NULL;
      ou=NULL;
      od=NULL;
      wu=NULL;
      wd=NULL;
      pU=false;
      pD=false;
   }
   virtual void Mark();
};
class Cd : public GcObj
{
public:
   double c;
   double ty;
   double lv;
   bool a;
   string tx;
   double l;
   Cd()
   {
      c=-1.0;
      ty=NA;
      lv=NA;
      a=false;
      tx="";
      l=NA;
   }
   virtual void Mark();
};
class ArrD : public GcObj
{
public:
   double v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   ArrD() { n=0; h=0; cap=0; }
   void   room();
   double at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   double get(double i) { int k=ok(i,"get"); if (k<0) return(NA); return(v[h+k]); }
   void   set(double i,double x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(double x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(double x);
   double pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NA); n--; return(v[h+n]); }
   double shift() { int k=ok(0.0,"shift"); if (k<0) return(NA); h++; n--; return(v[h-1]); }
   double remove(double i);
   double first() { return(get(0.0)); }
   double last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(double a,double b);
   bool   includes(double x) { return(indexof(x)>=0.0); }
   double indexof(double x);
   double lastindexof(double x);
   ArrD *slice(double a,double b);
   ArrD *copy() { return(slice(0.0,(double)n)); }
   ArrD *concat(ArrD *o);
   double vmax();
   double vmin();
   double sum();
   double avg() { if (n<1) return(NA); return(sum()/n); }
   ArrD  *sort_indices(double ord);
   void   sort(double ord=1.0);
   virtual void Mark();
};

class ArrB : public GcObj
{
public:
   bool v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   ArrB() { n=0; h=0; cap=0; }
   void   room();
   bool at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   bool get(double i) { int k=ok(i,"get"); if (k<0) return(false); return(v[h+k]); }
   void   set(double i,bool x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(bool x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(bool x);
   bool pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(false); n--; return(v[h+n]); }
   bool shift() { int k=ok(0.0,"shift"); if (k<0) return(false); h++; n--; return(v[h-1]); }
   bool remove(double i);
   bool first() { return(get(0.0)); }
   bool last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(bool a,bool b);
   bool   includes(bool x) { return(indexof(x)>=0.0); }
   double indexof(bool x);
   double lastindexof(bool x);
   ArrB *slice(double a,double b);
   ArrB *copy() { return(slice(0.0,(double)n)); }
   ArrB *concat(ArrB *o);
   virtual void Mark();
};

class ArrS : public GcObj
{
public:
   string v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   ArrS() { n=0; h=0; cap=0; }
   void   room();
   string at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   string get(double i) { int k=ok(i,"get"); if (k<0) return(""); return(v[h+k]); }
   void   set(double i,string x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(string x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(string x);
   string pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(""); n--; return(v[h+n]); }
   string shift() { int k=ok(0.0,"shift"); if (k<0) return(""); h++; n--; return(v[h-1]); }
   string remove(double i);
   string first() { return(get(0.0)); }
   string last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(string a,string b);
   bool   includes(string x) { return(indexof(x)>=0.0); }
   double indexof(string x);
   double lastindexof(string x);
   ArrS *slice(double a,double b);
   ArrS *copy() { return(slice(0.0,(double)n)); }
   ArrS *concat(ArrS *o);
   virtual void Mark();
};

class Arr_Tier : public GcObj
{
public:
   Tier *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Tier() { n=0; h=0; cap=0; }
   void   room();
   Tier *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Tier *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Tier *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Tier *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Tier *x);
   Tier *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Tier *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Tier *remove(double i);
   Tier *first() { return(get(0.0)); }
   Tier *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Tier *a,Tier *b);
   bool   includes(Tier *x) { return(indexof(x)>=0.0); }
   double indexof(Tier *x);
   double lastindexof(Tier *x);
   Arr_Tier *slice(double a,double b);
   Arr_Tier *copy() { return(slice(0.0,(double)n)); }
   Arr_Tier *concat(Arr_Tier *o);
   virtual void Mark();
};

ArrD *NewArrD(double m,double x);
ArrB *NewArrB(double m,bool x);
ArrS *NewArrS(double m,string x);
Arr_Tier *NewArr_Tier(double m,Tier *x);

void ArrD::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int ArrD::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void ArrD::unshift(double x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
double ArrD::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NA);
   double x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool ArrD::same(double a,double b)
{
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false);
   return(a==b);
}
double ArrD::indexof(double x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double ArrD::lastindexof(double x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
ArrD *ArrD::slice(double a,double b)
{
   ArrD *r=NewArrD(0.0,NA);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
ArrD *ArrD::concat(ArrD *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
double ArrD::vmax()
{
   double r=NA;
   bool   f=false;
   for (int i=0; i<n; i++) { double x=v[h+i]; if (MathIsValidNumber(x) && (!f || x>r)) { r=x; f=true; } }
   return(r);
}
double ArrD::vmin()
{
   double r=NA;
   bool   f=false;
   for (int i=0; i<n; i++) { double x=v[h+i]; if (MathIsValidNumber(x) && (!f || x<r)) { r=x; f=true; } }
   return(r);
}
double ArrD::sum()
{
   double r=0.0;
   for (int i=0; i<n; i++) { double x=v[h+i]; if (MathIsValidNumber(x)) r+=x; }
   return(r);
}
void ArrD::sort(double ord)
{
   for (int i=1; i<n; i++)
   {
      double x=v[h+i];
      int    j=i-1;
      while (j>=0 && (v[h+j]-x)*ord>0.0) { v[h+j+1]=v[h+j]; j--; }
      v[h+j+1]=x;
   }
}
ArrD *ArrD::sort_indices(double ord)
{
   ArrD *r=NewArrD((double)n,0.0);
   for (int i=0; i<n; i++)
   {
      int j=i;
      while (j>0 && (ord>0.0 ? v[h+(int)r.v[j-1]]>v[h+i] : v[h+(int)r.v[j-1]]<v[h+i])) { r.v[j]=r.v[j-1]; j--; }
      r.v[j]=(double)i;
   }
   return(r);
}
void ArrD::Mark()
{
   mk=true;
}
ArrD *NewArrD(double m,double x)
{
   ArrD *r=new ArrD;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void ArrB::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int ArrB::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void ArrB::unshift(bool x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
bool ArrB::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(false);
   bool x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool ArrB::same(bool a,bool b)
{
   return(a==b);
}
double ArrB::indexof(bool x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double ArrB::lastindexof(bool x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
ArrB *ArrB::slice(double a,double b)
{
   ArrB *r=NewArrB(0.0,false);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
ArrB *ArrB::concat(ArrB *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void ArrB::Mark()
{
   mk=true;
}
ArrB *NewArrB(double m,bool x)
{
   ArrB *r=new ArrB;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void ArrS::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int ArrS::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void ArrS::unshift(string x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
string ArrS::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return("");
   string x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool ArrS::same(string a,string b)
{
   return(a==b);
}
double ArrS::indexof(string x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double ArrS::lastindexof(string x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
ArrS *ArrS::slice(double a,double b)
{
   ArrS *r=NewArrS(0.0,"");
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
ArrS *ArrS::concat(ArrS *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void ArrS::Mark()
{
   mk=true;
}
ArrS *NewArrS(double m,string x)
{
   ArrS *r=new ArrS;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}
ArrS *SSplit(string s,string sep)
{
   ArrS *r=NewArrS(0.0,"");
   int   p=0,m=StringLen(sep);
   while (true)
   {
      int k=StringFind(s,sep,p);
      if (k<0) { r.push(StringSubstr(s,p)); return(r); }
      r.push(k>p ? StringSubstr(s,p,k-p) : "");
      p=k+m;
   }
   return(r);
}


void Arr_Tier::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Tier::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Tier::unshift(Tier *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Tier *Arr_Tier::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Tier *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Tier::same(Tier *a,Tier *b)
{
   return(a==b);
}
double Arr_Tier::indexof(Tier *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Tier::lastindexof(Tier *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Tier *Arr_Tier::slice(double a,double b)
{
   Arr_Tier *r=NewArr_Tier(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Tier *Arr_Tier::concat(Arr_Tier *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Tier::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Tier *NewArr_Tier(double m,Tier *x)
{
   Arr_Tier *r=new Arr_Tier;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}

//+------------------------------------------------------------------+
//| RUNTIME: the orders and trades of the strategy                    |
//+------------------------------------------------------------------+
struct PEnt { string id; int d; double q,lim; long sq; ulong tk; double snt; int bad; };
struct PExt { string id,fr; double sl,tp; };
struct PCls { string id,cm; };
struct PTrd { string id,xid; int d; double q,px,xpx,pnl; long bar,xbar; ulong tk; double sl,tp; long t0; };
class Book
{
public:
   double cap,net,comm;
   bool   count;               // count the profit of worked out trades (tests); the EA counts only real deals
   bool   live;
   int    pyr;
   long   seq;
   double lastc;
   PEnt   en[];
   PExt   ex[];
   PCls   cl[];
   PTrd   op[];
   PTrd   cd[];
   int    nE,nX,nC,nO,nD;
   Book() { Reset(); }
   void   Reset() { cap=10000.0; net=0.0; comm=0.0; count=false; live=false; pyr=20; seq=0; lastc=0.0; nE=0; nX=0; nC=0; nO=0; nD=0; }
   int    FindE(string id) { for (int i=0; i<nE; i++) if (en[i].id==id) return(i); return(-1); }
   int    FindX(string id) { for (int i=0; i<nX; i++) if (ex[i].id==id) return(i); return(-1); }
   int    FindO(string id) { for (int i=0; i<nO; i++) if (op[i].id==id) return(i); return(-1); }
   int    ExitOf(string fr) { for (int i=0; i<nX; i++) if (ex[i].fr==fr) return(i); return(-1); }
   void   DelE(int k) { for (int i=k; i<nE-1; i++) en[i]=en[i+1]; nE--; }
   void   DelX(int k) { for (int i=k; i<nX-1; i++) ex[i]=ex[i+1]; nX--; }
   void   DelO(int k) { for (int i=k; i<nO-1; i++) op[i]=op[i+1]; nO--; }
   void   Entry(string id,double d,double q,double lim,double stp);
   void   Exit(string id,string fr,double sl,double tp);
   void   Close(string id,string cm);
   void   Cancel(string id);
   double NOpen() { return((double)nO); }
   double NClosed() { return((double)nD); }
   double Pos() { double s=0.0; for (int i=0; i<nO; i++) s+=op[i].d*op[i].q; return(s); }
   double Equity() { double s=cap+net; for (int i=0; i<nO; i++) s+=op[i].d*op[i].q*(b_close-op[i].px)*b_fx; return(s); }
   string O_entry_id(double i) { return(op[(int)i].id); }
   double O_entry_price(double i) { return(op[(int)i].px); }
   double O_size(double i) { return(op[(int)i].d*op[(int)i].q); }
   double O_entry_bar_index(double i) { return((double)op[(int)i].bar); }
   string C_entry_id(double i) { return(cd[(int)i].id); }
   string C_exit_id(double i) { return(cd[(int)i].xid); }
   double C_entry_price(double i) { return(cd[(int)i].px); }
   double C_exit_price(double i) { return(cd[(int)i].xpx); }
   double C_profit(double i) { return(cd[(int)i].pnl); }
   double C_size(double i) { return(cd[(int)i].d*cd[(int)i].q); }
   void   Open(string id,int d,double q,double px,ulong tk);
   void   CloseT(int k,double px,string xid,double pnl);
   void   Virt(int k,double px,string xid) { CloseT(k,px,xid,count ? op[k].d*(px-op[k].px)*op[k].q-2.0*comm*op[k].q : 0.0); }
   void   FillE(int k,double px);
   void   Seg(double a,double b,bool atOpen);
   void   Bar(double o,double h,double l,double c);
};
Book bk;
void Book::Entry(string id,double d,double q,double lim,double stp)
{
   if (IsNa(q) || q<=0.0) { RtErr("order "+id+": size "+TS(q)); return; }
   if (!IsNa(stp)) { RtErr("stop entry orders are not used"); return; }
   int k=FindE(id);
   if (k<0)
   {
      k=nE++;
      if (ArraySize(en)<nE) ArrayResize(en,nE+16);
      en[k].id=id; en[k].tk=0; en[k].snt=NA; en[k].bad=0;
   }
   seq++;
   en[k].d=(d>0.0 ? 1 : -1); en[k].q=q; en[k].lim=lim; en[k].sq=seq;
}
void Book::Exit(string id,string fr,double sl,double tp)
{
   int k=FindX(id);
   if (k<0)
   {
      k=nX++;
      if (ArraySize(ex)<nX) ArrayResize(ex,nX+16);
      ex[k].id=id;
   }
   ex[k].fr=fr; ex[k].sl=sl; ex[k].tp=tp;
}
void Book::Close(string id,string cm)
{
   int k=nC++;
   if (ArraySize(cl)<nC) ArrayResize(cl,nC+16);
   cl[k].id=id; cl[k].cm=cm;
}
void Book::Cancel(string id)
{
   int k=FindE(id);
   if (k>=0) DelE(k);
   k=FindX(id);
   if (k>=0) DelX(k);
}
void Book::Open(string id,int d,double q,double px,ulong tk)
{
   int k=nO++;
   if (ArraySize(op)<nO) ArrayResize(op,nO+16);
   op[k].id=id; op[k].xid=""; op[k].d=d; op[k].q=q; op[k].px=px; op[k].xpx=NA; op[k].pnl=0.0; op[k].bar=(long)b_index; op[k].xbar=0; op[k].tk=tk;
   op[k].sl=NA; op[k].tp=NA; op[k].t0=0;
}
void Book::CloseT(int k,double px,string xid,double pnl)
{
   int j=nD++;
   if (ArraySize(cd)<nD) ArrayResize(cd,nD+1024);
   cd[j]=op[k];
   cd[j].xid=xid; cd[j].xpx=px; cd[j].xbar=(long)b_index; cd[j].pnl=pnl;
   net+=pnl;
   DelO(k);
}
void Book::FillE(int k,double px)
{
   PEnt e=en[k];
   DelE(k);
   double p=Pos();
   if (p!=0.0 && ((p>0.0)!=(e.d==1))) while (nO>0) Virt(0,px,"reverse");
   int s=0;
   for (int i=0; i<nO; i++) if (op[i].d==e.d) s++;
   if (s>=pyr) return;
   Open(e.id,e.d,e.q,px,0);
}
void Book::Seg(double a,double b,bool atOpen)
{
   while (true)
   {
      int    bi=-1,bt=-1,bx=-1;
      double bd=0.0,bp=0.0;
      for (int i=0; i<nE; i++)
      {
         if (IsNa(en[i].lim)) continue;
         double lm=en[i].lim;
         bool   hit=(atOpen ? (en[i].d==1 ? b<=lm : b>=lm) : (en[i].d==1 ? (b<=lm && lm<=a) : (a<=lm && lm<=b)));
         double ds=(atOpen ? 0.0 : MathAbs(lm-a));
         if (hit && (bi<0 || ds<bd)) { bi=i; bd=ds; bp=(atOpen ? b : lm); }
      }
      for (int t=0; t<nO; t++)
         for (int j=0; j<nX; j++)
         {
            if (ex[j].fr!=op[t].id) continue;
            for (int w=0; w<2; w++)
            {
               double lv=(w==0 ? ex[j].sl : ex[j].tp);
               if (IsNa(lv)) continue;
               bool   dn=((op[t].d==1)==(w==0));
               bool   hit=(atOpen ? (dn ? b<=lv : b>=lv) : (dn ? (b<=lv && lv<=a) : (a<=lv && lv<=b)));
               double ds=(atOpen ? 0.0 : MathAbs(lv-a));
               if (hit && ((bi<0 && bt<0) || ds<bd)) { bi=-1; bt=t; bx=j; bd=ds; bp=(atOpen ? b : lv); }
            }
         }
      if (bi<0 && bt<0) return;
      if (bi>=0) FillE(bi,bp);
      else { string x=ex[bx].id; Virt(bt,bp,x); int k=FindX(x); if (k>=0) DelX(k); }
      if (!atOpen) a=bp;
   }
}
// one candle: the orders made at the close of the candle before, along open . nearer of high / low . the other . close
void Book::Bar(double o,double h,double l,double c)
{
   for (int i=0; i<nC; i++)
      for (int t=0; t<nO;) { if (op[t].id==cl[i].id) Virt(t,o,"close"); else t++; }
   nC=0;
   while (true)
   {
      int k=-1;
      for (int i=0; i<nE; i++) if (IsNa(en[i].lim) && (k<0 || en[i].sq<en[k].sq)) k=i;
      if (k<0) break;
      FillE(k,o);
   }
   bool   hf=(h-o)<(o-l);
   double p1=(hf ? h : l), p2=(hf ? l : h);
   Seg(lastc>0.0 ? lastc : o,o,true);
   Seg(o,p1,false);
   Seg(p1,p2,false);
   Seg(p2,c,false);
   lastc=c;
}

//+------------------------------------------------------------------+
//| STRATEGY: variables                                              |
//+------------------------------------------------------------------+
bool g_xRev=false;
string g_xTgt="";
bool g_xFcOn=false;
string g_xFcT="";
bool g_xFriOn=false;
string g_xFriT="";
string g_xRkM="";
double g_xRkA=0.0;
double g_xRkP=0.0;
double g_xCs=0.0;
double g_xStep=0.0;
double g_xLev=0.0;
string g_xRcM="";
double g_xSplit=0.0;
bool g_xCapOn=false;
double g_xCap=0.0;
string g_xCapM="";
bool g_xFlOn=false;
double g_xFlMost=0.0;
double g_xFlLock=0.0;
double g_xFlPct=0.0;
bool g_xPsOn=false;
double g_xPsN=0.0;
double g_xPsD=0.0;
bool g_xDlOn=false;
double g_xDlA=0.0;
bool g_uM=false;
bool g_uI=false;
bool g_uN=false;
bool g_altMode=false;
bool g_sgOn=false;
double g_sgPt=0.0;
bool g_sgOnly=false;
double g_lvPct=0.0;
bool g_ctOn=false;
double g_ctPt=0.0;
bool g_hpOn=false;
double g_hpPt=0.0;
bool g_hpEarly=false;
bool g_pbOn=false;
double g_pbPt=0.0;
bool g_pbTp50=false;
double g_poiWin=0.0;
string g_grMode="";
double g_ofMin=0.0;
bool g_dpOn=false;
double g_dpPt=0.0;
bool g_haOn=false;
double g_haPt=0.0;
bool g_p0On=false;
double g_p0Pt=0.0;
bool g_p1On=false;
double g_p1Pt=0.0;
bool g_p2On=false;
double g_p2Pt=0.0;
bool g_p3On=false;
double g_p3Pt=0.0;
bool g_p4On=false;
double g_p4Pt=0.0;
bool g_p5On=false;
double g_p5Pt=0.0;
string g_dMode="";
bool g_oSymOn=false;
string g_oSym="";
string g_ltfIn="";
string g_splitIn="";
double g_aLen=0.0;
double g_atLen=0.0;
bool g_spOn=false;
double g_spX=0.0;
double g_spPt=0.0;
bool g_spMu=false;
bool g_abOn=false;
double g_abX=0.0;
double g_abR=0.0;
double g_abPt=0.0;
bool g_abMu=false;
bool g_exOn=false;
double g_exN=0.0;
double g_exLook=0.0;
double g_exGap=0.0;
string g_exCmp="";
double g_exPt=0.0;
bool g_exMu=false;
bool g_sdOn=false;
double g_sdP=0.0;
double g_sdPt=0.0;
bool g_sdMu=false;
string g_cvR="";
bool g_dvOn=false;
double g_pvL=0.0;
double g_pvR=0.0;
double g_pvMax=0.0;
double g_dvPt=0.0;
bool g_dvMu=false;
bool g_stOn=false;
double g_stX=0.0;
double g_stLook=0.0;
double g_stC=0.0;
double g_stPt=0.0;
bool g_stMu=false;
bool g_evOn=false;
double g_evX=0.0;
double g_evR=0.0;
double g_evPt=0.0;
bool g_evMu=false;
bool g_nsOn=false;
double g_nsR=0.0;
double g_nsPt=0.0;
bool g_nsMu=false;
bool g_flOn=false;
double g_flP=0.0;
double g_flPt=0.0;
bool g_flMu=false;
bool g_skOn=false;
double g_skN=0.0;
double g_skP=0.0;
double g_skPt=0.0;
bool g_skMu=false;
bool g_mfOn=false;
double g_mfLen=0.0;
double g_mfPt=0.0;
bool g_mfMu=false;
bool g_obOn=false;
double g_obPt=0.0;
bool g_obMu=false;
bool g_rsOn=false;
double g_rsLen=0.0;
double g_rsPt=0.0;
bool g_rsMu=false;
bool g_kzOn=false;
bool g_kzA=false;
bool g_kzL=false;
bool g_kzN=false;
bool g_kzC=false;
bool g_nwOn=false;
double g_nwB=0.0;
double g_nwAft=0.0;
bool g_nwAuto=false;
bool g_nw1On=false;
string g_nw1T="";
bool g_nw2On=false;
string g_nw2T="";
bool g_nw3On=false;
string g_nw3T="";
bool g_atOn=false;
double g_atBig=0.0;
double g_atDead=0.0;
bool g_ssOn=false;
string g_ssWin="";
bool g_dMon=false;
bool g_dTue=false;
bool g_dWed=false;
bool g_dThu=false;
bool g_dFri=false;
bool g_dSat=false;
bool g_dSun=false;
string g_scMode="";
double g_scMin=0.0;
double g_scWin=0.0;
bool g_nrOn=false;
double g_nrN=0.0;
bool g_nrOpp=false;
bool g_hbOn=false;
string g_hbTf="";
double g_hbLen=0.0;
double g_hbPt=0.0;
bool g_hbMu=false;
string g_bfU="";
double g_bfV=0.0;
double g_pipIn=0.0;
double g_tpN=0.0;
double g_tp1R=0.0;
double g_tp2R=0.0;
double g_tp3R=0.0;
double g_tp4R=0.0;
string g_gX1="";
string g_gX2="";
string g_gX3="";
string g_gX4="";
string g_gX5="";
string g_gS1="";
string g_gS2="";
string g_gS3="";
string g_gA="";
string g_g22="";
string g_g23="";
string g_g24="";
string g_g25="";
string g_g26="";
string g_g27="";
string g_g28="";
string g_g29="";
string g_g30="";
string g_g31="";
string g_g32="";
string g_g33="";
string g_g34="";
string g_g35="";
string g_g36="";
string g_g37="";
string g_g38="";
string g_g39="";
string g_g40="";
string g_gI="";
string g_gH="";
string g_gJ="";
string g_gK="";
string g_NY="";
string g_IST="";
double g_chS=0.0;
string g_datS="";
string g_ltfSel="";
bool g_sameTf=false;
string g_ltfUse="";
double g_vSeen=0.0;
double g_dlL=0.0;
double g_vvL=0.0;
ArrD *g_aO=NULL;
ArrD *g_aH=NULL;
ArrD *g_aL=NULL;
ArrD *g_aC=NULL;
ArrD *g_aT=NULL;
ArrD *g_aV=NULL;
double g_dq=0.0;
double g_dl=0.0;
double g_vv=0.0;
bool g_hasF=false;
double g_pct=0.0;
bool g_conf=false;
double g_cO=0.0;
double g_cH=0.0;
double g_cL=0.0;
double g_cC=0.0;
double g_cI=0.0;
string g_HTF="";
Hx *g_xH=NULL;
Hx *g_xE=NULL;
Hx *g_xD=NULL;
Hx *g_xW=NULL;
Hx *g_xM=NULL;
Eng *g_eH=NULL;
double g_nH=0.0;
double g_hE=0.0;
ArrD *g_pO=NULL;
ArrD *g_pH=NULL;
ArrD *g_pL=NULL;
ArrD *g_pC=NULL;
Tier *g_tH=NULL;
double g_qTr=0.0;
double g_qS=0.0;
double g_qX=0.0;
double g_qh1=0.0;
double g_ql1=0.0;
double g_qh3=0.0;
double g_ql3=0.0;
double g_qo3=0.0;
double g_qc3=0.0;
Eng *g_eC=NULL;
ArrD *g_lvPrev=NULL;
double g_rng=0.0;
Sq *g_q1=NULL;
Sq *g_q2=NULL;
Sq *g_q3=NULL;
Sq *g_q4=NULL;
Sq *g_q5=NULL;
Sq *g_q6=NULL;
Sq *g_q7=NULL;
Sq *g_q8=NULL;
Sq *g_q9=NULL;
Sq *g_q10=NULL;
Sq *g_q11=NULL;
Sq *g_q12=NULL;
Sq *g_q13=NULL;
Rm *g_r1=NULL;
Rm *g_r2=NULL;
Rm *g_r3=NULL;
double g_avV0=0.0;
double g_avV=0.0;
double g_avR0=0.0;
double g_avR=0.0;
double g_atrV=0.0;
double g_atrAvg=0.0;
double g_dKD=0.0;
bool g_dNw=false;
double g_wdM=0.0;
bool g_wNw=false;
bool g_cvRst=false;
double g_cvd=0.0;
double g_cvId=0.0;
double g_vz=0.0;
double g_hc3=0.0;
double g_mfUp=0.0;
double g_mfDn=0.0;
double g_mfi=0.0;
double g_chg=0.0;
double g_obv=0.0;
double g_rUp=0.0;
double g_rDn=0.0;
double g_rsi=0.0;
bool g_c0=false;
bool g_b0=false;
bool g_s0=false;
bool g_c1=false;
bool g_b1=false;
bool g_s1=false;
double g_exLo0=0.0;
bool g_nLo=false;
double g_exHi0=0.0;
bool g_nHi=false;
ArrD *g_eLv=NULL;
ArrD *g_eLd=NULL;
ArrD *g_eHv=NULL;
ArrD *g_eHd=NULL;
double g_eLb=0.0;
double g_eHb=0.0;
bool g_b2=false;
bool g_s2=false;
bool g_b3=false;
bool g_s3=false;
double g_pLo=0.0;
double g_pHi=0.0;
double g_cvP=0.0;
double g_idP=0.0;
bool g_hfP=false;
double g_mfP=0.0;
double g_obP=0.0;
double g_rsP=0.0;
double g_lP=0.0;
double g_lB=0.0;
double g_lCv=0.0;
double g_lId=0.0;
bool g_lHf=false;
double g_lMf=0.0;
double g_lOb=0.0;
double g_lRs=0.0;
double g_hP=0.0;
double g_hB=0.0;
double g_hCv=0.0;
double g_hId=0.0;
bool g_hHf=false;
double g_hMf=0.0;
double g_hOb=0.0;
double g_hRs=0.0;
bool g_b4=false;
bool g_s4=false;
bool g_b11=false;
bool g_s11=false;
bool g_b12=false;
bool g_s12=false;
bool g_b13=false;
bool g_s13=false;
double g_loC=0.0;
double g_hiC=0.0;
double g_loS=0.0;
double g_hiS=0.0;
double g_svL=0.0;
double g_svLb=0.0;
double g_svH=0.0;
double g_svHb=0.0;
bool g_b5=false;
bool g_s5=false;
bool g_c6=false;
bool g_b6=false;
bool g_s6=false;
bool g_c7=false;
bool g_b7=false;
bool g_s7=false;
bool g_b8=false;
bool g_s8=false;
double g_skB=0.0;
double g_skS=0.0;
bool g_b9=false;
bool g_s9=false;
bool g_b10=false;
bool g_s10=false;
bool g_b14=false;
bool g_s14=false;
bool g_inA=false;
bool g_inL=false;
bool g_inN=false;
bool g_inC=false;
bool g_kzOk=false;
double g_nyD=0.0;
double g_nyW=0.0;
double g_bDay=0.0;
bool g_wkd=false;
double g_ny0=0.0;
double g_t830=0.0;
double g_t1000=0.0;
bool g_autoHit=false;
bool g_newsBlk=false;
bool g_atBlk=false;
double g_dI=0.0;
bool g_dayOk=false;
bool g_ssBlk=false;
bool g_fOk=false;
ZS *g_zC=NULL;
ZS *g_zH=NULL;
bool g_zCfb=false;
bool g_zCfs=false;
bool g_zCob=false;
bool g_zCos=false;
bool g_zHfb=false;
bool g_zHfs=false;
bool g_zHob=false;
bool g_zHos=false;
ArrD *g_swH=NULL;
ArrD *g_swL=NULL;
bool g_swU=false;
bool g_swD=false;
ArrD *g_dwm=NULL;
ArrD *g_plV=NULL;
bool g_dwU=false;
bool g_dwD=false;
ArrD *g_eqH=NULL;
ArrD *g_eqL=NULL;
double g_eqHp=0.0;
double g_eqHb=0.0;
double g_eqLp=0.0;
double g_eqLb=0.0;
bool g_eqU=false;
bool g_eqD=false;
ArrS *g_PN=NULL;
ArrB *g_PO=NULL;
ArrD *g_PP=NULL;
ArrD *g_lpB=NULL;
ArrD *g_lpS=NULL;
ArrB *g_poB=NULL;
ArrB *g_poS=NULL;
double g_hL5=0.0;
bool g_hpArmB=false;
bool g_hpArmS=false;
ArrD *g_lgB=NULL;
ArrD *g_pbB=NULL;
ArrD *g_dpB=NULL;
ArrB *g_hpA=NULL;
ArrD *g_hpD=NULL;
ArrD *g_hpT=NULL;
ArrD *g_hpW=NULL;
ArrD *g_tPb=NULL;
Cd *g_cdB=NULL;
Cd *g_cdS=NULL;
Arr_Tier *g_TR=NULL;
ArrB *g_UT=NULL;
bool g_mEv=false;
bool g_iEv=false;
ArrS *g_NM=NULL;
ArrB *g_ON=NULL;
ArrD *g_PT=NULL;
ArrB *g_MU=NULL;
ArrD *g_lastB=NULL;
ArrD *g_lastS=NULL;
ArrB *g_bA=NULL;
ArrB *g_sA=NULL;
bool g_allM=false;
double g_scB=0.0;
double g_scS=0.0;
double g_scMx=0.0;
double g_ofB=0.0;
double g_ofS=0.0;
bool g_okB=false;
bool g_okS=false;
string g_txB="";
string g_txS="";
double g_ctxMx=0.0;
double g_mx=0.0;
double g_toB=0.0;
double g_toS=0.0;
bool g_sigB=false;
bool g_sigS=false;
double g_lsB=0.0;
double g_lsS=0.0;
double g_pipSz=0.0;
ArrD *g_tpR=NULL;
double g_xEqHi=0.0;
double g_xRef=0.0;
double g_xNc=0.0;
double g_xRun=0.0;
double g_xPause=0.0;
bool g_xPauseToday=false;
double g_xDay0=0.0;
double g_xUid=0.0;
double g_xLs=0.0;
double g_xSide=0.0;
double g_xEq=0.0;
double g_xDk=0.0;
double g_xDkL=0.0;
bool g_xNewDay=false;
double g_xBase=0.0;
double g_xCar=0.0;
double g_xRisk=0.0;
double g_xFloor=0.0;
bool g_xFlBlk=false;
bool g_xDlBlk=false;
double g_xFcM=0.0;
double g_xMo=0.0;
double g_xMc=0.0;
bool g_xFc=false;
double g_xFrM=0.0;
double g_xNyC=0.0;
bool g_xFri=false;
bool g_xBlk=false;
double g_xPos=0.0;
Hist h_avV0;
Hist h_avR0;
Hist h_close;
Hist h_dKD;
Hist h_wdM;
Hist h_time;
Hist h_hc3;
Hist h_atrV;
Hist h_exLo0;
Hist h_exHi0;
Hist h_cvd;
Hist h_cvId;
Hist h_hasF;
Hist h_mfi;
Hist h_obv;
Hist h_rsi;
Hist h_vv;
Hist h_pct;
Hist h_nyD;
Hist h_high;
Hist h_low;
Hist h_open;
void Sq::Mark()
{
   mk=true;
   if (a!=NULL && !a.mk) a.Mark();
}
void Rm::Mark()
{
   mk=true;
}
void Hx::Mark()
{
   mk=true;
   if (em!=NULL && !em.mk) em.Mark();
}
void SLine::Mark()
{
   mk=true;
}
void SwingTracker::Mark()
{
   mk=true;
}
void TLvl::Mark()
{
   mk=true;
}
void Tier::Mark()
{
   mk=true;
   if (c!=NULL && !c.mk) c.Mark();
   if (f!=NULL && !f.mk) f.Mark();
}
void Eng::Mark()
{
   mk=true;
   if (bH!=NULL && !bH.mk) bH.Mark();
   if (bL!=NULL && !bL.mk) bL.Mark();
   if (bD!=NULL && !bD.mk) bD.Mark();
   if (msLP!=NULL && !msLP.mk) msLP.Mark();
   if (msLB!=NULL && !msLB.mk) msLB.Mark();
   if (msHP!=NULL && !msHP.mk) msHP.Mark();
   if (msHB!=NULL && !msHB.mk) msHB.Mark();
   if (mnHB!=NULL && !mnHB.mk) mnHB.Mark();
   if (mnLB!=NULL && !mnLB.mk) mnLB.Mark();
   if (pvHP!=NULL && !pvHP.mk) pvHP.Mark();
   if (pvHB!=NULL && !pvHB.mk) pvHB.Mark();
   if (pvLP!=NULL && !pvLP.mk) pvLP.Mark();
   if (pvLB!=NULL && !pvLB.mk) pvLB.Mark();
   if (hT!=NULL && !hT.mk) hT.Mark();
   if (lT!=NULL && !lT.mk) lT.Mark();
   if (aHT!=NULL && !aHT.mk) aHT.Mark();
   if (aLT!=NULL && !aLT.mk) aLT.Mark();
   if (c!=NULL && !c.mk) c.Mark();
   if (f!=NULL && !f.mk) f.Mark();
   if (tM!=NULL && !tM.mk) tM.Mark();
   if (tI!=NULL && !tI.mk) tI.Mark();
   if (tN!=NULL && !tN.mk) tN.Mark();
}
void ZA::Mark()
{
   mk=true;
   if (t!=NULL && !t.mk) t.Mark();
   if (b!=NULL && !b.mk) b.Mark();
   if (id!=NULL && !id.mk) id.Mark();
}
void ZS::Mark()
{
   mk=true;
   if (fu!=NULL && !fu.mk) fu.Mark();
   if (fd!=NULL && !fd.mk) fd.Mark();
   if (ou!=NULL && !ou.mk) ou.Mark();
   if (od!=NULL && !od.mk) od.Mark();
   if (wu!=NULL && !wu.mk) wu.Mark();
   if (wd!=NULL && !wd.mk) wd.Mark();
}
void Cd::Mark()
{
   mk=true;
}
ArrD *Pick_ArrD(bool c, ArrD *a, ArrD *b) { if (c) return(a); return(b); }
Cd *Pick_Cd(bool c, Cd *a, Cd *b) { if (c) return(a); return(b); }
Hx *Pick_Hx(bool c, Hx *a, Hx *b) { if (c) return(a); return(b); }
TLvl *Pick_TLvl(bool c, TLvl *a, TLvl *b) { if (c) return(a); return(b); }
Sq *New_Sq_1(ArrD *p_a)
{
   Sq *o_=new Sq;
   GcAdd(o_);
   o_.a=p_a;
   return(o_);
}
Hx *New_Hx_1(string p_tf, Rm *p_em)
{
   Hx *o_=new Hx;
   GcAdd(o_);
   o_.tf=p_tf;
   o_.em=p_em;
   return(o_);
}
Rm *New_Rm_1()
{
   Rm *o_=new Rm;
   GcAdd(o_);
   return(o_);
}
SLine *New_SLine_1(double p_x1, double p_price, double p_sid, double p_born, double p_swpP, double p_swpB, double p_refP, double p_idmP, double p_idmB, bool p_idmHit, bool p_swpT)
{
   SLine *o_=new SLine;
   GcAdd(o_);
   o_.x1=p_x1;
   o_.price=p_price;
   o_.sid=p_sid;
   o_.born=p_born;
   o_.swpP=p_swpP;
   o_.swpB=p_swpB;
   o_.refP=p_refP;
   o_.idmP=p_idmP;
   o_.idmB=p_idmB;
   o_.idmHit=p_idmHit;
   o_.swpT=p_swpT;
   return(o_);
}
Tier *New_Tier_1(double p_tr, double p_anc, TLvl *p_c, TLvl *p_f, double p_eu, double p_ed, double p_hi, double p_lo, bool p_sg)
{
   Tier *o_=new Tier;
   GcAdd(o_);
   o_.tr=p_tr;
   o_.anc=p_anc;
   o_.c=p_c;
   o_.f=p_f;
   o_.eu=p_eu;
   o_.ed=p_ed;
   o_.hi=p_hi;
   o_.lo=p_lo;
   o_.sg=p_sg;
   return(o_);
}
TLvl *New_TLvl_1()
{
   TLvl *o_=new TLvl;
   GcAdd(o_);
   return(o_);
}
Eng *New_Eng_1(ArrD *p_bH, ArrD *p_bL, ArrD *p_bD, ArrD *p_msLP, ArrD *p_msLB, ArrD *p_msHP, ArrD *p_msHB, ArrD *p_mnHB, ArrD *p_mnLB, ArrD *p_pvHP, ArrD *p_pvHB, ArrD *p_pvLP, ArrD *p_pvLB, SwingTracker *p_hT, SwingTracker *p_lT, SwingTracker *p_aHT, SwingTracker *p_aLT, Tier *p_tM, Tier *p_tI, Tier *p_tN)
{
   Eng *o_=new Eng;
   GcAdd(o_);
   o_.bH=p_bH;
   o_.bL=p_bL;
   o_.bD=p_bD;
   o_.msLP=p_msLP;
   o_.msLB=p_msLB;
   o_.msHP=p_msHP;
   o_.msHB=p_msHB;
   o_.mnHB=p_mnHB;
   o_.mnLB=p_mnLB;
   o_.pvHP=p_pvHP;
   o_.pvHB=p_pvHB;
   o_.pvLP=p_pvLP;
   o_.pvLB=p_pvLB;
   o_.hT=p_hT;
   o_.lT=p_lT;
   o_.aHT=p_aHT;
   o_.aLT=p_aLT;
   o_.tM=p_tM;
   o_.tI=p_tI;
   o_.tN=p_tN;
   return(o_);
}
SwingTracker *New_SwingTracker_1(bool p_isHigh, double p_potential, double p_potentialBar, double p_count, double p_refLevel, bool p_swept)
{
   SwingTracker *o_=new SwingTracker;
   GcAdd(o_);
   o_.isHigh=p_isHigh;
   o_.potential=p_potential;
   o_.potentialBar=p_potentialBar;
   o_.count=p_count;
   o_.refLevel=p_refLevel;
   o_.swept=p_swept;
   return(o_);
}
ZA *New_ZA_1(ArrD *p_t, ArrD *p_b, ArrD *p_id)
{
   ZA *o_=new ZA;
   GcAdd(o_);
   o_.t=p_t;
   o_.b=p_b;
   o_.id=p_id;
   return(o_);
}
ZS *New_ZS_1(ZA *p_fu, ZA *p_fd, ZA *p_ou, ZA *p_od, ZA *p_wu, ZA *p_wd)
{
   ZS *o_=new ZS;
   GcAdd(o_);
   o_.fu=p_fu;
   o_.fd=p_fd;
   o_.ou=p_ou;
   o_.od=p_od;
   o_.wu=p_wu;
   o_.wd=p_wd;
   return(o_);
}
Cd *New_Cd_1()
{
   Cd *o_=new Cd;
   GcAdd(o_);
   return(o_);
}
void GcRoots()
{
   if (g_aO!=NULL && !g_aO.mk) g_aO.Mark();
   if (g_aH!=NULL && !g_aH.mk) g_aH.Mark();
   if (g_aL!=NULL && !g_aL.mk) g_aL.Mark();
   if (g_aC!=NULL && !g_aC.mk) g_aC.Mark();
   if (g_aT!=NULL && !g_aT.mk) g_aT.Mark();
   if (g_aV!=NULL && !g_aV.mk) g_aV.Mark();
   if (g_xH!=NULL && !g_xH.mk) g_xH.Mark();
   if (g_xE!=NULL && !g_xE.mk) g_xE.Mark();
   if (g_xD!=NULL && !g_xD.mk) g_xD.Mark();
   if (g_xW!=NULL && !g_xW.mk) g_xW.Mark();
   if (g_xM!=NULL && !g_xM.mk) g_xM.Mark();
   if (g_eH!=NULL && !g_eH.mk) g_eH.Mark();
   if (g_pO!=NULL && !g_pO.mk) g_pO.Mark();
   if (g_pH!=NULL && !g_pH.mk) g_pH.Mark();
   if (g_pL!=NULL && !g_pL.mk) g_pL.Mark();
   if (g_pC!=NULL && !g_pC.mk) g_pC.Mark();
   if (g_tH!=NULL && !g_tH.mk) g_tH.Mark();
   if (g_eC!=NULL && !g_eC.mk) g_eC.Mark();
   if (g_lvPrev!=NULL && !g_lvPrev.mk) g_lvPrev.Mark();
   if (g_q1!=NULL && !g_q1.mk) g_q1.Mark();
   if (g_q2!=NULL && !g_q2.mk) g_q2.Mark();
   if (g_q3!=NULL && !g_q3.mk) g_q3.Mark();
   if (g_q4!=NULL && !g_q4.mk) g_q4.Mark();
   if (g_q5!=NULL && !g_q5.mk) g_q5.Mark();
   if (g_q6!=NULL && !g_q6.mk) g_q6.Mark();
   if (g_q7!=NULL && !g_q7.mk) g_q7.Mark();
   if (g_q8!=NULL && !g_q8.mk) g_q8.Mark();
   if (g_q9!=NULL && !g_q9.mk) g_q9.Mark();
   if (g_q10!=NULL && !g_q10.mk) g_q10.Mark();
   if (g_q11!=NULL && !g_q11.mk) g_q11.Mark();
   if (g_q12!=NULL && !g_q12.mk) g_q12.Mark();
   if (g_q13!=NULL && !g_q13.mk) g_q13.Mark();
   if (g_r1!=NULL && !g_r1.mk) g_r1.Mark();
   if (g_r2!=NULL && !g_r2.mk) g_r2.Mark();
   if (g_r3!=NULL && !g_r3.mk) g_r3.Mark();
   if (g_eLv!=NULL && !g_eLv.mk) g_eLv.Mark();
   if (g_eLd!=NULL && !g_eLd.mk) g_eLd.Mark();
   if (g_eHv!=NULL && !g_eHv.mk) g_eHv.Mark();
   if (g_eHd!=NULL && !g_eHd.mk) g_eHd.Mark();
   if (g_zC!=NULL && !g_zC.mk) g_zC.Mark();
   if (g_zH!=NULL && !g_zH.mk) g_zH.Mark();
   if (g_swH!=NULL && !g_swH.mk) g_swH.Mark();
   if (g_swL!=NULL && !g_swL.mk) g_swL.Mark();
   if (g_dwm!=NULL && !g_dwm.mk) g_dwm.Mark();
   if (g_plV!=NULL && !g_plV.mk) g_plV.Mark();
   if (g_eqH!=NULL && !g_eqH.mk) g_eqH.Mark();
   if (g_eqL!=NULL && !g_eqL.mk) g_eqL.Mark();
   if (g_PN!=NULL && !g_PN.mk) g_PN.Mark();
   if (g_PO!=NULL && !g_PO.mk) g_PO.Mark();
   if (g_PP!=NULL && !g_PP.mk) g_PP.Mark();
   if (g_lpB!=NULL && !g_lpB.mk) g_lpB.Mark();
   if (g_lpS!=NULL && !g_lpS.mk) g_lpS.Mark();
   if (g_poB!=NULL && !g_poB.mk) g_poB.Mark();
   if (g_poS!=NULL && !g_poS.mk) g_poS.Mark();
   if (g_lgB!=NULL && !g_lgB.mk) g_lgB.Mark();
   if (g_pbB!=NULL && !g_pbB.mk) g_pbB.Mark();
   if (g_dpB!=NULL && !g_dpB.mk) g_dpB.Mark();
   if (g_hpA!=NULL && !g_hpA.mk) g_hpA.Mark();
   if (g_hpD!=NULL && !g_hpD.mk) g_hpD.Mark();
   if (g_hpT!=NULL && !g_hpT.mk) g_hpT.Mark();
   if (g_hpW!=NULL && !g_hpW.mk) g_hpW.Mark();
   if (g_tPb!=NULL && !g_tPb.mk) g_tPb.Mark();
   if (g_cdB!=NULL && !g_cdB.mk) g_cdB.Mark();
   if (g_cdS!=NULL && !g_cdS.mk) g_cdS.Mark();
   if (g_TR!=NULL && !g_TR.mk) g_TR.Mark();
   if (g_UT!=NULL && !g_UT.mk) g_UT.Mark();
   if (g_NM!=NULL && !g_NM.mk) g_NM.Mark();
   if (g_ON!=NULL && !g_ON.mk) g_ON.Mark();
   if (g_PT!=NULL && !g_PT.mk) g_PT.Mark();
   if (g_MU!=NULL && !g_MU.mk) g_MU.Mark();
   if (g_lastB!=NULL && !g_lastB.mk) g_lastB.Mark();
   if (g_lastS!=NULL && !g_lastS.mk) g_lastS.Mark();
   if (g_bA!=NULL && !g_bA.mk) g_bA.Mark();
   if (g_sA!=NULL && !g_sA.mk) g_sA.Mark();
   if (g_tpR!=NULL && !g_tpR.mk) g_tpR.Mark();
}

//+------------------------------------------------------------------+
//| MT5: hooks                                                       |
//+------------------------------------------------------------------+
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

//+------------------------------------------------------------------+
//| MT5: broker clock, candles                                        |
//+------------------------------------------------------------------+
CTrade          g_trade;
string          g_sym="",g_P="",g_note="";
ENUM_TIMEFRAMES g_tf=PERIOD_CURRENT;
int             g_cs=60,g_digits=2;
ENUM_ORDER_TYPE_TIME g_otime=ORDER_TIME_GTC;
double          g_contract=100.0,g_volMin=0.01,g_volMax=100.0,g_volStep=0.01;
long            g_srvBase=7200;
datetime        g_last=0,g_cur=0,g_barSrv=0,g_barEnd=0,g_from=0,g_retry=0,g_wait=0;
bool            g_ready=false,g_tester=false,g_draw=true,g_dirty=false,g_newDeal=false,g_opp=false;
int             g_try=0;
ulong           g_seen[];
int             g_seenN=0;
long            g_ltf0=0;              // first candle that had smaller candles

bool MyDst(long u) { if (InSrvDst==DST_EU) return(EuDst(u)); if (InSrvDst==DST_US) return(NyOff(u)==-14400); return(false); }
long SrvOff(long u) { if (MyDst(u)) return(g_srvBase+3600); return(g_srvBase); }
long SrvToUtc(datetime s) { long t=(long)s; long u=t-SrvOff(t-g_srvBase); return(t-SrvOff(u)); }
ENUM_TIMEFRAMES TfEnum(int s)
{
   if (s==60) return(PERIOD_M1);
   if (s==300) return(PERIOD_M5);
   if (s==900) return(PERIOD_M15);
   if (s==1800) return(PERIOD_M30);
   if (s==3600) return(PERIOD_H1);
   if (s==14400) return(PERIOD_H4);
   if (s==86400) return(PERIOD_D1);
   return(PERIOD_W1);
}
// start and end of a candle on the broker clock (MT5 weeks are stamped Sunday 00:00)
datetime BarA(datetime t) { if (g_cs==604800) return(t+86400); return(t); }
datetime BarB(datetime t) { if (g_cs==604800) return(t+6*86400); return(t+g_cs); }
void LoadBar(const MqlRates &r)
{
   g_prevT=(b_index>=0.0 ? b_time : 0.0);
   b_index+=1.0;
   g_barSrv=BarA(r.time);
   g_barEnd=BarB(r.time);
   b_time=(double)SrvToUtc(g_barSrv)*1000.0;
   b_tclose=(double)SrvToUtc(g_barEnd)*1000.0;
   b_open=r.open;
   b_high=r.high;
   b_low=r.low;
   b_close=r.close;
   b_vol=VolOf(r);
}
// the smaller candles of the candle being worked on
void FeedLtf(string sy,string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c,ArrD *&e,ArrD *&v)
{
   o=NewArrD(0.0,0.0);
   h=NewArrD(0.0,0.0);
   l=NewArrD(0.0,0.0);
   c=NewArrD(0.0,0.0);
   e=NewArrD(0.0,0.0);
   v=NewArrD(0.0,0.0);
   int      s=TfSecs0(tf);
   MqlRates r[];
   int      n=CopyRates(sy=="" ? g_sym : sy,TfEnum(s),g_barSrv,g_barEnd-1,r);
   for (int i=0; i<n; i++)
   {
      if (r[i].time<g_barSrv || r[i].time>=g_barEnd) continue;
      o.push(r[i].open);
      h.push(r[i].high);
      l.push(r[i].low);
      c.push(r[i].close);
      e.push((double)SrvToUtc(r[i].time+s)*1000.0);
      v.push(VolOf(r[i]));
   }
   if (g_ltf0==0 && o.n>0) g_ltf0=(long)g_barSrv;
}

// the candles of a higher timeframe before the first candle that was read; the last one is the candle it lies in
void FeedPre(string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c)
{
   o=NewArrD(0.0,0.0);
   h=NewArrD(0.0,0.0);
   l=NewArrD(0.0,0.0);
   c=NewArrD(0.0,0.0);
   int      s=TfSecs0(tf);
   MqlRates r[];
   int      n=CopyRates(g_sym,s>604800 ? PERIOD_MN1 : TfEnum(s),g_barSrv,3000,r);
   for (int i=0; i<n; i++)
   {
      if (r[i].time>g_barSrv) continue;
      o.push(r[i].open);
      h.push(r[i].high);
      l.push(r[i].low);
      c.push(r[i].close);
   }
}

//+------------------------------------------------------------------+
//| MT5: what the broker did                                          |
//+------------------------------------------------------------------+
double Lots(double q)
{
   double x=MathFloor(q/g_contract/g_volStep+1.0e-7)*g_volStep;
   if (x>g_volMax) x=g_volMax;
   return(NormalizeDouble(x,8));
}
double Px(double x) { return(NormalizeDouble(MathRound(x/b_tick)*b_tick,g_digits)); }
int FindTk(ulong tk) { for (int i=0; i<bk.nO; i++) if (bk.op[i].tk==tk) return(i); return(-1); }
bool Seen(ulong dk) { for (int i=g_seenN-1; i>=0; i--) if (g_seen[i]==dk) return(true); return(false); }
void MarkSeen(ulong dk)
{
   if (g_seenN>=4000) { for (int i=0; i<2000; i++) g_seen[i]=g_seen[i+2000]; g_seenN=2000; }
   if (ArraySize(g_seen)<=g_seenN) ArrayResize(g_seen,g_seenN+500);
   g_seen[g_seenN]=dk;
   g_seenN++;
}
double DealPnl(ulong dk) { return(HistoryDealGetDouble(dk,DEAL_PROFIT)+HistoryDealGetDouble(dk,DEAL_COMMISSION)+HistoryDealGetDouble(dk,DEAL_SWAP)+HistoryDealGetDouble(dk,DEAL_FEE)); }
bool IsIn(ulong dk) { long e=HistoryDealGetInteger(dk,DEAL_ENTRY); return(e==DEAL_ENTRY_IN); }
bool IsMine(ulong dk) { return(HistoryDealGetInteger(dk,DEAL_MAGIC)==InMagic && HistoryDealGetString(dk,DEAL_SYMBOL)==g_sym); }
// new deals up to the time tEnd (broker clock) go into the book
void Gather(datetime tEnd)
{
   if (!HistorySelect(g_from,TimeCurrent()+86400)) return;
   int n=HistoryDealsTotal();
   for (int i=0; i<n; i++)
   {
      ulong dk=HistoryDealGetTicket(i);
      if (dk==0 || (datetime)HistoryDealGetInteger(dk,DEAL_TIME)>=tEnd || Seen(dk)) continue;
      ulong  pid=(ulong)HistoryDealGetInteger(dk,DEAL_POSITION_ID);
      int    k=FindTk(pid);
      double q=HistoryDealGetDouble(dk,DEAL_VOLUME)*g_contract,px=HistoryDealGetDouble(dk,DEAL_PRICE);
      if (IsIn(dk))
      {
         if (!IsMine(dk)) continue;
         MarkSeen(dk);
         if (k<0)
         {
            string id=HistoryDealGetString(dk,DEAL_COMMENT);
            int    d=(HistoryDealGetInteger(dk,DEAL_TYPE)==DEAL_TYPE_BUY ? 1 : -1),e=-1;
            ulong  ot=(ulong)HistoryDealGetInteger(dk,DEAL_ORDER);
            for (int j=0; j<bk.nE; j++) if (bk.en[j].tk==ot) e=j;
            if (e<0) e=bk.FindE(id);
            if (e>=0 && bk.en[e].d==d) { id=bk.en[e].id; bk.DelE(e); }
            else id="R"+IntegerToString((long)pid);
            bk.Open(id,d,q,px,pid);
            k=bk.nO-1;
            Print(NAME,": ",(d==1 ? "BUY " : "SELL "),id," filled at ",TSf(px,"mintick"),", ",DoubleToString(q/g_contract,2)," lots");
         }
         else
         {
            double a=bk.op[k].q;
            bk.op[k].px=(bk.op[k].px*a+px*q)/(a+q);
            bk.op[k].q=a+q;
         }
         bk.op[k].pnl+=DealPnl(dk);
      }
      else
      {
         if (k<0) continue;
         MarkSeen(dk);
         bk.op[k].pnl+=DealPnl(dk);
         bk.op[k].q-=q;
         if (bk.op[k].q<=g_volStep*g_contract*0.5)
         {
            long   why=HistoryDealGetInteger(dk,DEAL_REASON);
            string id=bk.op[k].id;
            int    x=bk.ExitOf(id);
            double pn=bk.op[k].pnl;
            bk.op[k].q=q;
            bk.CloseT(k,px,(why==DEAL_REASON_SL || why==DEAL_REASON_TP) && x>=0 ? bk.ex[x].id : "close",pn);
            if (x>=0) bk.DelX(x);
            Print(NAME,": ",id," closed at ",TSf(px,"mintick")," (",(why==DEAL_REASON_SL ? "stop" : (why==DEAL_REASON_TP ? "target" : "market")),"), result ",DoubleToString(pn,2));
         }
      }
   }
}
bool Alive(ulong tk) { if (tk==0) return(false); return(OrderSelect(tk)); }
// while the EA was offline price reached the entry of an order the broker did not have: that entry is used up (never a late trade)
void Spent(double hi,double lo)
{
   for (int k=bk.nE-1; k>=0; k--)
   {
      double lm=bk.en[k].lim,px=lm;
      if (IsNa(lm)) px=b_close;
      else
      {
         if (bk.en[k].d==1 ? lo>lm : hi<lm) continue;
         if (Alive(bk.en[k].tk) && MathAbs(bk.en[k].snt-lm)<b_tick*0.5) continue;      // the broker has it (snt = the price sent)
      }
      string id=bk.en[k].id;
      bk.Open(id,bk.en[k].d,bk.en[k].q,px,0);
      bk.DelE(k);
      bk.CloseT(bk.nO-1,px,"late",0.0);
      Print(NAME,": entry ",id," at ",TSf(px,"mintick")," was reached while the EA was offline - not traded");
   }
}

//+------------------------------------------------------------------+
//| MT5: send what the strategy wants                                 |
//+------------------------------------------------------------------+
bool RetryRc(uint rc)
{
   return(rc==TRADE_RETCODE_REQUOTE || rc==TRADE_RETCODE_PRICE_CHANGED || rc==TRADE_RETCODE_PRICE_OFF || rc==TRADE_RETCODE_TIMEOUT || rc==TRADE_RETCODE_CONNECTION
          || rc==TRADE_RETCODE_TOO_MANY_REQUESTS || rc==TRADE_RETCODE_LOCKED || rc==TRADE_RETCODE_FROZEN || rc==TRADE_RETCODE_MARKET_CLOSED
          || rc==TRADE_RETCODE_SERVER_DISABLES_AT || rc==TRADE_RETCODE_CLIENT_DISABLES_AT || rc==TRADE_RETCODE_TRADE_DISABLED);
}
void Again(string what)
{
   g_dirty=true;
   g_retry=TimeCurrent()+1;
   if (what!="" && what!=g_note) { g_note=what; Print(NAME,": ",what); }
}
bool Sent()
{
   uint rc=g_trade.ResultRetcode();
   return(rc==TRADE_RETCODE_DONE || rc==TRADE_RETCODE_PLACED || rc==TRADE_RETCODE_DONE_PARTIAL || rc==TRADE_RETCODE_NO_CHANGES);
}
bool MyOrder() { return(OrderGetInteger(ORDER_MAGIC)==InMagic && OrderGetString(ORDER_SYMBOL)==g_sym); }
bool MyPos() { return(PositionGetInteger(POSITION_MAGIC)==InMagic && PositionGetString(POSITION_SYMBOL)==g_sym); }
void ClosePos(ulong tk,string why)
{
   if (!PositionSelectByTicket(tk)) return;
   if (g_trade.PositionClose(tk) && Sent()) Print(NAME,": trade #",IntegerToString((long)tk)," closed (",why,")");
   else Again("closing trade #"+IntegerToString((long)tk)+" ("+why+"): "+g_trade.ResultRetcodeDescription());
}
// a waiting order the broker ended without a fill (expired, deleted by hand): send it again
void DeadOrders()
{
   for (int k=0; k<bk.nE; k++)
   {
      ulong tk=bk.en[k].tk;
      if (tk==0 || OrderSelect(tk) || !HistoryOrderSelect(tk)) continue;
      long st=HistoryOrderGetInteger(tk,ORDER_STATE);
      if (st==ORDER_STATE_CANCELED || st==ORDER_STATE_EXPIRED || st==ORDER_STATE_REJECTED) { bk.en[k].tk=0; bk.en[k].snt=NA; }
   }
}
void SendCloses()
{
   int m=0;
   for (int i=0; i<bk.nC; i++)
   {
      bool open=false;
      for (int k=0; k<bk.nO; k++)
      {
         if (bk.op[k].id!=bk.cl[i].id || bk.op[k].tk==0) continue;
         ClosePos(bk.op[k].tk,bk.cl[i].cm);
         if (PositionSelectByTicket(bk.op[k].tk)) open=true;
      }
      if (open) { bk.cl[m]=bk.cl[i]; m++; }
   }
   bk.nC=m;
}
void SendStops()
{
   double bid=SymbolInfoDouble(g_sym,SYMBOL_BID),ask=SymbolInfoDouble(g_sym,SYMBOL_ASK);
   for (int k=0; k<bk.nO; k++)
   {
      int x=bk.ExitOf(bk.op[k].id);
      if (x<0 || !PositionSelectByTicket(bk.op[k].tk)) continue;
      double sl=(IsNa(bk.ex[x].sl) ? 0.0 : Px(bk.ex[x].sl)),tp=(IsNa(bk.ex[x].tp) ? 0.0 : Px(bk.ex[x].tp));
      if (MathAbs(PositionGetDouble(POSITION_SL)-sl)<b_tick*0.5 && MathAbs(PositionGetDouble(POSITION_TP)-tp)<b_tick*0.5) continue;
      double c=(bk.op[k].d==1 ? bid : ask);
      int    d=bk.op[k].d;
      if ((sl>0.0 && (c-sl)*d<=0.0) || (tp>0.0 && (tp-c)*d<=0.0)) { ClosePos(bk.op[k].tk,"price is already beyond the new stop / target"); continue; }
      if (!g_trade.PositionModify(bk.op[k].tk,sl,tp) || !Sent()) Again("stop / target of "+bk.op[k].id+": "+g_trade.ResultRetcodeDescription());
   }
}
// waiting orders at the broker that the strategy does not want any more, or wants at another price / size
void SendChanges()
{
   for (int i=OrdersTotal()-1; i>=0; i--)
   {
      ulong tk=OrderGetTicket(i);
      if (tk==0 || !MyOrder()) continue;
      int k=-1;
      for (int j=0; j<bk.nE; j++) if (bk.en[j].tk==tk) k=j;
      if (k>=0 && !IsNa(bk.en[k].lim))
      {
         int    x=bk.ExitOf(bk.en[k].id);
         double lm=Px(bk.en[k].lim),sl=(x<0 || IsNa(bk.ex[x].sl) ? 0.0 : Px(bk.ex[x].sl)),tp=(x<0 || IsNa(bk.ex[x].tp) ? 0.0 : Px(bk.ex[x].tp));
         bool   buy=(OrderGetInteger(ORDER_TYPE)==ORDER_TYPE_BUY_LIMIT);
         if (buy==(bk.en[k].d==1) && MathAbs(OrderGetDouble(ORDER_VOLUME_CURRENT)-Lots(bk.en[k].q))<g_volStep*0.5)
         {
            if (MathAbs(OrderGetDouble(ORDER_PRICE_OPEN)-lm)<b_tick*0.5 && MathAbs(OrderGetDouble(ORDER_SL)-sl)<b_tick*0.5 && MathAbs(OrderGetDouble(ORDER_TP)-tp)<b_tick*0.5) continue;
            if (g_trade.OrderModify(tk,lm,sl,tp,g_otime,0) && Sent()) { bk.en[k].snt=lm; continue; }
         }
      }
      if (g_trade.OrderDelete(tk) && Sent()) { if (k>=0) { bk.en[k].tk=0; bk.en[k].snt=NA; } }
      else if (OrderSelect(tk)) Again("deleting order #"+IntegerToString((long)tk)+": "+g_trade.ResultRetcodeDescription());
   }
}
void SendEntries()
{
   double gap=(double)SymbolInfoInteger(g_sym,SYMBOL_TRADE_STOPS_LEVEL)*SymbolInfoDouble(g_sym,SYMBOL_POINT);
   for (int k=0; k<bk.nE; k++)
   {
      if (bk.en[k].tk!=0) continue;
      string id=bk.en[k].id;
      int    d=bk.en[k].d,x=bk.ExitOf(id);
      double bid=SymbolInfoDouble(g_sym,SYMBOL_BID),ask=SymbolInfoDouble(g_sym,SYMBOL_ASK),lots=Lots(bk.en[k].q);
      double sl=(x<0 || IsNa(bk.ex[x].sl) ? 0.0 : Px(bk.ex[x].sl)),tp=(x<0 || IsNa(bk.ex[x].tp) ? 0.0 : Px(bk.ex[x].tp));
      if (bid<=0.0 || ask<=0.0) { Again(""); return; }
      if (lots<g_volMin-1.0e-9) { g_note="entry "+id+" is smaller than the broker's smallest size - not sent"; Print(NAME,": ",g_note); bk.DelE(k); k--; continue; }
      bool   mkt=IsNa(bk.en[k].lim);
      double lm=(mkt ? 0.0 : Px(bk.en[k].lim)),pr=(d==1 ? ask : bid);
      if (!mkt && (lm-pr)*d>=0.0) mkt=true;                        // price is at / beyond the limit already: fill now (TradingView: at the open)
      bool ok=false;
      if (mkt)
      {
         double c=(d==1 ? bid : ask);
         if ((sl>0.0 && (c-sl)*d<=gap) || (tp>0.0 && (tp-c)*d<=gap))
         {
            g_note="entry "+id+" skipped: price is already at / beyond its stop or target";
            Print(NAME,": ",g_note);
            bk.Open(id,d,bk.en[k].q,c,0);
            bk.DelE(k);
            bk.CloseT(bk.nO-1,c,"late",0.0);
            k--;
            continue;
         }
         ok=(d==1 ? g_trade.Buy(lots,g_sym,0.0,sl,tp,id) : g_trade.Sell(lots,g_sym,0.0,sl,tp,id));
      }
      else
      {
         if ((pr-lm)*d<=gap) { Again(""); continue; }              // too near for a waiting order: try again at the next tick
         ok=(d==1 ? g_trade.BuyLimit(lots,lm,g_sym,sl,tp,g_otime,0,id) : g_trade.SellLimit(lots,lm,g_sym,sl,tp,g_otime,0,id));
      }
      uint rc=g_trade.ResultRetcode();
      if (ok && Sent())
      {
         bk.en[k].tk=(g_trade.ResultOrder()>0 ? g_trade.ResultOrder() : 1);
         bk.en[k].snt=(mkt ? NA : lm);
         bk.en[k].bad=0;
         continue;
      }
      bk.en[k].bad++;
      if (RetryRc(rc) || bk.en[k].bad<20) { Again("entry "+id+": "+g_trade.ResultRetcodeDescription()); continue; }
      g_note="entry "+id+" refused by the broker: "+g_trade.ResultRetcodeDescription();
      Print(NAME,": ",g_note);
      bk.DelE(k);
      k--;
   }
}
// a new trade against the open ones closes them (TradingView has one direction at a time)
void CheckOpp()
{
   g_opp=false;
   datetime t=0;
   ulong    last=0;
   long     ty=-1;
   for (int i=PositionsTotal()-1; i>=0; i--)
   {
      ulong tk=PositionGetTicket(i);
      if (tk==0 || !MyPos()) continue;
      datetime p=(datetime)PositionGetInteger(POSITION_TIME);
      if (p>t || (p==t && tk>last)) { t=p; last=tk; ty=PositionGetInteger(POSITION_TYPE); }
   }
   for (int i=PositionsTotal()-1; i>=0; i--)
   {
      ulong tk=PositionGetTicket(i);
      if (tk==0 || !MyPos() || PositionGetInteger(POSITION_TYPE)==ty) continue;
      ClosePos(tk,"reverse");
      if (PositionSelectByTicket(tk)) g_opp=true;
   }
}
void Work()
{
   if (g_newDeal || g_opp) { g_newDeal=false; CheckOpp(); }
   if (!g_dirty || TimeCurrent()<g_retry) return;
   g_dirty=false;
   SendCloses();
   SendStops();
   SendChanges();
   SendEntries();
}

//+------------------------------------------------------------------+
//| MT5: start, candle by candle                                      |
//+------------------------------------------------------------------+
void Collect()
{
   if (g_gcN<=g_gcLim) return;
   GcRoots();
   GcSweep(false);
   g_gcLim=(g_gcN*2>20000 ? g_gcN*2 : 20000);
}
void Step() { StrategyBar(); PushHist(); Collect(); }
// value of 1.00 price move of one unit in the account's currency (gold on a USD account: 1)
void SetFx()
{
   double tv=SymbolInfoDouble(g_sym,SYMBOL_TRADE_TICK_VALUE);
   if (tv>0.0) b_fx=tv/b_tick/g_contract;
}
struct RCls { long pid; datetime t; double pnl,vol; };
int RealClosed(RCls &r[])
{
   int n=0;
   if (!HistorySelect(0,TimeCurrent()+86400)) return(0);
   int m=HistoryDealsTotal();
   for (int i=0; i<m; i++)
   {
      ulong dk=HistoryDealGetTicket(i);
      if (dk==0) continue;
      long pid=HistoryDealGetInteger(dk,DEAL_POSITION_ID);
      int  k=-1;
      bool in=IsIn(dk);
      if (pid==0 || (in && !IsMine(dk))) continue;
      for (int j=n-1; j>=0 && k<0; j--) if (r[j].pid==pid) k=j;
      if (k<0)
      {
         if (!in) continue;
         k=n;
         n++;
         if (ArraySize(r)<n) ArrayResize(r,n+500);
         r[k].pid=pid; r[k].pnl=0.0; r[k].vol=0.0;
      }
      r[k].t=(datetime)HistoryDealGetInteger(dk,DEAL_TIME);
      r[k].pnl+=DealPnl(dk);
      r[k].vol+=(in ? 1.0 : -1.0)*HistoryDealGetDouble(dk,DEAL_VOLUME);
   }
   // the closed ones, by closing time
   int c=0;
   for (int i=0; i<n; i++) if (r[i].vol<g_volStep*0.5) { r[c]=r[i]; c++; }
   for (int i=1; i<c; i++)
   {
      RCls x=r[i];
      int  j=i-1;
      while (j>=0 && r[j].t>x.t) { r[j+1]=r[j]; j--; }
      r[j+1]=x;
   }
   return(c);
}
bool Near(double a,double b) { if (IsNa(a)) a=0.0; if (IsNa(b)) b=0.0; return(MathAbs(a-b)<b_tick*2.5); }
bool LtfReady(datetime t0)
{
   string tf=LtfName();
   if (tf=="") return(true);
   ENUM_TIMEFRAMES p=TfEnum(TfSecs0(tf));
   if (iTime(g_sym,p,0)>=t0) return(true);
   if (g_wait==0) g_wait=TimeCurrent();
   return(TimeCurrent()-g_wait>20);
}
// the EA's open trades and the strategy's: the same ones go on, the rest of the strategy's are dropped
void GoLive()
{
   for (int i=OrdersTotal()-1; i>=0; i--)
   {
      ulong tk=OrderGetTicket(i);
      if (tk!=0 && MyOrder() && !g_trade.OrderDelete(tk)) Print(NAME,": old order #",IntegerToString((long)tk)," not deleted: ",g_trade.ResultRetcodeDescription());
   }
   for (int k=0; k<bk.nO; k++) bk.op[k].tk=0;
   for (int i=PositionsTotal()-1; i>=0; i--)
   {
      ulong tk=PositionGetTicket(i);
      if (tk==0 || !MyPos()) continue;
      int    d=(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY ? 1 : -1),k=-1;
      double sl=PositionGetDouble(POSITION_SL),tp=PositionGetDouble(POSITION_TP),q=PositionGetDouble(POSITION_VOLUME)*g_contract,px=PositionGetDouble(POSITION_PRICE_OPEN);
      ulong  pid=(ulong)PositionGetInteger(POSITION_IDENTIFIER);
      for (int j=0; j<bk.nO && k<0; j++)
      {
         int x=bk.ExitOf(bk.op[j].id);
         if (bk.op[j].tk==0 && bk.op[j].d==d && x>=0 && Near(bk.ex[x].sl,sl) && Near(bk.ex[x].tp,tp)) k=j;
      }
      if (k<0)
         for (int j=0; j<bk.nE; j++)
         {
            int x=bk.ExitOf(bk.en[j].id);
            if (k<0 && bk.en[j].d==d && x>=0 && Near(bk.ex[x].sl,sl) && Near(bk.ex[x].tp,tp) && (datetime)PositionGetInteger(POSITION_TIME)>=g_barEnd)
            {
               string id=bk.en[j].id;
               bk.DelE(j);
               bk.Open(id,d,q,px,0);
               k=bk.nO-1;
            }
         }
      if (k<0)
      {
         bk.Open("R"+IntegerToString((long)tk),d,q,px,0);
         k=bk.nO-1;
         Print(NAME,": trade #",IntegerToString((long)tk)," runs on with its own stop and target");
      }
      bk.op[k].tk=pid;
      bk.op[k].q=q;
      bk.op[k].px=px;
      bk.op[k].pnl=PosCost(pid);
   }
   for (int k=bk.nO-1; k>=0; k--) if (bk.op[k].tk==0) bk.CloseT(k,b_close,"old",0.0);
   // every deal so far is known
   g_from=TimeCurrent()-3*86400;
   g_seenN=0;
   if (HistorySelect(g_from,TimeCurrent()+86400)) { int m=HistoryDealsTotal(); for (int i=0; i<m; i++) MarkSeen(HistoryDealGetTicket(i)); }
}
double PosCost(ulong pid)
{
   double c=0.0;
   if (!HistorySelectByPosition((long)pid)) return(c);
   int m=HistoryDealsTotal();
   for (int i=0; i<m; i++) c+=DealPnl(HistoryDealGetTicket(i));
   return(c);
}
bool TryInit()
{
   datetime t0=iTime(g_sym,g_tf,0);
   MqlRates r[];
   string   lt=LtfName();
   g_try++;
   if (t0==0 || TimeCurrent()<=0) return(false);
   int n=CopyRates(g_sym,g_tf,1,InWarm,r);
   bool syn=(SeriesInfoInteger(g_sym,g_tf,SERIES_SYNCHRONIZED)!=0);
   if (lt!="")
   {
      MqlRates x[];
      if (CopyRates(g_sym,TfEnum(TfSecs0(lt)),1,10,x)<10 || SeriesInfoInteger(g_sym,TfEnum(TfSecs0(lt)),SERIES_SYNCHRONIZED)==0) syn=false;
   }
   if (n<50 || (!syn && g_try<60)) { if (g_try%20==1) Print(NAME,": waiting for the price history ..."); return(false); }
   if (!LtfReady(t0)) return(false);
   g_wait=0;
   ResetAll();
   bk.Reset();
   bk.pyr=PYR;
   b_index=-1.0;
   SetFx();
   RCls   rc[];
   int    nr=RealClosed(rc),ri=0;
   double sum=0.0;
   for (int i=0; i<nr; i++) sum+=rc[i].pnl;
   bk.cap=AccountInfoDouble(ACCOUNT_BALANCE)-sum;                 // the start capital of this EA = the balance without its own closed trades
   for (int i=0; i<n; i++)
   {
      LoadBar(r[i]);
      if (i>0) bk.Bar(b_open,b_high,b_low,b_close);
      while (ri<nr && (rc[ri].t<g_barEnd || i==n-1))
      {
         bool old=(rc[ri].t<r[0].time);
         bk.Open("",1,0.0,b_close,0);
         bk.CloseT(bk.nO-1,b_close,"",rc[ri].pnl);
         ri++;
         if (old && i<n-1) break;                                 // older than the history: one per candle, so the best balance is seen
      }
      Step();
      if (g_rtErr) return(false);
   }
   g_last=r[n-1].time;
   g_cur=t0;
   bk.live=true;
   GoLive();
   double hi=iHigh(g_sym,g_tf,0),lo=iLow(g_sym,g_tf,0);
   if (hi>lo) Spent(hi,lo);
   for (int k=0; k<bk.nE; k++) { bk.en[k].tk=0; bk.en[k].snt=NA; bk.en[k].bad=0; }
   g_dirty=true;
   g_retry=0;
   g_ready=true;
   Print(NAME," ready: ",IntegerToString(n)," candles read",(g_ltf0>0 ? ", smaller candles from "+TimeToString((datetime)g_ltf0) : ""),", ",IntegerToString(nr)," own closed trades, ",IntegerToString(bk.nO)," open");
   return(true);
}
// the candles that closed since the last look
void NewBars(datetime t0)
{
   MqlRates r[];
   int n=CopyRates(g_sym,g_tf,g_last+1,t0-1,r),m=0;
   if (n<0) return;
   if (!LtfReady(t0)) return;
   for (int i=0; i<n; i++) if (r[i].time>g_last && r[i].time<t0) m++;
   SetFx();
   int j=0;
   for (int i=0; i<n; i++)
   {
      if (r[i].time<=g_last || r[i].time>=t0) continue;
      j++;
      LoadBar(r[i]);
      Gather(j==m ? t0 : g_barEnd);
      // a market entry is for the next candle only
      for (int k=bk.nE-1; k>=0; k--) if (IsNa(bk.en[k].lim) && bk.en[k].tk!=0) bk.DelE(k);
      if (m>1) Spent(r[i].high,r[i].low);
      else for (int k=bk.nE-1; k>=0; k--) if (IsNa(bk.en[k].lim)) bk.DelE(k);
      Step();
      if (g_rtErr) return;
      g_last=r[i].time;
   }
   if (m>1) Print(NAME,": ",IntegerToString(m)," candles were missed and read now - no late trades");
   g_wait=0;
   g_cur=t0;
   double hi=iHigh(g_sym,g_tf,0),lo=iLow(g_sym,g_tf,0);
   if (m>0 && hi>lo && (m>1 || TimeCurrent()-t0>5)) { Gather(TimeCurrent()+86400); Spent(hi,lo); }
   DeadOrders();
   if (g_last-3*86400>g_from) g_from=g_last-3*86400;
   g_dirty=true;
   g_retry=0;
}

//+------------------------------------------------------------------+
//| STRATEGY: rules (converted from the TradingView file)            |
//+------------------------------------------------------------------+
Sq *f_sq()
{
   return(New_Sq_1(NewArrD(0,NA)));
}
bool f_sqPush(Sq *q, double x, double n)
{
   q.a.push(x);
   if (GT(q.a.size(),n)) {
      q.a.shift();
   }
   return(true);
}
double f_sum(Sq *q, double x, double n)
{
   f_sqPush(q, x, n);
   double s=NA;
   if (EQ(q.a.size(),n)) {
      s=0.0;
      double w_3=0.0, e_1=n - 1.0, q_2=(w_3<=e_1 ? 1.0 : -1.0);
      for (double i=w_3; q_2>0.0 ? i<=e_1 : i>=e_1; i+=q_2) {
         s+=q.a.get(i);
      }
   }
   return(s);
}
double f_lowest(Sq *q, double x, double n)
{
   f_sqPush(q, x, n);
   double s=NA;
   if (EQ(q.a.size(),n)) {
      s=q.a.get(0.0);
      double w_6=0.0, e_4=n - 1.0, q_5=(w_6<=e_4 ? 1.0 : -1.0);
      for (double i=w_6; q_5>0.0 ? i<=e_4 : i>=e_4; i+=q_5) {
         s=Mn(s,q.a.get(i));
      }
   }
   return(s);
}
double f_highest(Sq *q, double x, double n)
{
   f_sqPush(q, x, n);
   double s=NA;
   if (EQ(q.a.size(),n)) {
      s=q.a.get(0.0);
      double w_9=0.0, e_7=n - 1.0, q_8=(w_9<=e_7 ? 1.0 : -1.0);
      for (double i=w_9; q_8>0.0 ? i<=e_7 : i>=e_7; i+=q_8) {
         s=Mx(s,q.a.get(i));
      }
   }
   return(s);
}
double f_piv(Sq *q, double x, double l, double r, double d)
{
   double n=(l + r) + 1.0;
   f_sqPush(q, x, n);
   double s=NA;
   if (EQ(q.a.size(),n)) {
      double c=q.a.get(l);
      bool ok=true;
      double w_12=0.0, e_10=n - 1.0, q_11=(w_12<=e_10 ? 1.0 : -1.0);
      for (double i=w_12; q_11>0.0 ? i<=e_10 : i>=e_10; i+=q_11) {
         if (NQ(i,l) && GE((q.a.get(i) - c) * d,0.0)) {
            ok=false;
         }
      }
      if (ok) {
         s=c;
      }
   }
   return(s);
}
double f_rma(Rm *m, double x, double len, double al)
{
   if (!IsNa(x)) {
      if (IsNa(m.v)) {
         m.s+=x;
         m.n+=1.0;
         if (EQ(m.n,len)) {
            m.v=Div(m.s,len);
         }
      } else {
         m.v=(al * x) + ((1.0 - al) * m.v);
      }
   }
   return(m.v);
}
Hx *f_hxNew(string tf)
{
   return(New_Hx_1(tf, New_Rm_1()));
}
bool f_hxDone(Hx *x, double o, double h, double l, double c)
{
   x.o3=x.o2;
   x.h3=x.h2;
   x.l3=x.l2;
   x.c3=x.c2;
   x.o2=x.o1;
   x.h2=x.h1;
   x.l2=x.l1;
   x.c2=x.c1;
   x.o1=o;
   x.h1=h;
   x.l1=l;
   x.c1=c;
   return(true);
}
bool f_hxBar(Hx *x)
{
   double t=TfOpen(x.tf);
   x.dn=false;
   x.nw=IsNa(x.t0) || NQ(t,x.t0);
   if (x.nw) {
      if (!IsNa(x.t0)) {
         f_hxDone(x, x.o, x.h, x.l, x.c);
         x.dn=true;
      }
      x.t0=t;
      x.o=b_open;
      x.h=b_high;
      x.l=b_low;
   } else {
      x.h=Mx(x.h,b_high);
      x.l=Mn(x.l,b_low);
   }
   x.c=b_close;
   return(true);
}
bool f_ses(string s, string tz)
{
   double m=(Cal_hour(b_time,tz) * 60.0) + Cal_minute(b_time,tz);
   double a=(SNum(SSub(s, 0.0, 2.0)) * 60.0) + SNum(SSub(s, 2.0, 4.0));
   double b=(SNum(SSub(s, 5.0, 7.0)) * 60.0) + SNum(SSub(s, 7.0, 9.0));
   return(EQ(a,b) || (LT(a,b) ? (GE(m,a) && LT(m,b)) : (GE(m,a) || LT(m,b))));
}
double f_dl(double _o, double _h, double _l, double _c, double _v)
{
   double _b=(g_splitIn == "Close vs open") ? (GT(_c,_o) ? _v : (LT(_c,_o) ? 0.0 : (_v * 0.5))) : (GT(_h,_l) ? Div(_v * (_c - _l),_h - _l) : (_v * 0.5));
   return((2.0 * _b) - _v);
}
bool m_SwingTracker_tReset(SwingTracker *t, bool pb, double rf)
{
   t.potential=t.isHigh ? g_cH : g_cL;
   t.potentialBar=g_cI;
   t.count=pb ? 1.0 : 0.0;
   t.refLevel=pb ? rf : NA;
   t.swept=false;
   return(t.swept);
}
void m_SwingTracker_update(SwingTracker *t, double swpLvl, double &r0_, double &r1_)
{
   double confP=NA;
   double confB=NA;
   bool pb=t.isHigh ? LT(g_cC,g_cO) : GT(g_cC,g_cO);
   double _pbRf=t.isHigh ? g_cL : g_cH;
   if (IsNa(t.potential) || (t.isHigh ? GE(g_cH,t.potential) : LE(g_cL,t.potential))) {
      m_SwingTracker_tReset(t, pb, _pbRf);
   } else {
      if (!IsNa(swpLvl) && (t.isHigh ? LT(g_cL,swpLvl) : GT(g_cH,swpLvl))) {
         t.swept=true;
      }
      if (pb) {
         if (EQ(t.count,0.0)) {
            t.count=1.0;
            t.refLevel=_pbRf;
         } else if (t.isHigh ? LT(g_cC,t.refLevel) : GT(g_cC,t.refLevel)) {
            if (EQ(t.count,2.0) || t.swept) {
               confP=t.potential;
               confB=t.potentialBar;
               m_SwingTracker_tReset(t, true, _pbRf);
            } else {
               t.count=2.0;
               t.refLevel=_pbRf;
            }
         }
      }
   }
   r0_=confP;
   r1_=confB;
   return;
}
void f_retExt(Eng *e, double fromBar, bool findHigh, bool inc, double &r0_, double &r1_)
{
   double sz=e.bL.size();
   double en=inc ? (sz - 1.0) : (sz - 2.0);
   double p=NA;
   double b=NA;
   if (en >= 0.0) {
      ArrD *src=Pick_ArrD(findHigh,e.bH,e.bL);
      double w_18=Mx(0.0,Mn((fromBar - g_cI) + sz,en)), e_16=en, q_17=(w_18<=e_16 ? 1.0 : -1.0);
      for (double j=w_18; q_17>0.0 ? j<=e_16 : j>=e_16; j+=q_17) {
         double v=src.get(j);
         if (IsNa(p) || (findHigh ? GE(v,p) : LE(v,p))) {
            p=v;
            b=((g_cI - sz) + 1.0) + j;
         }
      }
   }
   r0_=p;
   r1_=b;
   return;
}
double m_SwingTracker_rearm(SwingTracker *t, Eng *e, double p, double b)
{
   double sz=e.bH.size();
   double idx=((b - g_cI) + sz) - 1.0;
   bool ok=(!IsNa(b) && GE(idx,0.0)) && LE(idx,sz - 1.0);
   double dir=ok ? e.bD.get(idx) : 0.0;
   bool pb=t.isHigh ? EQ(dir,-1.0) : EQ(dir,1.0);
   m_SwingTracker_tReset(t, pb, pb ? (t.isHigh ? e.bL.get(idx) : e.bH.get(idx)) : NA);
   t.potential=p;
   t.potentialBar=b;
   return(t.potentialBar);
}
bool m_SwingTracker_armHere(SwingTracker *t)
{
   return(m_SwingTracker_tReset(t, t.isHigh ? LT(g_cC,g_cO) : GT(g_cC,g_cO), t.isHigh ? g_cL : g_cH));
}
bool f_swpConf(ArrD *arrB, double swpB)
{
   bool ok=false;
   double n=arrB.size();
   if (!IsNa(swpB) && (n > 0.0)) {
      double w_21=n - 1.0, e_19=0.0, q_20=(w_21<=e_19 ? 1.0 : -1.0);
      for (double i=w_21; q_20>0.0 ? i<=e_19 : i>=e_19; i+=q_20) {
         double cb=arrB.get(i);
         if (EQ(cb,swpB)) {
            ok=true;
            break;
         }
         if (LT(cb,swpB)) {
            break;
         }
      }
   }
   return(ok);
}
void f_lastMinor(Eng *e, bool wantLow, double beforeBar, double &r0_, double &r1_)
{
   ArrD *arrB=Pick_ArrD(wantLow,e.msLB,e.msHB);
   ArrD *arrP=Pick_ArrD(wantLow,e.msLP,e.msHP);
   double p=NA;
   double b=NA;
   double n=arrB.size();
   if (n > 0.0) {
      double w_24=n - 1.0, e_22=0.0, q_23=(w_24<=e_22 ? 1.0 : -1.0);
      for (double i=w_24; q_23>0.0 ? i<=e_22 : i>=e_22; i+=q_23) {
         if (LT(arrB.get(i),beforeBar)) {
            p=arrP.get(i);
            b=arrB.get(i);
            break;
         }
      }
   }
   r0_=p;
   r1_=b;
   return;
}
bool m_SLine_armIdm(SLine *s, Eng *e)
{
   if (!(s==NULL)) {
      bool isCeil=EQ(s.sid,0.0) || EQ(s.sid,2.0);
      double ip=NA;
      double ib=NA;
      f_lastMinor(e, isCeil, s.x1, ip, ib);
      s.idmP=ip;
      s.idmB=ib;
      s.idmHit=false;
      if (!IsNa(ip)) {
         double xp=NA;
         double xb=NA;
         f_retExt(e, s.x1, !isCeil, false, xp, xb);
         bool takenPast=!IsNa(xp) && (isCeil ? LT(xp,ip) : GT(xp,ip));
         bool takenNow=isCeil ? LT(g_cL,ip) : GT(g_cH,ip);
         if (takenPast || takenNow) {
            s.idmHit=true;
            return(s.idmHit);
         } else {
            return(false);
         }
      } else {
         return(false);
      }
   } else {
      return(false);
   }
}
SLine *mkSLine(double p, double b, double sid)
{
   return(New_SLine_1(b, p, sid, g_cI, NA, NA, NA, NA, NA, false, false));
}
bool m_TLvl_lvSet(TLvl *l, Eng *e, double p, double b, bool up)
{
   l.p=p;
   l.b=b;
   l.born=g_cI;
   l.swp=NA;
   l.swpB=NA;
   l.ref=NA;
   double ip=NA;
   double ib=NA;
   f_lastMinor(e, up, b, ip, ib);
   bool ih=false;
   if (!IsNa(ip)) {
      double xp=NA;
      double xb=NA;
      f_retExt(e, b, !up, false, xp, xb);
      ih=(!IsNa(xp) && (up ? LT(xp,ip) : GT(xp,ip))) || (up ? LT(g_cL,ip) : GT(g_cH,ip));
   }
   l.idmP=ip;
   l.idmHit=ih;
   return(l.idmHit);
}
bool m_TLvl_lvClr(TLvl *l)
{
   l.p=NA;
   l.b=NA;
   l.born=NA;
   l.swp=NA;
   l.swpB=NA;
   l.ref=NA;
   l.idmP=NA;
   l.idmHit=false;
   return(l.idmHit);
}
bool f_tAdopt(Eng *e, Tier *t, double d, double p, double b)
{
   TLvl *l=Pick_TLvl(EQ(d,1.0),t.c,t.f);
   if (((!IsNa(p) && GT(b,t.anc)) && LT((g_cC - p) * d,0.0)) && IsNa(l.p)) {
      return(m_TLvl_lvSet(l, e, p, b, EQ(d,1.0)));
   } else {
      return(false);
   }
}
void f_tSeed(Eng *e, Tier *t, double d)
{
   TLvl *l=Pick_TLvl(EQ(d,1.0),t.c,t.f);
   ArrD *ab=Pick_ArrD(EQ(d,1.0),e.pvHB,e.pvLB);
   ArrD *ap=Pick_ArrD(EQ(d,1.0),e.pvHP,e.pvLP);
   if (IsNa(l.p) && (ab.size() > 0.0)) {
      double w_27=0.0, e_25=ab.size() - 1.0, q_26=(w_27<=e_25 ? 1.0 : -1.0);
      for (double s=w_27; q_26>0.0 ? s<=e_25 : s>=e_25; s+=q_26) {
         double sb=ab.get(s);
         if (GT(sb,t.anc) && LT((g_cC - ap.get(s)) * d,0.0)) {
            m_TLvl_lvSet(l, e, ap.get(s), sb, EQ(d,1.0));
            break;
         }
      }
      return;
   } else {
      return;
   }
}
bool f_tBrk(Eng *e, Tier *t, double d)
{
   TLvl *l=Pick_TLvl(EQ(d,1.0),t.c,t.f);
   TLvl *o=Pick_TLvl(EQ(d,1.0),t.f,t.c);
   double x=EQ(d,1.0) ? g_cH : g_cL;
   double y=EQ(d,1.0) ? g_cL : g_cH;
   if ((!IsNa(l.p) && !IsNa(l.born)) && GT(g_cI,l.born)) {
      if (GT((g_cC - l.p) * d,0.0) && (((NQ(t.tr,d) || !g_altMode) || l.idmHit) || IsNa(l.idmP))) {
         bool isCho=NQ(t.tr,d);
         if (EQ(d,1.0)) {
            t.eu=isCho ? 2.0 : 1.0;
         } else {
            t.ed=isCho ? 2.0 : 1.0;
         }
         double rp=NA;
         double rb=NA;
         f_retExt(e, l.b, EQ(d,-1.0), true, rp, rb);
         if (!IsNa(rp)) {
            m_TLvl_lvSet(o, e, rp, rb, EQ(d,-1.0));
         }
         t.sg=(!isCho && l.idmHit) && !IsNa(rb);
         t.tr=d;
         return(m_TLvl_lvClr(l));
      } else {
         if (GT((x - l.p) * d,0.0)) {
            if (IsNa(l.ref)) {
               double rp_=NA;
               double rb_=NA;
               f_retExt(e, l.b, EQ(d,-1.0), false, rp_, rb_);
               l.ref=rp_;
            }
            if (IsNa(l.swp) || GT((x - l.swp) * d,0.0)) {
               l.swp=x;
               l.swpB=g_cI;
               l.swpT=false;
            }
            if ((((g_altMode && !(l.idmHit)) && !IsNa(l.idmP)) && GT((g_cC - l.p) * d,0.0)) && !IsNa(l.swp)) {
               m_TLvl_lvSet(l, e, l.swp, l.swpB, EQ(d,1.0));
               l.swpT=false;
            }
         }
         if ((((!IsNa(l.swpB) && EQ(l.swpB,g_cI)) && EQ(t.tr,d)) && !IsNa(l.ref)) && LT((y - l.ref) * d,0.0)) {
            l.swpT=true;
         }
         if ((((EQ(t.tr,d) && !IsNa(l.swp)) && !IsNa(l.ref)) && LT((y - l.ref) * d,0.0)) && (!(l.swpT) || f_swpConf(Pick_ArrD(EQ(d,1.0),e.pvHB,e.pvLB), l.swpB))) {
            return(m_TLvl_lvSet(l, e, l.swp, l.b, EQ(d,1.0)));
         } else {
            return(false);
         }
      }
   } else {
      return(false);
   }
}
double f_tier(Eng *e, Tier *t, bool rst, double anc, double aPhP, double aPhB, double aPlP, double aPlB)
{
   t.eu=0.0;
   t.ed=0.0;
   if (rst) {
      t.tr=0.0;
      t.anc=NA;
      t.sg=false;
      m_TLvl_lvClr(t.c);
      m_TLvl_lvClr(t.f);
   }
   if (IsNa(t.anc) && !IsNa(anc)) {
      t.anc=anc;
      f_tSeed(e, t, 1.0);
      f_tSeed(e, t, -1.0);
   }
   if (!rst && !IsNa(t.anc)) {
      f_tAdopt(e, t, 1.0, aPhP, aPhB);
      f_tAdopt(e, t, -1.0, aPlP, aPlB);
      TLvl *c=t.c;
      TLvl *f=t.f;
      if (((!IsNa(c.p) && !(c.idmHit)) && !IsNa(c.idmP)) && LT(g_cL,c.idmP)) {
         c.idmHit=true;
      }
      if (((!IsNa(f.p) && !(f.idmHit)) && !IsNa(f.idmP)) && GT(g_cH,f.idmP)) {
         f.idmHit=true;
      }
      f_tBrk(e, t, 1.0);
      f_tBrk(e, t, -1.0);
   }
   bool ev=(rst || GT(t.eu,0.0)) || GT(t.ed,0.0);
   t.hi=(ev || IsNa(t.hi)) ? g_cH : Mx(t.hi,g_cH);
   t.lo=(ev || IsNa(t.lo)) ? g_cL : Mn(t.lo,g_cL);
   return(t.lo);
}
bool f_pq(ArrD *ap, ArrD *ab, double p, double b, double cap)
{
   ap.push(p);
   ab.push(b);
   if (GT(ab.size(),cap)) {
      ap.shift();
      ab.shift();
   }
   return(true);
}
SLine *f_mAdopt(Eng *e, SLine *s, double p, double b, double d)
{
   SLine *r=s;
   if (!IsNa(p)) {
      bool sw=false;
      bool eq=false;
      if (!(s==NULL)) {
         sw=!IsNa(s.swpP);
         eq=EQ(p,s.price);
      }
      if (EQ(e.tr,0.0) ? (((EQ(d,1.0) ? GE(p,e.aH) : LE(p,e.aL)) && !sw) && !eq) : (s==NULL)) {
         r=mkSLine(p, b, (EQ(e.tr,-d) ? 2.0 : 0.0) + (EQ(d,1.0) ? 0.0 : 1.0));
         m_SLine_armIdm(r, e);
      }
   }
   return(r);
}
bool f_idmChk(SLine *s, double d)
{
   if (((!(s==NULL) && !(s.idmHit)) && !IsNa(s.idmP)) && (EQ(d,1.0) ? LT(g_cL,s.idmP) : GT(g_cH,s.idmP))) {
      s.idmHit=true;
   }
   return(true);
}
void f_mSide(Eng *e, SLine *s0, SLine *o0, double d, SLine *&r0_, SLine *&r1_, double &r2_, bool &r3_, bool &r4_, bool &r5_)
{
   SLine *s=s0;
   SLine *o=o0;
   double td=e.tr;
   bool cho=false;
   bool bos=false;
   bool sg=false;
   if (!(s==NULL) && GT(g_cI,s.born)) {
      double ex=EQ(d,1.0) ? g_cH : g_cL;
      if ((EQ(d,1.0) ? GT(g_cC,s.price) : LT(g_cC,s.price)) && (((EQ(td,-d) || !g_altMode) || s.idmHit) || IsNa(s.idmP))) {
         bool isCho=EQ(td,-d);
         cho=isCho;
         bos=!isCho;
         double rp=NA;
         double rb=NA;
         f_retExt(e, s.x1, EQ(d,-1.0), true, rp, rb);
         if (!IsNa(rp)) {
            o=mkSLine(rp, rb, EQ(d,1.0) ? 3.0 : 2.0);
            m_SLine_armIdm(o, e);
         }
         sg=(!isCho && s.idmHit) && !IsNa(rp);
         td=d;
         s=NULL;
      } else {
         if (EQ(d,1.0) ? GT(ex,s.price) : LT(ex,s.price)) {
            if (IsNa(s.swpP) || (EQ(d,1.0) ? GT(ex,s.swpP) : LT(ex,s.swpP))) {
               s.swpP=ex;
               s.swpB=g_cI;
               s.swpT=false;
            }
            if ((((g_altMode && !(s.idmHit)) && !IsNa(s.idmP)) && (EQ(d,1.0) ? GT(g_cC,s.price) : LT(g_cC,s.price))) && !IsNa(s.swpP)) {
               double mp=s.swpP;
               double mb=s.swpB;
               double md=s.sid;
               s=mkSLine(mp, mb, md);
               m_SLine_armIdm(s, e);
            }
         }
         if (!IsNa(s.swpP) && IsNa(s.refP)) {
            double rfp=NA;
            double rfb=NA;
            f_retExt(e, s.x1, EQ(d,-1.0), false, rfp, rfb);
            s.refP=rfp;
         }
         bool rh=!IsNa(s.refP) && (EQ(d,1.0) ? LT(g_cL,s.refP) : GT(g_cH,s.refP));
         if (((!IsNa(s.swpB) && EQ(s.swpB,g_cI)) && EQ(td,d)) && rh) {
            s.swpT=true;
         }
         if (((EQ(td,d) && !IsNa(s.swpP)) && rh) && (!(s.swpT) || f_swpConf(Pick_ArrD(EQ(d,1.0),e.mnHB,e.mnLB), s.swpB))) {
            double sp=s.swpP;
            double sb=s.x1;
            if (!IsNa(sp)) {
               double sd=s.sid;
               s=mkSLine(sp, sb, sd);
               m_SLine_armIdm(s, e);
            }
         }
      }
   }
   r0_=s;
   r1_=o;
   r2_=td;
   r3_=cho;
   r4_=bos;
   r5_=sg;
   return;
}
Tier *f_tNew()
{
   return(New_Tier_1(0.0, NA, New_TLvl_1(), New_TLvl_1(), 0.0, 0.0, NA, NA, false));
}
Eng *f_eNew()
{
   return(New_Eng_1(NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), New_SwingTracker_1(true, NA, NA, 0.0, NA, false), New_SwingTracker_1(false, NA, NA, 0.0, NA, false), New_SwingTracker_1(true, NA, NA, 0.0, NA, false), New_SwingTracker_1(false, NA, NA, 0.0, NA, false), f_tNew(), f_tNew(), f_tNew()));
}
bool f_eBar(Eng *e, bool full)
{
   e.bH.push(g_cH);
   e.bL.push(g_cL);
   e.bD.push(GT(g_cC,g_cO) ? 1.0 : (LT(g_cC,g_cO) ? -1.0 : 0.0));
   double _bufSz=e.bH.size();
   if (_bufSz > 5150.0) {
      e.bH=e.bH.slice(_bufSz - 4900.0, _bufSz).copy();
      e.bL=e.bL.slice(_bufSz - 4900.0, _bufSz).copy();
      e.bD=e.bD.slice(_bufSz - 4900.0, _bufSz).copy();
   }
   e.aH=IsNa(e.aH) ? g_cH : Mx(e.aH,g_cH);
   e.aL=IsNa(e.aL) ? g_cL : Mn(e.aL,g_cL);
   double q=e.bH.size();
   if ((g_cI >= 2.0) && (q >= 3.0)) {
      double l1=e.bL.get(q - 2.0);
      double h1=e.bH.get(q - 2.0);
      if (LT(l1,e.bL.get(q - 3.0)) && LT(l1,g_cL)) {
         f_pq(e.msLP, e.msLB, l1, g_cI - 1.0, 200.0);
      }
      if (GT(h1,e.bH.get(q - 3.0)) && GT(h1,g_cH)) {
         f_pq(e.msHP, e.msHB, h1, g_cI - 1.0, 200.0);
      }
   }
   double phP=NA;
   double phB=NA;
   m_SwingTracker_update(e.hT, (e.f==NULL) ? NA : e.f.price, phP, phB);
   double plP=NA;
   double plB=NA;
   m_SwingTracker_update(e.lT, (e.c==NULL) ? NA : e.c.price, plP, plB);
   e.phP=phP;
   e.plP=plP;
   if (!IsNa(phP)) {
      e.mnHB.push(phB);
      if (e.mnHB.size() > 300.0) {
         e.mnHB.shift();
      }
   }
   if (!IsNa(plP)) {
      e.mnLB.push(plB);
      if (e.mnLB.size() > 300.0) {
         e.mnLB.shift();
      }
   }
   double aPhP=NA;
   double aPhB=NA;
   double aPlP=NA;
   double aPlB=NA;
   if (full) {
      if (e.hH) {
         double _ph=NA;
         double _phb=NA;
         m_SwingTracker_update(e.aHT, e.tI.f.p, _ph, _phb);
         aPhP=_ph;
         aPhB=_phb;
      }
      if (e.hL) {
         double _pl=NA;
         double _plb=NA;
         m_SwingTracker_update(e.aLT, e.tI.c.p, _pl, _plb);
         aPlP=_pl;
         aPlB=_plb;
      }
      if (!IsNa(aPhP)) {
         e.hH=false;
         e.hL=true;
         e.lAH=aPhP;
         double _rlp=NA;
         double _rlb=NA;
         f_retExt(e, aPhB, false, false, _rlp, _rlb);
         bool _useNow=IsNa(_rlp) || LE(g_cL,_rlp);
         m_SwingTracker_rearm(e.aLT, e, _useNow ? g_cL : _rlp, _useNow ? g_cI : _rlb);
      }
      if (!IsNa(aPlP)) {
         e.hL=false;
         e.hH=true;
         e.lAL=aPlP;
         double _rhp=NA;
         double _rhb=NA;
         f_retExt(e, aPlB, true, false, _rhp, _rhb);
         bool _useNowH=IsNa(_rhp) || GE(g_cH,_rhp);
         m_SwingTracker_rearm(e.aHT, e, _useNowH ? g_cH : _rhp, _useNowH ? g_cI : _rhb);
      }
      if ((!(e.hH) && !IsNa(e.lAH)) && GE(g_cH,e.lAH)) {
         e.hH=true;
         e.hL=false;
         m_SwingTracker_armHere(e.aHT);
      } else if ((!(e.hL) && !IsNa(e.lAL)) && LE(g_cL,e.lAL)) {
         e.hL=true;
         e.hH=false;
         m_SwingTracker_armHere(e.aLT);
      }
      if (!IsNa(aPhP)) {
         f_pq(e.pvHP, e.pvHB, aPhP, aPhB, 300.0);
      }
      if (!IsNa(aPlP)) {
         f_pq(e.pvLP, e.pvLB, aPlP, aPlB, 300.0);
      }
   }
   e.aPhP=aPhP;
   e.aPhB=aPhB;
   e.aPlP=aPlP;
   e.aPlB=aPlB;
   e.c=f_mAdopt(e, e.c, phP, phB, 1.0);
   e.f=f_mAdopt(e, e.f, plP, plB, -1.0);
   f_idmChk(e.c, 1.0);
   f_idmChk(e.f, -1.0);
   SLine *_cs=NULL;
   SLine *_cf=NULL;
   double _ct=NA;
   bool _cc=false;
   bool _cb=false;
   bool _cg=false;
   f_mSide(e, e.c, e.f, 1.0, _cs, _cf, _ct, _cc, _cb, _cg);
   e.c=_cs;
   e.f=_cf;
   e.tr=_ct;
   SLine *_fs=NULL;
   SLine *_fc=NULL;
   double _ft=NA;
   bool _fcc=false;
   bool _fb=false;
   bool _fg=false;
   f_mSide(e, e.f, e.c, -1.0, _fs, _fc, _ft, _fcc, _fb, _fg);
   e.f=_fs;
   e.c=_fc;
   e.tr=_ft;
   Tier *m=e.tM;
   m.eu=_cc ? 2.0 : (_cb ? 1.0 : 0.0);
   m.ed=_fcc ? 2.0 : (_fb ? 1.0 : 0.0);
   bool mainEvt=GT(m.eu,0.0) || GT(m.ed,0.0);
   if (mainEvt) {
      m.sg=_cg || _fg;
      m.hi=g_cH;
      m.lo=g_cL;
   } else {
      m.hi=IsNa(m.hi) ? g_cH : Mx(m.hi,g_cH);
      m.lo=IsNa(m.lo) ? g_cL : Mn(m.lo,g_cL);
   }
   m.tr=e.tr;
   m.c.p=(e.c==NULL) ? NA : e.c.price;
   m.f.p=(e.f==NULL) ? NA : e.f.price;
   if (full) {
      double iAnchor=NA;
      if (EQ(e.tr,1.0)) {
         if (!(e.c==NULL)) {
            iAnchor=e.c.x1;
         }
      } else if (EQ(e.tr,-1.0)) {
         if (!(e.f==NULL)) {
            iAnchor=e.f.x1;
         }
      }
      f_tier(e, e.tI, mainEvt, iAnchor, aPhP, aPhB, aPlP, aPlB);
      f_tier(e, e.tN, (mainEvt || GT(e.tI.eu,0.0)) || GT(e.tI.ed,0.0), EQ(e.tI.tr,1.0) ? e.tI.c.b : (EQ(e.tI.tr,-1.0) ? e.tI.f.b : NA), aPhP, aPhB, aPlP, aPlB);
   }
   return(true);
}
bool f_push(ArrD *_av, ArrD *_ad, double _v, double _d)
{
   _av.push(_v);
   _ad.push(_d);
   if (GT(_av.size(),g_exN)) {
      _av.shift();
      _ad.shift();
   }
   return(true);
}
bool f_fall(ArrD *_a)
{
   bool _ok=GE(_a.size(),g_exN);
   if (_ok) {
      double w_35=1.0, e_33=_a.size() - 1.0, q_34=(w_35<=e_33 ? 1.0 : -1.0);
      for (double j=w_35; q_34>0.0 ? j<=e_33 : j>=e_33; j+=q_34) {
         if (GE(_a.get(j),_a.get(j - 1.0))) {
            _ok=false;
         }
      }
   }
   return(_ok);
}
bool f_hit(double _t)
{
   return(GT(b_tclose,_t - (g_nwB * 60000.0)) && LT(b_time,_t + (g_nwAft * 60000.0)));
}
ZA *f_zA()
{
   return(New_ZA_1(NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA)));
}
void m_ZA_add(ZA *a, double t, double b, double k)
{
   a.t.push(t);
   a.b.push(b);
   a.id.push(k);
}
double m_ZA_cut(ZA *a, double i)
{
   a.t.remove(i);
   a.b.remove(i);
   return(a.id.remove(i));
}
bool m_ZA_trim(ZA *a, double mx)
{
   while (GT(a.id.size(),mx)) {
      m_ZA_cut(a, 0.0);
   }
   return(true);
}
ArrD *m_ZA_touch(ZA *a, bool up, double n)
{
   ArrD *hit=NewArrD(0,NA);
   if (GT(n,0.0)) {
      double w_41=n - 1.0, e_39=0.0, q_40=(w_41<=e_39 ? 1.0 : -1.0);
      for (double i=w_41; q_40>0.0 ? i<=e_39 : i>=e_39; i+=q_40) {
         if (up ? LE(b_low,a.t.get(i)) : GE(b_high,a.b.get(i))) {
            hit.push(a.id.get(i));
            m_ZA_cut(a, i);
         }
      }
   }
   m_ZA_trim(a, 8.0);
   return(hit);
}
double m_ZA_rel(ZA *w, ZA *o, ArrD *hit)
{
   double n=0.0;
   for (int j_42=0; j_42<hit.n; j_42++) {
      double key=hit.at(j_42);
      double j=w.id.indexof(key);
      if (j >= 0.0) {
         m_ZA_add(o, w.t.get(j), w.b.get(j), key);
         m_ZA_cut(w, j);
         n+=1.0;
      }
   }
   m_ZA_trim(w, 60.0);
   return(n);
}
void f_zones(ZS *z, bool nb, double h1, double l1, double h3, double l3, double o3, double c3, bool &r0_, bool &r1_, bool &r2_, bool &r3_)
{
   bool bu=((nb && !IsNa(l1)) && !IsNa(h3)) && GT(l1,h3);
   bool be=((nb && !IsNa(h1)) && !IsNa(l3)) && LT(h1,l3);
   bool bo=bu && (!(z.pU) || ((!IsNa(c3) && !IsNa(o3)) && LT(c3,o3)));
   bool so=be && (!(z.pD) || ((!IsNa(c3) && !IsNa(o3)) && GT(c3,o3)));
   if (nb) {
      z.pU=bu;
      z.pD=be;
   }
   if (bu) {
      m_ZA_add(z.fu, l1, h3, b_index);
   }
   if (be) {
      m_ZA_add(z.fd, l3, h1, b_index);
   }
   if (bo) {
      m_ZA_add(z.wu, h3, l3, b_index);
   }
   if (so) {
      m_ZA_add(z.wd, h3, l3, b_index);
   }
   ArrD *hu=m_ZA_touch(z.fu, true, z.fu.id.size());
   ArrD *hd=m_ZA_touch(z.fd, false, z.fd.id.size());
   double nu=m_ZA_rel(z.wu, z.ou, hu);
   double nd=m_ZA_rel(z.wd, z.od, hd);
   r0_=hu.size() > 0.0;
   r1_=hd.size() > 0.0;
   r2_=m_ZA_touch(z.ou, true, z.ou.id.size() - nu).size() > 0.0;
   r3_=m_ZA_touch(z.od, false, z.od.id.size() - nd).size() > 0.0;
   return;
}
bool f_swp(ArrD *a, bool up)
{
   bool r=false;
   if (a.size() > 0.0) {
      double w_45=a.size() - 1.0, e_43=0.0, q_44=(w_45<=e_43 ? 1.0 : -1.0);
      for (double j=w_45; q_44>0.0 ? j<=e_43 : j>=e_43; j+=q_44) {
         double v=a.get(j);
         if (up ? GT(b_high,v) : LT(b_low,v)) {
            r=r || (up ? LT(b_close,v) : GT(b_close,v));
            a.remove(j);
         }
      }
   }
   return(r);
}
bool f_lvl(ArrD *a, double v, double mx)
{
   if (!IsNa(v)) {
      a.push(v);
      if (GT(a.size(),mx)) {
         a.shift();
      }
   }
   return(true);
}
double f_eq(double p, double b, double q, double qb, bool up)
{
   double r=NA;
   if ((((!IsNa(p) && !IsNa(q)) && GT(b,qb)) && LE(b - qb,300.0)) && LE(MathAbs(p - q),0.1 * g_atrV)) {
      double m=up ? Mx(p,q) : Mn(p,q);
      bool ok=true;
      double sz=g_eC.bH.size();
      double j1=Mx(0.0,(qb - b_index) + sz);
      double j2=((b - b_index) + sz) - 2.0;
      if (LE(j1,j2)) {
         double w_48=j1, e_46=j2, q_47=(w_48<=e_46 ? 1.0 : -1.0);
         for (double j=w_48; q_47>0.0 ? j<=e_46 : j>=e_46; j+=q_47) {
            if (up ? GT(g_eC.bH.get(j),m) : LT(g_eC.bL.get(j),m)) {
               ok=false;
               break;
            }
         }
      }
      r=ok ? m : NA;
   }
   return(r);
}
void f_poi(double d, double since, bool incl, double win, double &r0_, string &r1_, bool &r2_)
{
   double p=0.0;
   string t="";
   for (double i=0.0; i<=5.0; i++) {
      double b=EQ(d,1.0) ? g_lpB.get(i) : g_lpS.get(i);
      if ((g_PO.get(i) && (incl ? GE(b,since) : GT(b,since))) && LT(b_index - b,win)) {
         p+=g_PP.get(i);
         t+=(("\n+" + TS(g_PP.get(i))) + "  ") + g_PN.get(i);
      }
   }
   r0_=p;
   r1_=t;
   r2_=t != "";
   return;
}
bool m_Cd_take(Cd *cd, double c, double ty, double k, bool a, string tx, double l)
{
   if ((a || (g_grMode == "A and B")) && GT(c,cd.c)) {
      cd.c=c;
      cd.ty=ty;
      cd.lv=k;
      cd.a=a;
      cd.tx=tx;
      cd.l=l;
   }
   return(true);
}
string f_pt(double p, string t)
{
   return((("\n+" + TS(p)) + "  ") + t);
}
double f_xMin(string hm)
{
   double h=TrI(SNum(SSub(hm, 0.0, 2.0)));
   double m=TrI(SNum(SSub(hm, 3.0, 5.0)));
   return((IsNa(h) || IsNa(m)) ? -1.0 : ((h * 60.0) + m));
}
void Part1()
{
   g_gX1="STRATEGY 1. Trades";
   g_gX2="STRATEGY 2. Position size";
   g_gX3="STRATEGY 3. Loss recovery";
   g_gX4="STRATEGY 4. Account protection";
   g_gX5="STRATEGY 5. Alerts - TheConnector";
   g_gS1="5. SMC structure (the legs)";
   g_gS2="6. Signal types";
   g_gS3="7. Context points (supply / demand points)";
   g_gA="8. Data engine";
   g_g22="9. Volume spike";
   g_g23="10. Absorption";
   g_g24="11. Exhaustion";
   g_g25="12. Delta per candle";
   g_g26="13. Cumulative delta (CVD)";
   g_g27="14. Delta divergence (pivots also used by MFI / OBV / RSI)";
   g_g28="15. Stopping volume";
   g_g29="16. Effort vs result (VSA)";
   g_g30="17. No supply / no demand";
   g_g31="18. Delta flip";
   g_g32="19. Imbalance stacking";
   g_g33="F33. Footprint (Premium plan + real volume)";
   g_g34="20. MFI divergence";
   g_g35="21. OBV divergence";
   g_g36="22. RSI divergence";
   g_g37="23. Kill zones (New York clock)";
   g_g38="24. News filter (US high-impact)";
   g_g39="25. ATR filter";
   g_g40="26. Session / day filter (IST)";
   g_gI="27. Signal logic";
   g_gH="28. HTF bias (EMA)";
   g_gJ="29. Stop and targets (TP1-TP4)";
   g_gK="K48-50. Display and alerts";
   g_NY="America/New_York";
   g_IST="Asia/Kolkata";
   g_chS=b_csec;
   g_datS=g_oSymOn ? g_oSym : b_sym;
   g_ltfSel=(g_ltfIn == "Auto") ? (LE(g_chS,60.0) ? "" : (LE(g_chS,1800.0) ? "1" : (LE(g_chS,7200.0) ? "5" : (LE(g_chS,14400.0) ? "15" : "60")))) : ((g_ltfIn == "1m") ? "1" : ((g_ltfIn == "5m") ? "5" : ((g_ltfIn == "15m") ? "15" : g_ltfIn)));
   g_sameTf=!g_oSymOn && ((g_ltfSel == "") || GE(TfSecs(g_ltfSel),g_chS));
   g_ltfUse=((g_ltfSel == "") || GE(TfSecs(g_ltfSel),g_chS)) ? b_per : g_ltfSel;
   if (b_index==0) {
      g_vSeen=0.0;
   }
   g_dlL=NA;
   g_vvL=NA;
   if (!g_sameTf) {
      FeedLtf((g_oSymOn ? g_oSym : ""), g_ltfUse, g_aO, g_aH, g_aL, g_aC, g_aT, g_aV);
      double nA=g_aC.size();
      if (nA > 0.0) {
         g_dlL=0.0;
         g_vvL=0.0;
         double w_15=0.0, e_13=nA - 1.0, q_14=(w_15<=e_13 ? 1.0 : -1.0);
         for (double k=w_15; q_14>0.0 ? k<=e_13 : k>=e_13; k+=q_14) {
            double v1=Nz(g_aV.get(k),0.0);
            g_dlL+=f_dl(g_aO.get(k), g_aH.get(k), g_aL.get(k), g_aC.get(k), v1);
            g_vvL+=v1;
         }
      }
   }
   g_vSeen+=g_sameTf ? Nz(b_vol,0.0) : Nz(g_vvL,0.0);
   g_dq=(g_dMode == "Off") ? 0.0 : ((g_dMode == "Futures (real volume)") ? 2.0 : ((g_dMode == "Estimated (tick volume)") ? 1.0 : (LE(g_vSeen,0.0) ? 0.0 : 1.0)));
   g_dl=(g_dq == 0.0) ? NA : (g_sameTf ? f_dl(b_open, b_high, b_low, b_close, Nz(b_vol,0.0)) : g_dlL);
   g_vv=(g_dq == 0.0) ? NA : (g_sameTf ? b_vol : g_vvL);
   g_hasF=!IsNa(g_dl) && GT(g_vv,0.0);
   g_pct=g_hasF ? Div(g_dl,g_vv) : NA;
   g_conf=true;
   if (b_index==0) {
      g_cO=NA;
   }
   if (b_index==0) {
      g_cH=NA;
   }
}
void Part2()
{
   if (b_index==0) {
      g_cL=NA;
   }
   if (b_index==0) {
      g_cC=NA;
   }
   if (b_index==0) {
      g_cI=0.0;
   }
   g_HTF=LE(g_chS,60.0) ? "15" : (LE(g_chS,300.0) ? "60" : (LE(g_chS,900.0) ? "240" : (LE(g_chS,3600.0) ? "D" : (LE(g_chS,14400.0) ? "W" : "M"))));
   if (b_index==0) {
      g_xH=f_hxNew(g_HTF);
   }
   if (b_index==0) {
      g_xE=f_hxNew((g_hbTf == "") ? g_HTF : g_hbTf);
   }
   if (b_index==0) {
      g_xD=f_hxNew("D");
   }
   if (b_index==0) {
      g_xW=f_hxNew("W");
   }
   if (b_index==0) {
      g_xM=f_hxNew("M");
   }
   if (b_index==0) {
      g_eH=f_eNew();
   }
   if (b_index==0) {
      g_nH=0.0;
   }
   if (b_index==0) {
      g_hE=NA;
   }
   for (double w=0.0; w<=4.0; w++) {
      Hx *x=Pick_Hx(EQ(w,0.0),g_xH,Pick_Hx(EQ(w,1.0),g_xE,Pick_Hx(EQ(w,2.0),g_xD,Pick_Hx(EQ(w,3.0),g_xW,g_xM))));
      f_hxBar(x);
      double m=0.0;
      if (b_index == 0.0) {
         FeedPre(x.tf, g_pO, g_pH, g_pL, g_pC);
         m=g_pO.size();
      }
      double m1=x.dn ? 1.0 : MathMax(m - 1.0,0.0);
      if (m1 > 0.0) {
         double w_30=0.0, e_28=m1 - 1.0, q_29=(w_30<=e_28 ? 1.0 : -1.0);
         for (double j=w_30; q_29>0.0 ? j<=e_28 : j>=e_28; j+=q_29) {
            if (b_index == 0.0) {
               f_hxDone(x, g_pO.get(j), g_pH.get(j), g_pL.get(j), g_pC.get(j));
            }
            if (EQ(w,0.0)) {
               g_cO=x.o1;
               g_cH=x.h1;
               g_cL=x.l1;
               g_cC=x.c1;
               g_cI=g_nH;
               g_nH+=1.0;
               f_eBar(g_eH, false);
            }
            if (EQ(w,1.0)) {
               g_hE=f_rma(x.em, x.c1, g_hbLen, Div(2.0,g_hbLen + 1.0));
            }
         }
      }
      if ((b_index == 0.0) && (m > 0.0)) {
         x.o=g_pO.get(m - 1.0);
         x.h=Mx(x.h,g_pH.get(m - 1.0));
         x.l=Mn(x.l,g_pL.get(m - 1.0));
      }
   }
   g_tH=g_eH.tM;
}
void Part3()
{
   g_qTr=g_tH.tr;
   g_qS=EQ(g_qTr,1.0) ? Nz(g_tH.f.p,g_tH.lo) : (EQ(g_qTr,-1.0) ? Nz(g_tH.c.p,g_tH.hi) : NA);
   g_qX=EQ(g_qTr,1.0) ? g_tH.hi : (EQ(g_qTr,-1.0) ? g_tH.lo : NA);
   g_qh1=g_xH.h1;
   g_ql1=g_xH.l1;
   g_qh3=g_xH.h3;
   g_ql3=g_xH.l3;
   g_qo3=g_xH.o3;
   g_qc3=g_xH.c3;
   g_cO=b_open;
   g_cH=b_high;
   g_cL=b_low;
   g_cC=b_close;
   g_cI=b_index;
   if (b_index==0) {
      g_eC=f_eNew();
   }
   g_lvPrev=NewArrD(0,NA);
   Arr_Tier *h_31=NewArr_Tier(0,NULL);
   h_31.push(g_eC.tM);
   h_31.push(g_eC.tI);
   h_31.push(g_eC.tN);
   for (int j_32=0; j_32<h_31.n; j_32++) {
      Tier *t=h_31.at(j_32);
      g_lvPrev.push(t.c.p);
      g_lvPrev.push(t.f.p);
      g_lvPrev.push(EQ(t.tr,1.0) ? t.hi : NA);
      g_lvPrev.push(EQ(t.tr,-1.0) ? t.lo : NA);
   }
   f_eBar(g_eC, true);
   g_rng=b_high - b_low;
   if (b_index==0) {
      g_q1=f_sq();
   }
   if (b_index==0) {
      g_q2=f_sq();
   }
   if (b_index==0) {
      g_q3=f_sq();
   }
   if (b_index==0) {
      g_q4=f_sq();
   }
   if (b_index==0) {
      g_q5=f_sq();
   }
   if (b_index==0) {
      g_q6=f_sq();
   }
   if (b_index==0) {
      g_q7=f_sq();
   }
   if (b_index==0) {
      g_q8=f_sq();
   }
   if (b_index==0) {
      g_q9=f_sq();
   }
   if (b_index==0) {
      g_q10=f_sq();
   }
   if (b_index==0) {
      g_q11=f_sq();
   }
   if (b_index==0) {
      g_q12=f_sq();
   }
   if (b_index==0) {
      g_q13=f_sq();
   }
}
void Part4()
{
   if (b_index==0) {
      g_r1=New_Rm_1();
   }
   if (b_index==0) {
      g_r2=New_Rm_1();
   }
   if (b_index==0) {
      g_r3=New_Rm_1();
   }
   g_avV0=Div(f_sum(g_q1, g_vv, g_aLen),g_aLen);
   g_avV=HAt(h_avV0,g_avV0,1.0);
   g_avR0=Div(f_sum(g_q2, g_rng, g_aLen),g_aLen);
   g_avR=HAt(h_avR0,g_avR0,1.0);
   g_atrV=f_rma(g_r1, (b_index == 0.0) ? g_rng : Mx(g_rng,Mx(MathAbs(b_high - HAt(h_close,b_close,1.0)),MathAbs(b_low - HAt(h_close,b_close,1.0)))), g_atLen, Div(1.0,g_atLen));
   g_atrAvg=f_sum(g_q3, g_atrV, 100.0) / 100.0;
   g_dKD=Cal_dayofmonth(b_time + 25200000.0,g_NY);
   g_dNw=(b_index > 0.0) && NQ(g_dKD,HAt(h_dKD,g_dKD,1.0));
   g_wdM=Mod(Cal_dayofweek(b_time + 25200000.0,g_NY) + 5.0,7.0);
   g_wNw=(b_index > 0.0) && (LT(g_wdM,HAt(h_wdM,g_wdM,1.0)) || GE(b_time - HAt(h_time,b_time,1.0),604800000.0));
   g_cvRst=(g_cvR == "Session") ? g_dNw : ((g_cvR == "Never") ? false : ((g_cvR == "Week") ? g_wNw : g_dNw));
   if (b_index==0) {
      g_cvd=0.0;
   }
   if (b_index==0) {
      g_cvId=0.0;
   }
   if (g_cvRst) {
      g_cvd=0.0;
      g_cvId+=1.0;
   }
   g_cvd+=Nz(g_dl,0.0);
   g_vz=Nz(g_vv,0.0);
   g_hc3=(b_high+b_low+b_close)/3.0;
   g_mfUp=f_sum(g_q4, GT(g_hc3,HAt(h_hc3,g_hc3,1.0)) ? (g_hc3 * g_vz) : 0.0, g_mfLen);
   g_mfDn=f_sum(g_q5, LT(g_hc3,HAt(h_hc3,g_hc3,1.0)) ? (g_hc3 * g_vz) : 0.0, g_mfLen);
   g_mfi=GT(g_mfDn,0.0) ? (100.0 - Div(100.0,1.0 + Div(g_mfUp,g_mfDn))) : (GT(g_mfUp,0.0) ? 100.0 : NA);
   g_chg=b_close - HAt(h_close,b_close,1.0);
   if (b_index==0) {
      g_obv=0.0;
   }
   g_obv+=Sgn(Nz(g_chg,0.0)) * g_vz;
   g_rUp=f_rma(g_r2, IsNa(g_chg) ? NA : Mx(g_chg,0.0), g_rsLen, Div(1.0,g_rsLen));
   g_rDn=f_rma(g_r3, IsNa(g_chg) ? NA : Mx(-g_chg,0.0), g_rsLen, Div(1.0,g_rsLen));
   g_rsi=(IsNa(g_rUp) || IsNa(g_rDn)) ? NA : (EQ(g_rDn,0.0) ? 100.0 : (100.0 - Div(100.0,1.0 + Div(g_rUp,g_rDn))));
   g_c0=(g_spOn && g_hasF) && GE(g_vv,g_spX * g_avV);
   g_b0=g_c0 && GT(g_dl,0.0);
   g_s0=g_c0 && LT(g_dl,0.0);
   g_c1=((g_abOn && g_hasF) && GE(g_vv,g_abX * g_avV)) && LE(g_rng,g_abR * HAt(h_atrV,g_atrV,1.0));
   g_b1=g_c1 && (b_close >= ((b_high+b_low)/2.0));
   g_s1=g_c1 && (b_close < ((b_high+b_low)/2.0));
   g_exLo0=f_lowest(g_q6, b_low, g_exLook);
   g_nLo=LT(b_low,HAt(h_exLo0,g_exLo0,1.0));
   g_exHi0=f_highest(g_q7, b_high, g_exLook);
   g_nHi=GT(b_high,HAt(h_exHi0,g_exHi0,1.0));
   if (b_index==0) {
      g_eLv=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_eLd=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_eHv=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_eHd=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_eLb=NA;
   }
   if (b_index==0) {
      g_eHb=NA;
   }
}
void Part5()
{
   g_b2=false;
   g_s2=false;
   if ((g_exOn && g_hasF) && g_nLo) {
      if (GT(b_index - g_eLb,g_exGap)) {
         g_eLv.clear();
         g_eLd.clear();
      }
      f_push(g_eLv, g_eLd, g_vv, -g_dl);
      g_eLb=b_index;
      g_b2=((g_exCmp == "Delta") || f_fall(g_eLv)) && ((g_exCmp == "Volume") || f_fall(g_eLd));
   }
   if ((g_exOn && g_hasF) && g_nHi) {
      if (GT(b_index - g_eHb,g_exGap)) {
         g_eHv.clear();
         g_eHd.clear();
      }
      f_push(g_eHv, g_eHd, g_vv, g_dl);
      g_eHb=b_index;
      g_s2=((g_exCmp == "Delta") || f_fall(g_eHv)) && ((g_exCmp == "Volume") || f_fall(g_eHd));
   }
   g_b3=(g_sdOn && g_hasF) && GE(g_pct,g_sdP / 100.0);
   g_s3=(g_sdOn && g_hasF) && LE(g_pct,-g_sdP / 100.0);
   g_pLo=f_piv(g_q8, b_low, g_pvL, g_pvR, -1.0);
   g_pHi=f_piv(g_q9, b_high, g_pvL, g_pvR, 1.0);
   g_cvP=HAt(h_cvd,g_cvd,g_pvR);
   g_idP=HAt(h_cvId,g_cvId,g_pvR);
   g_hfP=HAtB(h_hasF,g_hasF,g_pvR);
   g_mfP=HAt(h_mfi,g_mfi,g_pvR);
   g_obP=HAt(h_obv,g_obv,g_pvR);
   g_rsP=HAt(h_rsi,g_rsi,g_pvR);
   if (b_index==0) {
      g_lP=NA;
   }
   if (b_index==0) {
      g_lB=NA;
   }
   if (b_index==0) {
      g_lCv=NA;
   }
   if (b_index==0) {
      g_lId=NA;
   }
   if (b_index==0) {
      g_lHf=false;
   }
   if (b_index==0) {
      g_lMf=NA;
   }
   if (b_index==0) {
      g_lOb=NA;
   }
   if (b_index==0) {
      g_lRs=NA;
   }
   if (b_index==0) {
      g_hP=NA;
   }
   if (b_index==0) {
      g_hB=NA;
   }
   if (b_index==0) {
      g_hCv=NA;
   }
   if (b_index==0) {
      g_hId=NA;
   }
   if (b_index==0) {
      g_hHf=false;
   }
   if (b_index==0) {
      g_hMf=NA;
   }
}
void Part6()
{
   if (b_index==0) {
      g_hOb=NA;
   }
   if (b_index==0) {
      g_hRs=NA;
   }
   g_b4=false;
   g_s4=false;
   g_b11=false;
   g_s11=false;
   g_b12=false;
   g_s12=false;
   g_b13=false;
   g_s13=false;
   if (!IsNa(g_pLo)) {
      double bb=b_index - g_pvR;
      if ((!IsNa(g_lB) && LE(bb - g_lB,g_pvMax)) && LT(g_pLo,g_lP)) {
         bool vOk=g_hfP && g_lHf;
         g_b4=((g_dvOn && vOk) && EQ(g_idP,g_lId)) && GT(g_cvP,g_lCv);
         g_b11=(g_mfOn && vOk) && GT(g_mfP,g_lMf);
         g_b12=(g_obOn && vOk) && GT(g_obP,g_lOb);
         g_b13=g_rsOn && GT(g_rsP,g_lRs);
      }
      g_lP=g_pLo;
      g_lB=bb;
      g_lCv=g_cvP;
      g_lId=g_idP;
      g_lHf=g_hfP;
      g_lMf=g_mfP;
      g_lOb=g_obP;
      g_lRs=g_rsP;
   }
   if (!IsNa(g_pHi)) {
      double bb_=b_index - g_pvR;
      if ((!IsNa(g_hB) && LE(bb_ - g_hB,g_pvMax)) && GT(g_pHi,g_hP)) {
         bool vOk_=g_hfP && g_hHf;
         g_s4=((g_dvOn && vOk_) && EQ(g_idP,g_hId)) && LT(g_cvP,g_hCv);
         g_s11=(g_mfOn && vOk_) && LT(g_mfP,g_hMf);
         g_s12=(g_obOn && vOk_) && LT(g_obP,g_hOb);
         g_s13=g_rsOn && LT(g_rsP,g_hRs);
      }
      g_hP=g_pHi;
      g_hB=bb_;
      g_hCv=g_cvP;
      g_hId=g_idP;
      g_hHf=g_hfP;
      g_hMf=g_mfP;
      g_hOb=g_obP;
      g_hRs=g_rsP;
   }
   g_loC=f_lowest(g_q10, b_low, g_stC);
   g_hiC=f_highest(g_q11, b_high, g_stC);
   g_loS=f_lowest(g_q12, b_low, g_stLook);
   g_hiS=f_highest(g_q13, b_high, g_stLook);
   if (b_index==0) {
      g_svL=NA;
   }
   if (b_index==0) {
      g_svLb=NA;
   }
   if (b_index==0) {
      g_svH=NA;
   }
   if (b_index==0) {
      g_svHb=NA;
   }
   g_b5=false;
   g_s5=false;
   if (!IsNa(g_svLb) && EQ(b_index - g_svLb,g_stC)) {
      g_b5=g_stOn && GE(g_loC,g_svL);
      g_svLb=NA;
   }
}
void Part7()
{
   if (!IsNa(g_svHb) && EQ(b_index - g_svHb,g_stC)) {
      g_s5=g_stOn && LE(g_hiC,g_svH);
      g_svHb=NA;
   }
   if ((g_stOn && g_hasF) && GE(g_vv,g_stX * g_avV)) {
      if (LE(b_low,g_loS)) {
         g_svL=b_low;
         g_svLb=b_index;
      }
      if (GE(b_high,g_hiS)) {
         g_svH=b_high;
         g_svHb=b_index;
      }
   }
   g_c6=((g_evOn && g_hasF) && GE(g_vv,g_evX * g_avV)) && LE(g_rng,g_evR * g_avR);
   g_b6=g_c6 && (b_close < b_open);
   g_s6=g_c6 && (b_close > b_open);
   g_c7=(((g_nsOn && g_hasF) && LE(g_rng,g_nsR * g_avR)) && LT(g_vv,HAt(h_vv,g_vv,1.0))) && LT(g_vv,HAt(h_vv,g_vv,2.0));
   g_b7=g_c7 && (b_close < b_open);
   g_s7=g_c7 && (b_close > b_open);
   g_b8=((g_flOn && g_hasF) && LE(HAt(h_pct,g_pct,1.0),-g_flP / 100.0)) && GE(g_pct,g_flP / 100.0);
   g_s8=((g_flOn && g_hasF) && GE(HAt(h_pct,g_pct,1.0),g_flP / 100.0)) && LE(g_pct,-g_flP / 100.0);
   if (b_index==0) {
      g_skB=0.0;
   }
   if (b_index==0) {
      g_skS=0.0;
   }
   g_skB=(g_hasF && GE(g_pct,g_skP / 100.0)) ? (g_skB + 1.0) : 0.0;
   g_skS=(g_hasF && LE(g_pct,-g_skP / 100.0)) ? (g_skS + 1.0) : 0.0;
   g_b9=g_skOn && EQ(g_skB,g_skN);
   g_s9=g_skOn && EQ(g_skS,g_skN);
   g_b10=false;
   g_s10=false;
   g_b14=g_hbOn && GT(b_close,g_hE);
   g_s14=g_hbOn && LT(b_close,g_hE);
   g_inA=f_ses("2000-0000", g_NY);
   g_inL=f_ses("0200-0500", g_NY);
   g_inN=f_ses("0700-1000", g_NY);
   g_inC=f_ses("1000-1200", g_NY);
   g_kzOk=(((!g_kzOn || (g_kzA && g_inA)) || (g_kzL && g_inL)) || (g_kzN && g_inN)) || (g_kzC && g_inC);
   g_nyD=Cal_dayofmonth(b_time,g_NY);
   g_nyW=Cal_dayofweek(b_time,g_NY);
   if (b_index==0) {
      g_bDay=0.0;
   }
   if ((b_index == 0.0) || NQ(g_nyD,HAt(h_nyD,g_nyD,1.0))) {
      g_bDay=0.0;
      double w_38=1.0, e_36=g_nyD, q_37=(w_38<=e_36 ? 1.0 : -1.0);
      for (double k_=w_38; q_37>0.0 ? k_<=e_36 : k_>=e_36; k_+=q_37) {
         double w_=Mod(((g_nyW - 1.0) - (g_nyD - k_)) + 70.0,7.0) + 1.0;
         g_bDay+=(NQ(w_,7.0) && NQ(w_,1.0)) ? 1.0 : 0.0;
      }
   }
   g_wkd=NQ(g_nyW,7.0) && NQ(g_nyW,1.0);
   g_ny0=b_time - (((Cal_hour(b_time,g_NY) * 60.0) + Cal_minute(b_time,g_NY)) * 60000.0);
   g_t830=g_ny0 + (510.0 * 60000.0);
   g_t1000=g_ny0 + (600.0 * 60000.0);
   g_autoHit=(g_nwAuto && g_wkd) && (((EQ(g_nyW,5.0) || (EQ(g_nyW,6.0) && LE(g_nyD,7.0))) && f_hit(g_t830)) || (((g_bDay == 1.0) || (g_bDay == 3.0)) && f_hit(g_t1000)));
   g_newsBlk=g_nwOn && (((g_autoHit || (g_nw1On && f_hit(XTime(g_nw1T)))) || (g_nw2On && f_hit(XTime(g_nw2T)))) || (g_nw3On && f_hit(XTime(g_nw3T))));
   g_atBlk=g_atOn && ((GT(g_atBig,0.0) && GT(g_rng,g_atBig * HAt(h_atrV,g_atrV,1.0))) || (GT(g_atDead,0.0) && LT(g_atrV,g_atDead * g_atrAvg)));
   g_dI=Cal_dayofweek(b_time,g_IST);
   g_dayOk=EQ(g_dI,2.0) ? g_dMon : (EQ(g_dI,3.0) ? g_dTue : (EQ(g_dI,4.0) ? g_dWed : (EQ(g_dI,5.0) ? g_dThu : (EQ(g_dI,6.0) ? g_dFri : (EQ(g_dI,7.0) ? g_dSat : g_dSun)))));
   g_ssBlk=g_ssOn && (!f_ses(g_ssWin, g_IST) || !g_dayOk);
   g_fOk=((g_kzOk && !g_newsBlk) && !g_atBlk) && !g_ssBlk;
   if (b_index==0) {
      g_zC=New_ZS_1(f_zA(), f_zA(), f_zA(), f_zA(), f_zA(), f_zA());
   }
   if (b_index==0) {
      g_zH=New_ZS_1(f_zA(), f_zA(), f_zA(), f_zA(), f_zA(), f_zA());
   }
}
void Part8()
{
   g_zCfb=false;
   g_zCfs=false;
   g_zCob=false;
   g_zCos=false;
   f_zones(g_zC, b_index > 0.0, HAt(h_high,b_high,1.0), HAt(h_low,b_low,1.0), HAt(h_high,b_high,3.0), HAt(h_low,b_low,3.0), HAt(h_open,b_open,3.0), HAt(h_close,b_close,3.0), g_zCfb, g_zCfs, g_zCob, g_zCos);
   g_zHfb=false;
   g_zHfs=false;
   g_zHob=false;
   g_zHos=false;
   f_zones(g_zH, (b_index > 0.0) && g_xH.nw, g_qh1, g_ql1, g_qh3, g_ql3, g_qo3, g_qc3, g_zHfb, g_zHfs, g_zHob, g_zHos);
   if (b_index==0) {
      g_swH=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_swL=NewArrD(0,NA);
   }
   g_swU=f_swp(g_swH, true);
   g_swD=f_swp(g_swL, false);
   for (double j_=0.0; j_<=11.0; j_++) {
      double v=g_lvPrev.get(j_);
      if (!IsNa(v)) {
         if (((Mod(j_,2.0) == 0.0) && GT(b_high,v)) && LT(b_close,v)) {
            g_swU=true;
         }
         if (((Mod(j_,2.0) == 1.0) && LT(b_low,v)) && GT(b_close,v)) {
            g_swD=true;
         }
      }
   }
   f_lvl(g_swH, g_eC.phP, 8.0);
   f_lvl(g_swH, g_eC.aPhP, 8.0);
   f_lvl(g_swL, g_eC.plP, 8.0);
   f_lvl(g_swL, g_eC.aPlP, 8.0);
   g_dwm=NewArrD(0,NA);
   g_dwm.push(g_xD.h1);
   g_dwm.push(g_xD.l1);
   g_dwm.push(g_xW.h1);
   g_dwm.push(g_xW.l1);
   g_dwm.push(g_xM.h1);
   g_dwm.push(g_xM.l1);
   if (b_index==0) {
      g_plV=NewArrD(6.0,NA);
   }
   g_dwU=false;
   g_dwD=false;
   for (double j_2=0.0; j_2<=5.0; j_2++) {
      double v_=g_dwm.get(j_2);
      bool up=Mod(j_2,2.0) == 0.0;
      if (((!IsNa(v_) && NQ(Nz(g_plV.get(j_2),-1.0),v_)) && LT(g_chS,TfSecs(((j_2 < 2.0) ? "1D" : ((j_2 < 4.0) ? "1W" : "1M"))))) && (up ? GT(b_high,v_) : LT(b_low,v_))) {
         g_plV.set(j_2, v_);
         if (up && LT(b_close,v_)) {
            g_dwU=true;
         }
         if (!up && GT(b_close,v_)) {
            g_dwD=true;
         }
      }
   }
   if (b_index==0) {
      g_eqH=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_eqL=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_eqHp=NA;
   }
   if (b_index==0) {
      g_eqHb=NA;
   }
}
void Part9()
{
   if (b_index==0) {
      g_eqLp=NA;
   }
   if (b_index==0) {
      g_eqLb=NA;
   }
   g_eqU=f_swp(g_eqH, true);
   g_eqD=f_swp(g_eqL, false);
   if (!IsNa(g_eC.aPhP)) {
      f_lvl(g_eqH, f_eq(g_eC.aPhP, g_eC.aPhB, g_eqHp, g_eqHb, true), 5.0);
      g_eqHp=g_eC.aPhP;
      g_eqHb=g_eC.aPhB;
   }
   if (!IsNa(g_eC.aPlP)) {
      f_lvl(g_eqL, f_eq(g_eC.aPlP, g_eC.aPlB, g_eqLp, g_eqLb, false), 5.0);
      g_eqLp=g_eC.aPlP;
      g_eqLb=g_eC.aPlB;
   }
   if (b_index==0) {
      ArrS *h_49=NewArrS(0,"");
      h_49.push("Chart order block");
      h_49.push("Chart FVG");
      h_49.push("HTF order block / FVG");
      h_49.push("Swing sweep");
      h_49.push("Day / week / month sweep");
      h_49.push("Equal highs / lows sweep");
      g_PN=h_49;
   }
   if (b_index==0) {
      ArrB *h_50=NewArrB(0,false);
      h_50.push(g_p0On);
      h_50.push(g_p1On);
      h_50.push(g_p2On);
      h_50.push(g_p3On);
      h_50.push(g_p4On);
      h_50.push(g_p5On);
      g_PO=h_50;
   }
   if (b_index==0) {
      ArrD *h_51=NewArrD(0,NA);
      h_51.push(g_p0Pt);
      h_51.push(g_p1Pt);
      h_51.push(g_p2Pt);
      h_51.push(g_p3Pt);
      h_51.push(g_p4Pt);
      h_51.push(g_p5Pt);
      g_PP=h_51;
   }
   if (b_index==0) {
      g_lpB=NewArrD(6.0,-100000.0);
   }
   if (b_index==0) {
      g_lpS=NewArrD(6.0,-100000.0);
   }
   ArrB *h_52=NewArrB(0,false);
   h_52.push(g_zCob);
   h_52.push(g_zCfb);
   h_52.push((g_zHfb || g_zHob));
   h_52.push(g_swD);
   h_52.push(g_dwD);
   h_52.push(g_eqD);
   g_poB=h_52;
   ArrB *h_53=NewArrB(0,false);
   h_53.push(g_zCos);
   h_53.push(g_zCfs);
   h_53.push((g_zHfs || g_zHos));
   h_53.push(g_swU);
   h_53.push(g_dwU);
   h_53.push(g_eqU);
   g_poS=h_53;
}
void Part10()
{
   for (double i=0.0; i<=5.0; i++) {
      if (g_poB.get(i)) {
         g_lpB.set(i, b_index);
      }
      if (g_poS.get(i)) {
         g_lpS.set(i, b_index);
      }
   }
   g_hL5=GT((g_qX - g_qS) * g_qTr,0.0) ? (g_qX - (((g_qX - g_qS) * g_lvPct) / 100.0)) : NA;
   g_hpArmB=((g_zHfb || g_zHob) && EQ(g_qTr,1.0)) && LE(b_low,g_hL5);
   g_hpArmS=((g_zHfs || g_zHos) && EQ(g_qTr,-1.0)) && GE(b_high,g_hL5);
   if (b_index==0) {
      g_lgB=NewArrD(3.0,0.0);
   }
   if (b_index==0) {
      g_pbB=NewArrD(3.0,0.0);
   }
   if (b_index==0) {
      g_dpB=NewArrD(3.0,-100000.0);
   }
   if (b_index==0) {
      g_hpA=NewArrB(3.0,false);
   }
   if (b_index==0) {
      g_hpD=NewArrD(3.0,0.0);
   }
   if (b_index==0) {
      g_hpT=NewArrD(3.0,-100000.0);
   }
   if (b_index==0) {
      g_hpW=NewArrD(3.0,-100000.0);
   }
   g_tPb=NewArrD(3.0,NA);
   g_cdB=New_Cd_1();
   g_cdS=New_Cd_1();
   Arr_Tier *h_54=NewArr_Tier(0,NULL);
   h_54.push(g_eC.tM);
   h_54.push(g_eC.tI);
   h_54.push(g_eC.tN);
   g_TR=h_54;
   ArrB *h_55=NewArrB(0,false);
   h_55.push(g_uM);
   h_55.push(g_uI);
   h_55.push(g_uN);
   g_UT=h_55;
   g_mEv=GT(g_eC.tM.eu,0.0) || GT(g_eC.tM.ed,0.0);
   g_iEv=GT(g_eC.tI.eu,0.0) || GT(g_eC.tI.ed,0.0);
   for (double k_2=0.0; k_2<=2.0; k_2++) {
      Tier *t_=g_TR.get(k_2);
      double d=t_.tr;
      bool rs=((k_2 == 1.0) && g_mEv) || ((k_2 == 2.0) && (g_mEv || g_iEv));
      if ((rs || GT(t_.eu,0.0)) || GT(t_.ed,0.0)) {
         g_lgB.set(k_2, b_index);
         g_pbB.set(k_2, b_index);
      } else if ((EQ(d,1.0) && GT(b_high,g_lvPrev.get((4.0 * k_2) + 2.0))) || (EQ(d,-1.0) && LT(b_low,g_lvPrev.get((4.0 * k_2) + 3.0)))) {
         g_pbB.set(k_2, b_index);
      }
      double S=EQ(d,1.0) ? Nz(t_.f.p,t_.lo) : (EQ(d,-1.0) ? Nz(t_.c.p,t_.hi) : NA);
      double X=EQ(d,1.0) ? t_.hi : (EQ(d,-1.0) ? t_.lo : NA);
      bool lgOk=GT((X - S) * d,0.0);
      double L=lgOk ? (X - (((X - S) * g_lvPct) / 100.0)) : NA;
      g_tPb.set(k_2, lgOk ? (Div(X - b_close,X - S) * 100.0) : NA);
      if ((lgOk && (EQ(d,1.0) ? LE(b_low,L) : GE(b_high,L))) && GT(b_index,g_pbB.get(k_2))) {
         g_dpB.set(k_2, b_index);
      }
      if (g_hpA.get(k_2) && NQ(g_qTr,g_hpD.get(k_2))) {
         g_hpA.set(k_2, false);
      }
      if ((rs || EQ(t_.eu,2.0)) || EQ(t_.ed,2.0)) {
         g_hpW.set(k_2, (g_hpA.get(k_2) && EQ(d,g_hpD.get(k_2))) ? b_index : -100000.0);
         g_hpA.set(k_2, false);
      }
      if ((NQ(d,0.0) && EQ(d,-g_qTr)) && (EQ(d,-1.0) ? g_hpArmB : g_hpArmS)) {
         g_hpA.set(k_2, true);
         g_hpD.set(k_2, -d);
         g_hpT.set(k_2, b_index);
      }
      if (g_UT.get(k_2) && lgOk) {
         Cd *cw=Pick_Cd(EQ(d,1.0),g_cdB,g_cdS);
         Cd *ca=Pick_Cd(EQ(d,1.0),g_cdS,g_cdB);
         if ((g_ctOn && GT(b_index,g_pbB.get(k_2))) && (t_.sg || !g_sgOnly)) {
            double pp=NA;
            string tx="";
            bool any=false;
            f_poi(d, g_pbB.get(k_2), false, g_poiWin, pp, tx, any);
            bool dp=(g_dpOn && GT(g_dpB.get(k_2),g_pbB.get(k_2))) && LT(b_index - g_dpB.get(k_2),g_poiWin);
            if (any || dp) {
               bool ag=g_haOn && EQ(g_qTr,d);
               bool sg=g_sgOn && t_.sg;
               m_Cd_take(cw, (((g_ctPt + pp) + (dp ? g_dpPt : 0.0)) + (ag ? g_haPt : 0.0)) + (sg ? g_sgPt : 0.0), 0.0, k_2, EQ(g_qTr,d) && any, (((f_pt(g_ctPt, "CONT (with the leg)") + (dp ? f_pt(g_dpPt, ("Deep: reached the " + TS(g_lvPct)) + "% line") : "")) + (ag ? f_pt(g_haPt, "HTF trend agrees") : "")) + (sg ? f_pt(g_sgPt, "Strong leg") : "")) + tx, L);
            }
         }
         if (g_pbOn && GT((b_close - L) * d,0.0)) {
            double pp_=NA;
            string tx_="";
            bool any_=false;
            f_poi(-d, g_lgB.get(k_2), true, g_poiWin, pp_, tx_, any_);
            if (any_) {
               bool ag_=g_haOn && EQ(g_qTr,-d);
               m_Cd_take(ca, (g_pbPt + pp_) + (ag_ ? g_haPt : 0.0), 1.0, k_2, EQ(g_qTr,-d), (f_pt(g_pbPt, "PB (pullback of the leg)") + (ag_ ? f_pt(g_haPt, "HTF trend agrees") : "")) + tx_, L);
            }
         }
      }
      if (g_UT.get(k_2) && g_hpOn) {
         double hd=g_hpD.get(k_2);
         bool win=(LT(b_index - g_hpW.get(k_2),g_poiWin) && EQ(d,hd)) && EQ(g_qTr,hd);
         bool ea=(g_hpEarly && g_hpA.get(k_2)) && LT(b_index - g_hpT.get(k_2),g_poiWin);
         if (win || ea) {
            double pp_2=NA;
            string tx_2="";
            bool any_2=false;
            f_poi(hd, g_hpT.get(k_2), true, 1000000.0, pp_2, tx_2, any_2);
            Cd *ch=Pick_Cd(EQ(hd,1.0),g_cdB,g_cdS);
            m_Cd_take(ch, ((g_hpPt + pp_2) + (g_haOn ? g_haPt : 0.0)) + (g_dpOn ? g_dpPt : 0.0), 2.0, k_2, true, ((f_pt(g_hpPt, ("HTF PB (" + (win ? "chart turned back" : "early")) + " at an HTF zone)") + (g_haOn ? f_pt(g_haPt, "HTF trend agrees") : "")) + (g_dpOn ? f_pt(g_dpPt, ("Deep: beyond the HTF " + TS(g_lvPct)) + "% line") : "")) + tx_2, NA);
         }
      }
   }
}
void Part11()
{
   if (b_index==0) {
      ArrS *h_56=NewArrS(0,"");
      h_56.push("Volume spike");
      h_56.push("Absorption");
      h_56.push("Exhaustion");
      h_56.push("Strong delta");
      h_56.push("Delta divergence");
      h_56.push("Stopping volume");
      h_56.push("Effort vs result");
      h_56.push("No supply / demand");
      h_56.push("Delta flip");
      h_56.push("Imbalance stacking");
      h_56.push("Footprint imbalance");
      h_56.push("MFI divergence");
      h_56.push("OBV divergence");
      h_56.push("RSI divergence");
      h_56.push("HTF bias");
      g_NM=h_56;
   }
   if (b_index==0) {
      ArrB *h_57=NewArrB(0,false);
      h_57.push(g_spOn);
      h_57.push(g_abOn);
      h_57.push(g_exOn);
      h_57.push(g_sdOn);
      h_57.push(g_dvOn);
      h_57.push(g_stOn);
      h_57.push(g_evOn);
      h_57.push(g_nsOn);
      h_57.push(g_flOn);
      h_57.push(g_skOn);
      h_57.push(false);
      h_57.push(g_mfOn);
      h_57.push(g_obOn);
      h_57.push(g_rsOn);
      h_57.push(g_hbOn);
      g_ON=h_57;
   }
   if (b_index==0) {
      ArrD *h_58=NewArrD(0,NA);
      h_58.push(g_spPt);
      h_58.push(g_abPt);
      h_58.push(g_exPt);
      h_58.push(g_sdPt);
      h_58.push(g_dvPt);
      h_58.push(g_stPt);
      h_58.push(g_evPt);
      h_58.push(g_nsPt);
      h_58.push(g_flPt);
      h_58.push(g_skPt);
      h_58.push(0.0);
      h_58.push(g_mfPt);
      h_58.push(g_obPt);
      h_58.push(g_rsPt);
      h_58.push(g_hbPt);
      g_PT=h_58;
   }
   if (b_index==0) {
      ArrB *h_59=NewArrB(0,false);
      h_59.push(g_spMu);
      h_59.push(g_abMu);
      h_59.push(g_exMu);
      h_59.push(g_sdMu);
      h_59.push(g_dvMu);
      h_59.push(g_stMu);
      h_59.push(g_evMu);
      h_59.push(g_nsMu);
      h_59.push(g_flMu);
      h_59.push(g_skMu);
      h_59.push(false);
      h_59.push(g_mfMu);
      h_59.push(g_obMu);
      h_59.push(g_rsMu);
      h_59.push(g_hbMu);
      g_MU=h_59;
   }
}
void Part12()
{
   if (b_index==0) {
      g_lastB=NewArrD(15.0,-100000.0);
   }
   if (b_index==0) {
      g_lastS=NewArrD(15.0,-100000.0);
   }
   ArrB *h_60=NewArrB(0,false);
   h_60.push(g_b0);
   h_60.push(g_b1);
   h_60.push(g_b2);
   h_60.push(g_b3);
   h_60.push(g_b4);
   h_60.push(g_b5);
   h_60.push(g_b6);
   h_60.push(g_b7);
   h_60.push(g_b8);
   h_60.push(g_b9);
   h_60.push(g_b10);
   h_60.push(g_b11);
   h_60.push(g_b12);
   h_60.push(g_b13);
   h_60.push(g_b14);
   g_bA=h_60;
   ArrB *h_61=NewArrB(0,false);
   h_61.push(g_s0);
   h_61.push(g_s1);
   h_61.push(g_s2);
   h_61.push(g_s3);
   h_61.push(g_s4);
   h_61.push(g_s5);
   h_61.push(g_s6);
   h_61.push(g_s7);
   h_61.push(g_s8);
   h_61.push(g_s9);
   h_61.push(g_s10);
   h_61.push(g_s11);
   h_61.push(g_s12);
   h_61.push(g_s13);
   h_61.push(g_s14);
   g_sA=h_61;
   g_allM=g_scMode == "All must agree";
   g_scB=0.0;
   g_scS=0.0;
   g_scMx=0.0;
   g_ofB=0.0;
   g_ofS=0.0;
   g_okB=true;
   g_okS=true;
   g_txB="";
   g_txS="";
   for (double i_=0.0; i_<=14.0; i_++) {
      if (g_conf && (i_ < 14.0)) {
         if (g_bA.get(i_)) {
            g_lastB.set(i_, b_index);
         }
         if (g_sA.get(i_)) {
            g_lastS.set(i_, b_index);
         }
      }
      if (g_ON.get(i_)) {
         double p=g_PT.get(i_);
         g_scMx+=p;
         bool aB=(i_ == 14.0) ? g_b14 : LT(b_index - g_lastB.get(i_),g_scWin);
         bool aS=(i_ == 14.0) ? g_s14 : LT(b_index - g_lastS.get(i_),g_scWin);
         bool need=g_MU.get(i_) || g_allM;
         if (aB) {
            g_scB+=p;
            g_ofB+=(i_ < 14.0) ? p : 0.0;
            g_txB+=f_pt(p, g_NM.get(i_));
         } else if (need) {
            g_okB=false;
         }
         if (aS) {
            g_scS+=p;
            g_ofS+=(i_ < 14.0) ? p : 0.0;
            g_txS+=f_pt(p, g_NM.get(i_));
         } else if (need) {
            g_okS=false;
         }
      }
   }
}
void Part13()
{
   g_ctxMx=Mx(Mx(g_ctOn ? ((g_ctPt + (g_dpOn ? g_dpPt : 0.0)) + (g_sgOn ? g_sgPt : 0.0)) : 0.0,g_pbOn ? g_pbPt : 0.0),g_hpOn ? (g_hpPt + (g_dpOn ? g_dpPt : 0.0)) : 0.0) + (g_haOn ? g_haPt : 0.0);
   for (double i_2=0.0; i_2<=5.0; i_2++) {
      g_ctxMx+=g_PO.get(i_2) ? g_PP.get(i_2) : 0.0;
   }
   g_mx=g_scMx + g_ctxMx;
   g_toB=g_scB + g_cdB.c;
   g_toS=g_scS + g_cdS.c;
   g_sigB=((((g_conf && g_fOk) && g_okB) && GE(g_cdB.c,0.0)) && GE(g_ofB,g_ofMin)) && (g_allM || GE(g_toB,g_scMin));
   g_sigS=((((g_conf && g_fOk) && g_okS) && GE(g_cdS.c,0.0)) && GE(g_ofS,g_ofMin)) && (g_allM || GE(g_toS,g_scMin));
   if (g_sigB && g_sigS) {
      g_sigB=GT(g_toB,g_toS);
      g_sigS=GT(g_toS,g_toB);
   }
   if (b_index==0) {
      g_lsB=-100000.0;
   }
   if (b_index==0) {
      g_lsS=-100000.0;
   }
   if (g_nrOn) {
      g_sigB=g_sigB && GE(b_index - g_lsB,g_nrN);
      g_sigS=g_sigS && GE(b_index - g_lsS,g_nrN);
   }
   if (g_sigB) {
      g_lsB=b_index;
      if (g_nrOpp) {
         g_lsS=-100000.0;
      }
   }
   if (g_sigS) {
      g_lsS=b_index;
      if (g_nrOpp) {
         g_lsB=-100000.0;
      }
   }
   g_pipSz=GT(g_pipIn,0.0) ? g_pipIn : (b_tick * 10.0);
   ArrD *h_62=NewArrD(0,NA);
   h_62.push(g_tp1R);
   h_62.push(g_tp2R);
   h_62.push(g_tp3R);
   h_62.push(g_tp4R);
   g_tpR=h_62;
   while (GT(g_tpR.size(),g_tpN)) {
      g_tpR.pop();
   }
   g_tpR.sort(1.0);
   if (b_index==0) {
      g_xEqHi=bk.cap;
   }
   if (b_index==0) {
      g_xRef=bk.cap;
   }
   if (b_index==0) {
      g_xNc=0.0;
   }
   if (b_index==0) {
      g_xRun=0.0;
   }
   if (b_index==0) {
      g_xPause=0.0;
   }
   if (b_index==0) {
      g_xPauseToday=false;
   }
   if (b_index==0) {
      g_xDay0=bk.cap;
   }
   if (b_index==0) {
      g_xUid=0.0;
   }
}
void Part14()
{
   if (b_index==0) {
      g_xLs=0.0;
   }
   if (b_index==0) {
      g_xSide=0.0;
   }
   g_xEq=bk.cap + bk.net;
   g_xDk=((Cal_year(b_time,g_IST) * 10000.0) + (Cal_month(b_time,g_IST) * 100.0)) + Cal_dayofmonth(b_time,g_IST);
   if (b_index==0) {
      g_xDkL=0.0;
   }
   g_xNewDay=NQ(g_xDk,g_xDkL);
   g_xDkL=g_xDk;
   if (g_xNewDay) {
      g_xDay0=g_xEq;
      g_xPauseToday=false;
      double dw=Cal_dayofweek(b_time,g_IST);
      if ((GT(g_xPause,0.0) && NQ(dw,7.0)) && NQ(dw,1.0)) {
         g_xPause-=1.0;
      }
   }
   if (bk.NClosed() > g_xNc) {
      double w_65=g_xNc, e_63=bk.NClosed() - 1.0, q_64=(w_65<=e_63 ? 1.0 : -1.0);
      for (double i_3=w_65; q_64>0.0 ? i_3<=e_63 : i_3>=e_63; i_3+=q_64) {
         if (LT(bk.C_profit(i_3),0.0)) {
            g_xRun+=1.0;
            if (g_xPsOn && GE(g_xRun,g_xPsN)) {
               g_xPauseToday=true;
               g_xPause=g_xPsD;
               g_xRun=0.0;
            }
         } else if (GT(bk.C_profit(i_3),0.0)) {
            g_xRun=0.0;
         }
      }
      g_xNc=bk.NClosed();
   }
   g_xEqHi=MathMax(g_xEqHi,g_xEq);
   g_xRef=MathMax(g_xRef,g_xEq);
   g_xBase=(g_xRkM == "Fixed amount") ? g_xRkA : ((g_xEq * g_xRkP) / 100.0);
   g_xCar=MathMax(0.0,g_xRef - g_xEq);
   g_xRisk=(g_xRcM == "Off") ? g_xBase : (g_xBase + Div(g_xCar,g_xSplit));
   if (g_xCapOn && GT(g_xRisk,g_xCap)) {
      if (g_xCapM == "Clamp to the cap and carry on") {
         g_xRisk=g_xCap;
      } else {
         g_xRef=g_xEq;
         g_xRisk=Mn(g_xBase,g_xCap);
      }
   }
   g_xFloor=(bk.cap - g_xFlMost) + ((g_xFlLock / 100.0) * MathMax(0.0,g_xEqHi - bk.cap));
   g_xFlBlk=false;
   if (g_xFlOn) {
      double cu=g_xEq - g_xFloor;
      g_xFlBlk=LE(cu,0.0);
      g_xRisk=Mn(g_xRisk,(Mx(0.0,cu) * g_xFlPct) / 100.0);
   }
   g_xDlBlk=g_xDlOn && LE(g_xEq - g_xDay0,-g_xDlA);
   g_xFcM=f_xMin(g_xFcT);
   g_xMo=(Cal_hour(b_time,g_IST) * 60.0) + Cal_minute(b_time,g_IST);
   g_xMc=(Cal_hour(b_tclose,g_IST) * 60.0) + Cal_minute(b_tclose,g_IST);
   g_xFc=((g_xFcOn && GE(g_xFcM,0.0)) && !IsNa(b_tclose)) && (LT(g_xMo,g_xMc) ? (LT(g_xMo,g_xFcM) && LE(g_xFcM,g_xMc)) : (LT(g_xMo,g_xFcM) || LE(g_xFcM,g_xMc)));
   g_xFrM=f_xMin(g_xFriT);
   g_xNyC=(Cal_hour(b_tclose,"America/New_York") * 60.0) + Cal_minute(b_tclose,"America/New_York");
   g_xFri=(((g_xFriOn && GE(g_xFrM,0.0)) && !IsNa(b_tclose)) && EQ(Cal_dayofweek(b_tclose,"America/New_York"),6.0)) && GE(g_xNyC,g_xFrM);
   g_xBlk=((((g_xFlBlk || g_xDlBlk) || g_xPauseToday) || GT(g_xPause,0.0)) || g_xFc) || g_xFri;
   g_xPos=bk.Pos();
   if ((g_xPos != 0.0) && (g_xFc || g_xFri)) {
      bk.Close(bk.O_entry_id(0.0),g_xFc ? "Time flat" : "Weekend");
   }
}
void Part15()
{
   if ((g_sigB || g_sigS) && !g_xBlk) {
      double d_=g_sigB ? 1.0 : -1.0;
      Cd *xc=Pick_Cd(g_sigB,g_cdB,g_cdS);
      double en=b_close;
      double bf=(g_bfU == "Pips") ? (g_bfV * g_pipSz) : ((g_bfU == "% of price") ? ((b_close * g_bfV) / 100.0) : g_bfV);
      double sl=EQ(d_,1.0) ? (b_low - bf) : (b_high + bf);
      double rk=Mx(MathAbs(en - sl),b_tick);
      bool p50=(g_pbTp50 && EQ(xc.ty,1.0)) && GT((xc.l - en) * d_,0.0);
      ArrD *tps=NewArrD(0,NA);
      double w_68=0.0, e_66=g_tpN - 1.0, q_67=(w_68<=e_66 ? 1.0 : -1.0);
      for (double k_3=w_68; q_67>0.0 ? k_3<=e_66 : k_3>=e_66; k_3+=q_67) {
         double y=en + ((g_tpR.get(k_3) * d_) * rk);
         if (!p50 || LT((y - xc.l) * d_,0.0)) {
            tps.push(y);
         }
      }
      if (p50) {
         tps.push(xc.l);
      }
      double ti=(g_xTgt == "TP1") ? 0.0 : ((g_xTgt == "TP2") ? 1.0 : ((g_xTgt == "TP3") ? 2.0 : ((g_xTgt == "TP4") ? 3.0 : 99.0)));
      double tp=tps.get(MathMin(ti,tps.size() - 1.0));
      double qs=g_xStep * g_xCs;
      double q=MathFloor(Div(Div(g_xRisk,rk * b_fx),qs)) * qs;
      if (GT(g_xLev,0.0)) {
         q=Mn(q,MathFloor(Div(Div(g_xEq * g_xLev,b_close * b_fx),qs)) * qs);
      }
      bool canGo=(g_xPos == 0.0) || (g_xRev && LT(g_xPos * d_,0.0));
      if (canGo && GE(q,qs)) {
         if (LT(g_xPos * d_,0.0)) {
            bk.Close(bk.O_entry_id(0.0),"Reverse");
         }
         g_xUid+=1.0;
         string id=(EQ(d_,1.0) ? "L" : "S") + TS(g_xUid);
         bk.Entry(id,EQ(d_,1.0) ? 1.0 : -1.0,q,NA,NA);
         bk.Exit(id + "x",id,RTick(sl),RTick(tp));
      }
   }
}
void PushHist()
{
   h_avV0.Push(g_avV0);
   h_avR0.Push(g_avR0);
   h_close.Push(b_close);
   h_dKD.Push(g_dKD);
   h_wdM.Push(g_wdM);
   h_time.Push(b_time);
   h_hc3.Push(g_hc3);
   h_atrV.Push(g_atrV);
   h_exLo0.Push(g_exLo0);
   h_exHi0.Push(g_exHi0);
   h_cvd.Push(g_cvd);
   h_cvId.Push(g_cvId);
   h_hasF.Push((g_hasF ? 1.0 : 0.0));
   h_mfi.Push(g_mfi);
   h_obv.Push(g_obv);
   h_rsi.Push(g_rsi);
   h_vv.Push(g_vv);
   h_pct.Push(g_pct);
   h_nyD.Push(g_nyD);
   h_high.Push(b_high);
   h_low.Push(b_low);
   h_open.Push(b_open);
}
void StrategyBar()
{
   Part1();
   if (g_rtErr) return;
   Part2();
   if (g_rtErr) return;
   Part3();
   if (g_rtErr) return;
   Part4();
   if (g_rtErr) return;
   Part5();
   if (g_rtErr) return;
   Part6();
   if (g_rtErr) return;
   Part7();
   if (g_rtErr) return;
   Part8();
   if (g_rtErr) return;
   Part9();
   if (g_rtErr) return;
   Part10();
   if (g_rtErr) return;
   Part11();
   if (g_rtErr) return;
   Part12();
   if (g_rtErr) return;
   Part13();
   if (g_rtErr) return;
   Part14();
   if (g_rtErr) return;
   Part15();
   if (g_rtErr) return;
}

//+------------------------------------------------------------------+
//| MT5: settings                                                    |
//+------------------------------------------------------------------+
void LoadInputs()
{
   g_xRev=In_xRev;
   g_xTgt=Tx(In_xTgt);
   g_xFcOn=In_xFcOn;
   g_xFcT=In_xFcT;
   g_xFriOn=In_xFriOn;
   g_xFriT=In_xFriT;
   g_xRkM=Tx(In_xRkM);
   g_xRkA=In_xRkA;
   g_xRkP=In_xRkP;
   g_xCs=g_contract;
   g_xStep=MathMax(In_xStep,g_volStep);
   g_xLev=In_xLev;
   g_xRcM=Tx(In_xRcM);
   g_xSplit=In_xSplit;
   g_xCapOn=In_xCapOn;
   g_xCap=In_xCap;
   g_xCapM=Tx(In_xCapM);
   g_xFlOn=In_xFlOn;
   g_xFlMost=In_xFlMost;
   g_xFlLock=In_xFlLock;
   g_xFlPct=In_xFlPct;
   g_xPsOn=In_xPsOn;
   g_xPsN=(double)In_xPsN;
   g_xPsD=(double)In_xPsD;
   g_xDlOn=In_xDlOn;
   g_xDlA=In_xDlA;
   g_uM=In_uM;
   g_uI=In_uI;
   g_uN=In_uN;
   g_altMode=In_altMode;
   g_sgOn=In_sgOn;
   g_sgPt=(double)In_sgPt;
   g_sgOnly=In_sgOnly;
   g_lvPct=In_lvPct;
   g_ctOn=In_ctOn;
   g_ctPt=(double)In_ctPt;
   g_hpOn=In_hpOn;
   g_hpPt=(double)In_hpPt;
   g_hpEarly=In_hpEarly;
   g_pbOn=In_pbOn;
   g_pbPt=(double)In_pbPt;
   g_pbTp50=In_pbTp50;
   g_poiWin=(double)In_poiWin;
   g_grMode=Tx(In_grMode);
   g_ofMin=(double)In_ofMin;
   g_dpOn=In_dpOn;
   g_dpPt=(double)In_dpPt;
   g_haOn=In_haOn;
   g_haPt=(double)In_haPt;
   g_p0On=In_p0On;
   g_p0Pt=(double)In_p0Pt;
   g_p1On=In_p1On;
   g_p1Pt=(double)In_p1Pt;
   g_p2On=In_p2On;
   g_p2Pt=(double)In_p2Pt;
   g_p3On=In_p3On;
   g_p3Pt=(double)In_p3Pt;
   g_p4On=In_p4On;
   g_p4Pt=(double)In_p4Pt;
   g_p5On=In_p5On;
   g_p5Pt=(double)In_p5Pt;
   g_dMode=Tx(In_dMode);
   g_oSymOn=In_oSymOn;
   g_oSym=In_oSym;
   g_ltfIn=Tx(In_ltfIn);
   g_splitIn=Tx(In_splitIn);
   g_aLen=(double)In_aLen;
   g_atLen=(double)In_atLen;
   g_spOn=In_spOn;
   g_spX=In_spX;
   g_spPt=(double)In_spPt;
   g_spMu=In_spMu;
   g_abOn=In_abOn;
   g_abX=In_abX;
   g_abR=In_abR;
   g_abPt=(double)In_abPt;
   g_abMu=In_abMu;
   g_exOn=In_exOn;
   g_exN=(double)In_exN;
   g_exLook=(double)In_exLook;
   g_exGap=(double)In_exGap;
   g_exCmp=Tx(In_exCmp);
   g_exPt=(double)In_exPt;
   g_exMu=In_exMu;
   g_sdOn=In_sdOn;
   g_sdP=In_sdP;
   g_sdPt=(double)In_sdPt;
   g_sdMu=In_sdMu;
   g_cvR=Tx(In_cvR);
   g_dvOn=In_dvOn;
   g_pvL=(double)In_pvL;
   g_pvR=(double)In_pvR;
   g_pvMax=(double)In_pvMax;
   g_dvPt=(double)In_dvPt;
   g_dvMu=In_dvMu;
   g_stOn=In_stOn;
   g_stX=In_stX;
   g_stLook=(double)In_stLook;
   g_stC=(double)In_stC;
   g_stPt=(double)In_stPt;
   g_stMu=In_stMu;
   g_evOn=In_evOn;
   g_evX=In_evX;
   g_evR=In_evR;
   g_evPt=(double)In_evPt;
   g_evMu=In_evMu;
   g_nsOn=In_nsOn;
   g_nsR=In_nsR;
   g_nsPt=(double)In_nsPt;
   g_nsMu=In_nsMu;
   g_flOn=In_flOn;
   g_flP=In_flP;
   g_flPt=(double)In_flPt;
   g_flMu=In_flMu;
   g_skOn=In_skOn;
   g_skN=(double)In_skN;
   g_skP=In_skP;
   g_skPt=(double)In_skPt;
   g_skMu=In_skMu;
   g_mfOn=In_mfOn;
   g_mfLen=(double)In_mfLen;
   g_mfPt=(double)In_mfPt;
   g_mfMu=In_mfMu;
   g_obOn=In_obOn;
   g_obPt=(double)In_obPt;
   g_obMu=In_obMu;
   g_rsOn=In_rsOn;
   g_rsLen=(double)In_rsLen;
   g_rsPt=(double)In_rsPt;
   g_rsMu=In_rsMu;
   g_kzOn=In_kzOn;
   g_kzA=In_kzA;
   g_kzL=In_kzL;
   g_kzN=In_kzN;
   g_kzC=In_kzC;
   g_nwOn=In_nwOn;
   g_nwB=(double)In_nwB;
   g_nwAft=(double)In_nwAft;
   g_nwAuto=In_nwAuto;
   g_nw1On=In_nw1On;
   g_nw1T=In_nw1T;
   g_nw2On=In_nw2On;
   g_nw2T=In_nw2T;
   g_nw3On=In_nw3On;
   g_nw3T=In_nw3T;
   g_atOn=In_atOn;
   g_atBig=In_atBig;
   g_atDead=In_atDead;
   g_ssOn=In_ssOn;
   g_ssWin=In_ssWin;
   g_dMon=In_dMon;
   g_dTue=In_dTue;
   g_dWed=In_dWed;
   g_dThu=In_dThu;
   g_dFri=In_dFri;
   g_dSat=In_dSat;
   g_dSun=In_dSun;
   g_scMode=Tx(In_scMode);
   g_scMin=(double)In_scMin;
   g_scWin=(double)In_scWin;
   g_nrOn=In_nrOn;
   g_nrN=(double)In_nrN;
   g_nrOpp=In_nrOpp;
   g_hbOn=In_hbOn;
   g_hbTf=In_hbTf;
   g_hbLen=(double)In_hbLen;
   g_hbPt=(double)In_hbPt;
   g_hbMu=In_hbMu;
   g_bfU=Tx(In_bfU);
   g_bfV=In_bfV;
   g_pipIn=In_pipIn;
   g_tpN=(double)In_tpN;
   g_tp1R=In_tp1R;
   g_tp2R=In_tp2R;
   g_tp3R=In_tp3R;
   g_tp4R=In_tp4R;
}
string CheckInputs()
{
   if (In_xRkA<0.01) return("amount: 0.01 or more");
   if (In_xRkP<0.01 || In_xRkP>100.0) return("% of equity: 0.01 to 100");
   if (In_xStep<1e-08) return("Lot step: 1e-08 or more");
   if (In_xLev<0.0) return("Max leverage (0 = no limit): 0 or more");
   if (In_xSplit<0.5) return("Split the carried loss over N trades: 0.5 or more");
   if (In_xCap<1.0) return("most risk per trade: 1 or more");
   if (In_xFlMost<0.0) return("most to lose: 0 or more");
   if (In_xFlLock<0.0 || In_xFlLock>100.0) return("lock % of the best profit: 0 to 100");
   if (In_xFlPct<0.1 || In_xFlPct>100.0) return("risk at most % of the cushion: 0.1 to 100");
   if (In_xPsN<1.0 || In_xPsN>50.0) return("losses in a row: 1 to 50");
   if (In_xPsD<1.0 || In_xPsD>60.0) return("pause days: 1 to 60");
   if (In_xDlA<1.0) return("amount: 1 or more");
   if (In_sgPt<0.0 || In_sgPt>10.0) return("Strong leg points: 0 to 10");
   if (In_lvPct<1.0 || In_lvPct>99.0) return("Pullback line (% of the leg): 1 to 99");
   if (In_ctPt<0.0 || In_ctPt>10.0) return("CONT points: 0 to 10");
   if (In_hpPt<0.0 || In_hpPt>10.0) return("HTF PB points: 0 to 10");
   if (In_pbPt<0.0 || In_pbPt>10.0) return("PB points: 0 to 10");
   if (In_poiWin<1.0 || In_poiWin>200.0) return("A zone touch / sweep / the line counts for N candles: 1 to 200");
   if (In_ofMin<0.0 || In_ofMin>50.0) return("Order flow trigger: at least N order-flow points (sections 9 to 22): 0 to 50");
   if (In_dpPt<0.0 || In_dpPt>10.0) return("Deep points: 0 to 10");
   if (In_haPt<0.0 || In_haPt>10.0) return("HTF trend points: 0 to 10");
   if (In_p0Pt<0.0 || In_p0Pt>10.0) return("Chart order block points: 0 to 10");
   if (In_p1Pt<0.0 || In_p1Pt>10.0) return("Chart FVG points: 0 to 10");
   if (In_p2Pt<0.0 || In_p2Pt>10.0) return("HTF zone points: 0 to 10");
   if (In_p3Pt<0.0 || In_p3Pt>10.0) return("Swing sweep points: 0 to 10");
   if (In_p4Pt<0.0 || In_p4Pt>10.0) return("Day / week / month sweep points: 0 to 10");
   if (In_p5Pt<0.0 || In_p5Pt>10.0) return("Equal highs / lows points: 0 to 10");
   if (In_aLen<2.0 || In_aLen>500.0) return("Average length (candles) for volume and range: 2 to 500");
   if (In_atLen<1.0 || In_atLen>500.0) return("ATR length: 1 to 500");
   if (In_spX<1.0) return("Spike = volume at least x the average: 1 or more");
   if (In_spPt<0.0 || In_spPt>10.0) return("Score points: 0 to 10");
   if (In_abX<1.0) return("Volume at least x the average: 1 or more");
   if (In_abR<0.05) return("Range at most x the ATR: 0.05 or more");
   if (In_abPt<0.0 || In_abPt>10.0) return("Score points: 0 to 10");
   if (In_exN<2.0 || In_exN>10.0) return("Pushes: 2 to 10");
   if (In_exLook<2.0 || In_exLook>200.0) return("New low / high = beyond the last N candles: 2 to 200");
   if (In_exGap<2.0 || In_exGap>500.0) return("A push more than N candles after the last one starts a new run: 2 to 500");
   if (In_exPt<0.0 || In_exPt>10.0) return("Score points: 0 to 10");
   if (In_sdP<1.0 || In_sdP>100.0) return("Strong = delta at least % of volume: 1 to 100");
   if (In_sdPt<0.0 || In_sdPt>10.0) return("Score points: 0 to 10");
   if (In_pvL<1.0 || In_pvL>50.0) return("Pivot: candles to the left: 1 to 50");
   if (In_pvR<1.0 || In_pvR>50.0) return("Pivot: candles to the right (signal delay): 1 to 50");
   if (In_pvMax<5.0 || In_pvMax>500.0) return("Two pivots at most N candles apart: 5 to 500");
   if (In_dvPt<0.0 || In_dvPt>10.0) return("Score points: 0 to 10");
   if (In_stX<1.0) return("Volume at least x the average: 1 or more");
   if (In_stLook<2.0 || In_stLook>500.0) return("At the lowest low / highest high of N candles: 2 to 500");
   if (In_stC<1.0 || In_stC>50.0) return("Candles with no new low / high after it: 1 to 50");
   if (In_stPt<0.0 || In_stPt>10.0) return("Score points: 0 to 10");
   if (In_evX<1.0) return("Volume at least x the average: 1 or more");
   if (In_evR<0.05) return("Range at most x the average range: 0.05 or more");
   if (In_evPt<0.0 || In_evPt>10.0) return("Score points: 0 to 10");
   if (In_nsR<0.05) return("Narrow = range at most x the average range: 0.05 or more");
   if (In_nsPt<0.0 || In_nsPt>10.0) return("Score points: 0 to 10");
   if (In_flP<1.0 || In_flP>100.0) return("Both candles: delta at least % of volume: 1 to 100");
   if (In_flPt<0.0 || In_flPt>10.0) return("Score points: 0 to 10");
   if (In_skN<2.0 || In_skN>20.0) return("Candles in a row: 2 to 20");
   if (In_skP<1.0 || In_skP>100.0) return("Each with delta at least % of volume: 1 to 100");
   if (In_skPt<0.0 || In_skPt>10.0) return("Score points: 0 to 10");
   if (In_mfLen<2.0 || In_mfLen>200.0) return("MFI length: 2 to 200");
   if (In_mfPt<0.0 || In_mfPt>10.0) return("Score points: 0 to 10");
   if (In_obPt<0.0 || In_obPt>10.0) return("Score points: 0 to 10");
   if (In_rsLen<2.0 || In_rsLen>200.0) return("RSI length: 2 to 200");
   if (In_rsPt<0.0 || In_rsPt>10.0) return("Score points: 0 to 10");
   if (In_nwB<0.0 || In_nwB>600.0) return("Minutes before: 0 to 600");
   if (In_nwAft<0.0 || In_nwAft>600.0) return("Minutes after: 0 to 600");
   if (In_atBig<0.0) return("Skip a candle bigger than x the ATR (0 = off): 0 or more");
   if (In_atDead<0.0) return("Dead market: ATR below x its 100-candle average (0 = off): 0 or more");
   if (In_scMin<1.0 || In_scMin>100.0) return("Minimum points for a signal (order flow + SMC context): 1 to 100");
   if (In_scWin<1.0 || In_scWin>50.0) return("A condition counts for N candles (this one included): 1 to 50");
   if (In_nrN<1.0 || In_nrN>500.0) return("Candles to wait: 1 to 500");
   if (In_hbLen<1.0 || In_hbLen>500.0) return("EMA length: 1 to 500");
   if (In_hbPt<0.0 || In_hbPt>10.0) return("Score points: 0 to 10");
   if (In_bfV<0.0) return("Stop buffer: 0 or more");
   if (In_pipIn<0.0) return("Pip size (0 = auto: 10 x tick, gold 0.10): 0 or more");
   if (In_tpN<1.0 || In_tpN>4.0) return("Number of targets (the last one = final TP): 1 to 4");
   if (In_tp1R<0.1) return("TP1 (in R): 0.1 or more");
   if (In_tp2R<0.1) return("TP2 (in R): 0.1 or more");
   if (In_tp3R<0.1) return("TP3 (in R): 0.1 or more");
   if (In_tp4R<0.1) return("TP4 (in R): 0.1 or more");
   return("");
}

void ResetAll()
{
   g_xRev=false;
   g_xTgt="";
   g_xFcOn=false;
   g_xFcT="";
   g_xFriOn=false;
   g_xFriT="";
   g_xRkM="";
   g_xRkA=0.0;
   g_xRkP=0.0;
   g_xCs=0.0;
   g_xStep=0.0;
   g_xLev=0.0;
   g_xRcM="";
   g_xSplit=0.0;
   g_xCapOn=false;
   g_xCap=0.0;
   g_xCapM="";
   g_xFlOn=false;
   g_xFlMost=0.0;
   g_xFlLock=0.0;
   g_xFlPct=0.0;
   g_xPsOn=false;
   g_xPsN=0.0;
   g_xPsD=0.0;
   g_xDlOn=false;
   g_xDlA=0.0;
   g_uM=false;
   g_uI=false;
   g_uN=false;
   g_altMode=false;
   g_sgOn=false;
   g_sgPt=0.0;
   g_sgOnly=false;
   g_lvPct=0.0;
   g_ctOn=false;
   g_ctPt=0.0;
   g_hpOn=false;
   g_hpPt=0.0;
   g_hpEarly=false;
   g_pbOn=false;
   g_pbPt=0.0;
   g_pbTp50=false;
   g_poiWin=0.0;
   g_grMode="";
   g_ofMin=0.0;
   g_dpOn=false;
   g_dpPt=0.0;
   g_haOn=false;
   g_haPt=0.0;
   g_p0On=false;
   g_p0Pt=0.0;
   g_p1On=false;
   g_p1Pt=0.0;
   g_p2On=false;
   g_p2Pt=0.0;
   g_p3On=false;
   g_p3Pt=0.0;
   g_p4On=false;
   g_p4Pt=0.0;
   g_p5On=false;
   g_p5Pt=0.0;
   g_dMode="";
   g_oSymOn=false;
   g_oSym="";
   g_ltfIn="";
   g_splitIn="";
   g_aLen=0.0;
   g_atLen=0.0;
   g_spOn=false;
   g_spX=0.0;
   g_spPt=0.0;
   g_spMu=false;
   g_abOn=false;
   g_abX=0.0;
   g_abR=0.0;
   g_abPt=0.0;
   g_abMu=false;
   g_exOn=false;
   g_exN=0.0;
   g_exLook=0.0;
   g_exGap=0.0;
   g_exCmp="";
   g_exPt=0.0;
   g_exMu=false;
   g_sdOn=false;
   g_sdP=0.0;
   g_sdPt=0.0;
   g_sdMu=false;
   g_cvR="";
   g_dvOn=false;
   g_pvL=0.0;
   g_pvR=0.0;
   g_pvMax=0.0;
   g_dvPt=0.0;
   g_dvMu=false;
   g_stOn=false;
   g_stX=0.0;
   g_stLook=0.0;
   g_stC=0.0;
   g_stPt=0.0;
   g_stMu=false;
   g_evOn=false;
   g_evX=0.0;
   g_evR=0.0;
   g_evPt=0.0;
   g_evMu=false;
   g_nsOn=false;
   g_nsR=0.0;
   g_nsPt=0.0;
   g_nsMu=false;
   g_flOn=false;
   g_flP=0.0;
   g_flPt=0.0;
   g_flMu=false;
   g_skOn=false;
   g_skN=0.0;
   g_skP=0.0;
   g_skPt=0.0;
   g_skMu=false;
   g_mfOn=false;
   g_mfLen=0.0;
   g_mfPt=0.0;
   g_mfMu=false;
   g_obOn=false;
   g_obPt=0.0;
   g_obMu=false;
   g_rsOn=false;
   g_rsLen=0.0;
   g_rsPt=0.0;
   g_rsMu=false;
   g_kzOn=false;
   g_kzA=false;
   g_kzL=false;
   g_kzN=false;
   g_kzC=false;
   g_nwOn=false;
   g_nwB=0.0;
   g_nwAft=0.0;
   g_nwAuto=false;
   g_nw1On=false;
   g_nw1T="";
   g_nw2On=false;
   g_nw2T="";
   g_nw3On=false;
   g_nw3T="";
   g_atOn=false;
   g_atBig=0.0;
   g_atDead=0.0;
   g_ssOn=false;
   g_ssWin="";
   g_dMon=false;
   g_dTue=false;
   g_dWed=false;
   g_dThu=false;
   g_dFri=false;
   g_dSat=false;
   g_dSun=false;
   g_scMode="";
   g_scMin=0.0;
   g_scWin=0.0;
   g_nrOn=false;
   g_nrN=0.0;
   g_nrOpp=false;
   g_hbOn=false;
   g_hbTf="";
   g_hbLen=0.0;
   g_hbPt=0.0;
   g_hbMu=false;
   g_bfU="";
   g_bfV=0.0;
   g_pipIn=0.0;
   g_tpN=0.0;
   g_tp1R=0.0;
   g_tp2R=0.0;
   g_tp3R=0.0;
   g_tp4R=0.0;
   g_gX1="";
   g_gX2="";
   g_gX3="";
   g_gX4="";
   g_gX5="";
   g_gS1="";
   g_gS2="";
   g_gS3="";
   g_gA="";
   g_g22="";
   g_g23="";
   g_g24="";
   g_g25="";
   g_g26="";
   g_g27="";
   g_g28="";
   g_g29="";
   g_g30="";
   g_g31="";
   g_g32="";
   g_g33="";
   g_g34="";
   g_g35="";
   g_g36="";
   g_g37="";
   g_g38="";
   g_g39="";
   g_g40="";
   g_gI="";
   g_gH="";
   g_gJ="";
   g_gK="";
   g_NY="";
   g_IST="";
   g_chS=0.0;
   g_datS="";
   g_ltfSel="";
   g_sameTf=false;
   g_ltfUse="";
   g_vSeen=0.0;
   g_dlL=0.0;
   g_vvL=0.0;
   g_aO=NULL;
   g_aH=NULL;
   g_aL=NULL;
   g_aC=NULL;
   g_aT=NULL;
   g_aV=NULL;
   g_dq=0.0;
   g_dl=0.0;
   g_vv=0.0;
   g_hasF=false;
   g_pct=0.0;
   g_conf=false;
   g_cO=0.0;
   g_cH=0.0;
   g_cL=0.0;
   g_cC=0.0;
   g_cI=0.0;
   g_HTF="";
   g_xH=NULL;
   g_xE=NULL;
   g_xD=NULL;
   g_xW=NULL;
   g_xM=NULL;
   g_eH=NULL;
   g_nH=0.0;
   g_hE=0.0;
   g_pO=NULL;
   g_pH=NULL;
   g_pL=NULL;
   g_pC=NULL;
   g_tH=NULL;
   g_qTr=0.0;
   g_qS=0.0;
   g_qX=0.0;
   g_qh1=0.0;
   g_ql1=0.0;
   g_qh3=0.0;
   g_ql3=0.0;
   g_qo3=0.0;
   g_qc3=0.0;
   g_eC=NULL;
   g_lvPrev=NULL;
   g_rng=0.0;
   g_q1=NULL;
   g_q2=NULL;
   g_q3=NULL;
   g_q4=NULL;
   g_q5=NULL;
   g_q6=NULL;
   g_q7=NULL;
   g_q8=NULL;
   g_q9=NULL;
   g_q10=NULL;
   g_q11=NULL;
   g_q12=NULL;
   g_q13=NULL;
   g_r1=NULL;
   g_r2=NULL;
   g_r3=NULL;
   g_avV0=0.0;
   g_avV=0.0;
   g_avR0=0.0;
   g_avR=0.0;
   g_atrV=0.0;
   g_atrAvg=0.0;
   g_dKD=0.0;
   g_dNw=false;
   g_wdM=0.0;
   g_wNw=false;
   g_cvRst=false;
   g_cvd=0.0;
   g_cvId=0.0;
   g_vz=0.0;
   g_hc3=0.0;
   g_mfUp=0.0;
   g_mfDn=0.0;
   g_mfi=0.0;
   g_chg=0.0;
   g_obv=0.0;
   g_rUp=0.0;
   g_rDn=0.0;
   g_rsi=0.0;
   g_c0=false;
   g_b0=false;
   g_s0=false;
   g_c1=false;
   g_b1=false;
   g_s1=false;
   g_exLo0=0.0;
   g_nLo=false;
   g_exHi0=0.0;
   g_nHi=false;
   g_eLv=NULL;
   g_eLd=NULL;
   g_eHv=NULL;
   g_eHd=NULL;
   g_eLb=0.0;
   g_eHb=0.0;
   g_b2=false;
   g_s2=false;
   g_b3=false;
   g_s3=false;
   g_pLo=0.0;
   g_pHi=0.0;
   g_cvP=0.0;
   g_idP=0.0;
   g_hfP=false;
   g_mfP=0.0;
   g_obP=0.0;
   g_rsP=0.0;
   g_lP=0.0;
   g_lB=0.0;
   g_lCv=0.0;
   g_lId=0.0;
   g_lHf=false;
   g_lMf=0.0;
   g_lOb=0.0;
   g_lRs=0.0;
   g_hP=0.0;
   g_hB=0.0;
   g_hCv=0.0;
   g_hId=0.0;
   g_hHf=false;
   g_hMf=0.0;
   g_hOb=0.0;
   g_hRs=0.0;
   g_b4=false;
   g_s4=false;
   g_b11=false;
   g_s11=false;
   g_b12=false;
   g_s12=false;
   g_b13=false;
   g_s13=false;
   g_loC=0.0;
   g_hiC=0.0;
   g_loS=0.0;
   g_hiS=0.0;
   g_svL=0.0;
   g_svLb=0.0;
   g_svH=0.0;
   g_svHb=0.0;
   g_b5=false;
   g_s5=false;
   g_c6=false;
   g_b6=false;
   g_s6=false;
   g_c7=false;
   g_b7=false;
   g_s7=false;
   g_b8=false;
   g_s8=false;
   g_skB=0.0;
   g_skS=0.0;
   g_b9=false;
   g_s9=false;
   g_b10=false;
   g_s10=false;
   g_b14=false;
   g_s14=false;
   g_inA=false;
   g_inL=false;
   g_inN=false;
   g_inC=false;
   g_kzOk=false;
   g_nyD=0.0;
   g_nyW=0.0;
   g_bDay=0.0;
   g_wkd=false;
   g_ny0=0.0;
   g_t830=0.0;
   g_t1000=0.0;
   g_autoHit=false;
   g_newsBlk=false;
   g_atBlk=false;
   g_dI=0.0;
   g_dayOk=false;
   g_ssBlk=false;
   g_fOk=false;
   g_zC=NULL;
   g_zH=NULL;
   g_zCfb=false;
   g_zCfs=false;
   g_zCob=false;
   g_zCos=false;
   g_zHfb=false;
   g_zHfs=false;
   g_zHob=false;
   g_zHos=false;
   g_swH=NULL;
   g_swL=NULL;
   g_swU=false;
   g_swD=false;
   g_dwm=NULL;
   g_plV=NULL;
   g_dwU=false;
   g_dwD=false;
   g_eqH=NULL;
   g_eqL=NULL;
   g_eqHp=0.0;
   g_eqHb=0.0;
   g_eqLp=0.0;
   g_eqLb=0.0;
   g_eqU=false;
   g_eqD=false;
   g_PN=NULL;
   g_PO=NULL;
   g_PP=NULL;
   g_lpB=NULL;
   g_lpS=NULL;
   g_poB=NULL;
   g_poS=NULL;
   g_hL5=0.0;
   g_hpArmB=false;
   g_hpArmS=false;
   g_lgB=NULL;
   g_pbB=NULL;
   g_dpB=NULL;
   g_hpA=NULL;
   g_hpD=NULL;
   g_hpT=NULL;
   g_hpW=NULL;
   g_tPb=NULL;
   g_cdB=NULL;
   g_cdS=NULL;
   g_TR=NULL;
   g_UT=NULL;
   g_mEv=false;
   g_iEv=false;
   g_NM=NULL;
   g_ON=NULL;
   g_PT=NULL;
   g_MU=NULL;
   g_lastB=NULL;
   g_lastS=NULL;
   g_bA=NULL;
   g_sA=NULL;
   g_allM=false;
   g_scB=0.0;
   g_scS=0.0;
   g_scMx=0.0;
   g_ofB=0.0;
   g_ofS=0.0;
   g_okB=false;
   g_okS=false;
   g_txB="";
   g_txS="";
   g_ctxMx=0.0;
   g_mx=0.0;
   g_toB=0.0;
   g_toS=0.0;
   g_sigB=false;
   g_sigS=false;
   g_lsB=0.0;
   g_lsS=0.0;
   g_pipSz=0.0;
   g_tpR=NULL;
   g_xEqHi=0.0;
   g_xRef=0.0;
   g_xNc=0.0;
   g_xRun=0.0;
   g_xPause=0.0;
   g_xPauseToday=false;
   g_xDay0=0.0;
   g_xUid=0.0;
   g_xLs=0.0;
   g_xSide=0.0;
   g_xEq=0.0;
   g_xDk=0.0;
   g_xDkL=0.0;
   g_xNewDay=false;
   g_xBase=0.0;
   g_xCar=0.0;
   g_xRisk=0.0;
   g_xFloor=0.0;
   g_xFlBlk=false;
   g_xDlBlk=false;
   g_xFcM=0.0;
   g_xMo=0.0;
   g_xMc=0.0;
   g_xFc=false;
   g_xFrM=0.0;
   g_xNyC=0.0;
   g_xFri=false;
   g_xBlk=false;
   g_xPos=0.0;
   h_avV0.Reset();
   h_avR0.Reset();
   h_close.Reset();
   h_dKD.Reset();
   h_wdM.Reset();
   h_time.Reset();
   h_hc3.Reset();
   h_atrV.Reset();
   h_exLo0.Reset();
   h_exHi0.Reset();
   h_cvd.Reset();
   h_cvId.Reset();
   h_hasF.Reset();
   h_mfi.Reset();
   h_obv.Reset();
   h_rsi.Reset();
   h_vv.Reset();
   h_pct.Reset();
   h_nyD.Reset();
   h_high.Reset();
   h_low.Reset();
   h_open.Reset();
   GcSweep(true);
   g_gcLim=20000;
   g_ltf0=0;
   g_prevT=0.0;
   LoadInputs();
}

//+------------------------------------------------------------------+
//| MT5: table and lines on the chart (display only)                  |
//+------------------------------------------------------------------+
string g_rows[];
int    g_rowN=0,g_rowOld=0;
void Row(string s) { if (ArraySize(g_rows)<=g_rowN) ArrayResize(g_rows,g_rowN+20); g_rows[g_rowN]=s; g_rowN++; }
color TxtCol() { long c=ChartGetInteger(0,CHART_COLOR_BACKGROUND); if ((c&255)+((c>>8)&255)+((c>>16)&255)>382) return(clrBlack); return(clrWhite); }
void Panel()
{
   if (!g_draw || !InTbl) return;
   g_rowN=0;
   Row(NAME+(g_ready ? "" : " - starting ..."));
   if (g_rtErr) Row("STOPPED: "+g_rtMsg);
   if (g_ready)
   {
      StratRows();
      for (int i=0; i<bk.nE; i++)
      {
         int x=bk.ExitOf(bk.en[i].id);
         Row("waiting "+(bk.en[i].d==1 ? "BUY " : "SELL ")+bk.en[i].id+"  "+DoubleToString(Lots(bk.en[i].q),2)+" lots at "+(IsNa(bk.en[i].lim) ? "market" : TSf(bk.en[i].lim,"mintick"))+(x>=0 ? "  SL "+TSf(bk.ex[x].sl,"mintick")+"  TP "+TSf(bk.ex[x].tp,"mintick") : ""));
      }
      if (bk.nE==0) Row("no waiting order");
      for (int i=0; i<bk.nO; i++) Row("open "+(bk.op[i].d==1 ? "BUY " : "SELL ")+bk.op[i].id+"  "+DoubleToString(bk.op[i].q/g_contract,2)+" lots from "+TSf(bk.op[i].px,"mintick"));
      int    n=0;
      double s=0.0;
      for (int i=0; i<bk.nD; i++) if (bk.cd[i].pnl!=0.0) { n++; s+=bk.cd[i].pnl; }
      Row("closed trades of this EA: "+IntegerToString(n)+", result "+DoubleToString(s,2));
      if (g_note!="") Row(StringSubstr("last: "+g_note,0,62));
   }
   color c=TxtCol();
   for (int i=0; i<g_rowN; i++)
   {
      string nm=g_P+"R"+IntegerToString(i);
      if (ObjectFind(0,nm)<0)
      {
         ObjectCreate(0,nm,OBJ_LABEL,0,0,0.0);
         ObjectSetInteger(0,nm,OBJPROP_CORNER,CORNER_LEFT_UPPER);
         ObjectSetInteger(0,nm,OBJPROP_XDISTANCE,10);
         ObjectSetInteger(0,nm,OBJPROP_YDISTANCE,24+i*17);
         ObjectSetInteger(0,nm,OBJPROP_FONTSIZE,9);
         ObjectSetInteger(0,nm,OBJPROP_SELECTABLE,false);
         ObjectSetInteger(0,nm,OBJPROP_HIDDEN,true);
         ObjectSetString(0,nm,OBJPROP_FONT,"Consolas");
      }
      ObjectSetInteger(0,nm,OBJPROP_COLOR,c);
      ObjectSetString(0,nm,OBJPROP_TEXT,g_rows[i]);
   }
   for (int i=g_rowN; i<g_rowOld; i++) ObjectDelete(0,g_P+"R"+IntegerToString(i));
   g_rowOld=g_rowN;
}
void Line(string nm,double p,color c,string txt)
{
   if (IsNa(p) || p<=0.0) return;
   datetime a=g_cur-12*g_cs,b=g_cur+6*g_cs;
   string   n=g_P+"L"+nm;
   ObjectCreate(0,n,OBJ_TREND,0,a,p,b,p);
   ObjectSetInteger(0,n,OBJPROP_COLOR,c);
   ObjectSetInteger(0,n,OBJPROP_STYLE,STYLE_DASH);
   ObjectSetInteger(0,n,OBJPROP_RAY_RIGHT,false);
   ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
   ObjectSetString(0,n,OBJPROP_TOOLTIP,txt);
   ObjectCreate(0,n+"t",OBJ_TEXT,0,a,p);
   ObjectSetInteger(0,n+"t",OBJPROP_COLOR,c);
   ObjectSetInteger(0,n+"t",OBJPROP_FONTSIZE,8);
   ObjectSetInteger(0,n+"t",OBJPROP_ANCHOR,ANCHOR_LEFT_LOWER);
   ObjectSetInteger(0,n+"t",OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,n+"t",OBJPROP_HIDDEN,true);
   ObjectSetString(0,n+"t",OBJPROP_TEXT,txt);
}
void Lines()
{
   if (!g_draw || !InLin || !g_ready) return;
   ObjectsDeleteAll(0,g_P+"L");
   for (int i=0; i<bk.nE; i++)
   {
      string id=bk.en[i].id;
      int    x=bk.ExitOf(id);
      Line(id+"e",bk.en[i].lim,clrDodgerBlue,(bk.en[i].d==1 ? "BUY limit " : "SELL limit ")+id);
      if (x>=0) { Line(id+"s",bk.ex[x].sl,clrTomato,"SL "+id); Line(id+"t",bk.ex[x].tp,clrSeaGreen,"TP "+id); }
   }
   for (int i=0; i<bk.nO; i++)
   {
      string id=bk.op[i].id;
      int    x=bk.ExitOf(id);
      Line(id+"e",bk.op[i].px,clrDodgerBlue,(bk.op[i].d==1 ? "BUY " : "SELL ")+id);
      if (x>=0) { Line(id+"s",bk.ex[x].sl,clrTomato,"SL "+id); Line(id+"t",bk.ex[x].tp,clrSeaGreen,"TP "+id); }
   }
   ChartRedraw(0);
}

//+------------------------------------------------------------------+
//| MT5: events                                                       |
//+------------------------------------------------------------------+
int OnInit()
{
   NA=MathArcsin(2.0);
   if (MathIsValidNumber(NA)) { Alert(NAME,": this computer has no 'not a number' value"); return(INIT_FAILED); }
   g_sym=_Symbol;
   g_tf=(ENUM_TIMEFRAMES)_Period;
   g_cs=PeriodSeconds(g_tf);
   g_tester=(MQLInfoInteger(MQL_TESTER)!=0);
   g_draw=(!g_tester || MQLInfoInteger(MQL_VISUAL_MODE)!=0);
   g_ready=false;
   g_rtErr=false;
   g_rtMsg="";
   g_note="";
   g_try=0;
   g_wait=0;
   g_dirty=false;
   g_srvBase=(long)MathRound(InSrvHours*3600.0);
   g_contract=SymbolInfoDouble(g_sym,SYMBOL_TRADE_CONTRACT_SIZE);
   g_volMin=SymbolInfoDouble(g_sym,SYMBOL_VOLUME_MIN);
   g_volMax=SymbolInfoDouble(g_sym,SYMBOL_VOLUME_MAX);
   g_volStep=SymbolInfoDouble(g_sym,SYMBOL_VOLUME_STEP);
   g_digits=(int)SymbolInfoInteger(g_sym,SYMBOL_DIGITS);
   b_tick=SymbolInfoDouble(g_sym,SYMBOL_TRADE_TICK_SIZE);
   if (g_contract<=0.0 || g_volStep<=0.0 || b_tick<=0.0) { Alert(NAME,": the symbol's data is not there yet - attach the EA again"); return(INIT_FAILED); }
   b_csec=(double)g_cs;
   b_sym=g_sym;
   b_cur=SymbolInfoString(g_sym,SYMBOL_CURRENCY_PROFIT);
   ENUM_SYMBOL_CALC_MODE cm=(ENUM_SYMBOL_CALC_MODE)SymbolInfoInteger(g_sym,SYMBOL_TRADE_CALC_MODE);
   b_symtype=((cm==SYMBOL_CALC_MODE_FOREX || cm==SYMBOL_CALC_MODE_FOREX_NO_LEVERAGE) && StringFind(g_sym,"XAU")<0 && StringFind(g_sym,"XAG")<0 ? "forex" : "cfd");
   b_per=(g_cs==604800 ? "W" : (g_cs==86400 ? "D" : IntegerToString(g_cs/60)));
   LoadInputs();
   string bad=CheckInputs();
   if (bad=="" && InWarm<1000) bad="History candles to read: 1,000 or more";
   if (bad=="") bad=StratCheck();
   if (bad!="") { Alert(NAME,": ",bad); return(INIT_PARAMETERS_INCORRECT); }
   if (AccountInfoInteger(ACCOUNT_MARGIN_MODE)!=ACCOUNT_MARGIN_MODE_RETAIL_HEDGING) { Alert(NAME,": this EA needs a HEDGING account (this one is netting)"); return(INIT_PARAMETERS_INCORRECT); }
   g_P="ENX"+IntegerToString(InMagic)+"_";
   ObjectsDeleteAll(0,g_P);
   g_rowOld=0;
   g_trade.SetExpertMagicNumber((ulong)InMagic);
   g_trade.SetDeviationInPoints((ulong)InSlip);
   g_trade.SetTypeFillingBySymbol(g_sym);
   g_trade.SetMarginMode();
   g_trade.LogLevel(LOG_LEVEL_ERRORS);
   g_otime=((SymbolInfoInteger(g_sym,SYMBOL_EXPIRATION_MODE)&SYMBOL_EXPIRATION_GTC)!=0 ? ORDER_TIME_GTC : ORDER_TIME_DAY);
   if (!g_tester)
   {
      long now=(long)TimeGMT(),off=(long)TimeTradeServer()-now;
      if (MathAbs((double)(off-SrvOff(now)))>900.0) Print(NAME," WARNING: the broker clock is UTC",(off>=0 ? "+" : ""),DoubleToString((double)off/3600.0,1)," now, the settings say UTC+",DoubleToString((double)SrvOff(now)/3600.0,1)," - check 'Broker clock' (New York days depend on it)");
   }
   EventSetTimer(1);
   if (!g_tester) TryInit();
   if (g_rtErr) { Alert(NAME,": ",g_rtMsg); return(INIT_PARAMETERS_INCORRECT); }
   Panel();
   Lines();
   return(INIT_SUCCEEDED);
}
void OnDeinit(const int reason)
{
   EventKillTimer();
   // waiting orders stay only when MT5 is closed (the broker keeps them with stop and target; the next start sorts them out)
   if (reason!=REASON_CLOSE && reason!=REASON_RECOMPILE && g_ready)
      for (int i=OrdersTotal()-1; i>=0; i--)
      {
         ulong tk=OrderGetTicket(i);
         if (tk!=0 && MyOrder() && !g_trade.OrderDelete(tk)) Print(NAME,": order #",IntegerToString((long)tk)," not deleted");
      }
   if (g_P!="") ObjectsDeleteAll(0,g_P);
   ResetAll();
   g_ready=false;
}
void OnTradeTransaction(const MqlTradeTransaction &trans,const MqlTradeRequest &request,const MqlTradeResult &result)
{
   if (trans.type==TRADE_TRANSACTION_DEAL_ADD) g_newDeal=true;
}
void OnTimer()
{
   if (g_rtErr) return;
   if (!g_ready)
   {
      if (TryInit()) Lines();
      if (g_rtErr) Alert(NAME," stopped: ",g_rtMsg);
      Panel();
   }
   else if (g_dirty) Work();
}
void OnTick()
{
   if (g_rtErr) return;
   if (!g_ready)
   {
      if (!TryInit()) { if (g_rtErr) { Alert(NAME," stopped: ",g_rtMsg); Panel(); } return; }
      Work();
      Panel();
      Lines();
      return;
   }
   datetime t0=iTime(g_sym,g_tf,0);
   if (t0>g_cur)
   {
      NewBars(t0);
      if (g_rtErr) { Alert(NAME," stopped: ",g_rtMsg); Panel(); return; }
      if (g_cur==t0) { Work(); Panel(); Lines(); return; }
   }
   Work();
}
