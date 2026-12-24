//+------------------------------------------------------------------+
//| SMC Fractal EA by EnthraX - v2.5 (Dec 2026)                       |
//| The TradingView strategy 'SMC Fractal Strategy by EnthraX v2.5'   |
//| for MetaTrader 5: the same rules and settings.                    |
//+------------------------------------------------------------------+

#property copyright "Punit"
#property version   "2.50"
#property description "SMC Fractal EA by EnthraX v2.5 - the rules of the TradingView strategy v2.5 in MetaTrader 5."
#property description "Charts: M1, M5, M15, H1, H4, D1, W1. Hedging account. Test it on a demo account first."

#include <Trade\Trade.mqh>
#define NAME "SMC Fractal EA v2.5"
#define PYR 20

//---- choices
enum E_iLegTf
{
   E_iLegTf_0, // Chart
   E_iLegTf_1, // 5m
   E_iLegTf_2, // 15m
   E_iLegTf_3, // 1h
   E_iLegTf_4, // 4h
   E_iLegTf_5, // 1D
   E_iLegTf_6 // 1W
};
string Tx(E_iLegTf v)
{
   if (v==E_iLegTf_0) return("Chart");
   if (v==E_iLegTf_1) return("5m");
   if (v==E_iLegTf_2) return("15m");
   if (v==E_iLegTf_3) return("1h");
   if (v==E_iLegTf_4) return("4h");
   if (v==E_iLegTf_5) return("1D");
   return("1W");
}
enum E_iBfU
{
   E_iBfU_0, // Price
   E_iBfU_1, // Pips
   E_iBfU_2 // % of price
};
string Tx(E_iBfU v)
{
   if (v==E_iBfU_0) return("Price");
   if (v==E_iBfU_1) return("Pips");
   return("% of price");
}
enum E_iTgL
{
   E_iTgL_0, // Lower leg
   E_iTgL_1, // Middle leg
   E_iTgL_2 // Higher leg
};
string Tx(E_iTgL v)
{
   if (v==E_iTgL_0) return("Lower leg");
   if (v==E_iTgL_1) return("Middle leg");
   return("Higher leg");
}
enum E_iTgM
{
   E_iTgM_0, // Structure
   E_iTgM_1, // R multiple
   E_iTgM_2 // Whichever comes first
};
string Tx(E_iTgM v)
{
   if (v==E_iTgM_0) return("Structure");
   if (v==E_iTgM_1) return("R multiple");
   return("Whichever comes first");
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

enum EDst
{
   DST_EU, // European summer time (FxPro)
   DST_US, // US summer time
   DST_NONE // no summer time
};

//+------------------------------------------------------------------+
//| SETTINGS (the same as in the TradingView strategy)               |
//+------------------------------------------------------------------+
input group "1. Timeframes and structure"
input E_iLegTf In_iLegTf=E_iLegTf_0; // Leg timeframe (G)
input bool In_iChkC=true; // Sweep check for a CHOCH
input bool In_iChkB=true; // Sweep check for a BOS
input double In_iPct=50.0; // Leg line (% of the leg)
input bool In_altMode=false; // Alternate rule (a BOS needs its IDM taken first)
input bool In_pbR1=false; // Pullback rule 1 - body bigger than the longest wick
input bool In_pbR2=false; // Pullback rule 2 - close beyond the previous candle's body
input bool In_pbR3=true; // Pullback rule 3 - two candles after a sweep of the opposite level
input bool In_iWeak=false; // Weak leg: trade a failed (sweep) break only after a CHOCH
input group "2. Retracement"
input bool In_iRtS=true; // Retracement CHOCH must be strong
input bool In_iRtN=false; // Trades need the retracement CHOCH first
input group "3. POIs and liquidity"
input bool In_iFvg=true; // POI: FVG
input bool In_iOb=true; // POI: order block (candle 1 of the FVG)
input int In_iZCap=10; // Zones kept per timeframe and side
input bool In_iLine=true; // The 50% line is a POI too
input double In_iNear=10.0; // - 'just before the line' (% of the leg)
input bool In_iLqA=false; // POI needs liquidity in front of it
input bool In_iSwB=false; // POI must be swept (wick beyond its far edge)
input bool In_iBig=false; // Overlapping POIs: the biggest one decides the CHOCH
input bool In_iStk=false; // Overlapping POIs: hierarchy (the level reached decides)
input bool In_iLnF=false; // - the 50% line still trades on its own after a POI was reached
input group "4. Reactions"
input bool In_iSg1=true; // Reaction CHOCH must be strong
input bool In_iSg2=true; // 2nd CHOCH must be strong
input bool In_iMulti=false; // Several trades on the same side at once
input bool In_vwOn=false; // VWAP filter: a daily VWAP bounce first, on the right side of the weekly VWAP
input int In_vwN=6; // - the bounce was within the last N candles
input bool In_iEnd=true; // A setup ends at the next BOS of its CHOCH timeframe
input group "5. Entries"
input bool In_iEA=false; // A - limit at the last POI of the leg (no CHOCH)
input bool In_iEB=true; // B - limit at the line of the 1st CHOCH leg
input bool In_iEC=false; // C - limit at the last POI of the 1st CHOCH leg
input bool In_iED=true; // D - market at the close of the 2nd CHOCH
input bool In_iEE=false; // E - limit at the line of the 2nd CHOCH leg
input bool In_iEF=false; // F - limit at the last POI of the 2nd CHOCH leg
input bool In_iEG0=false; // G - R-point limit on the leg (no CHOCH)
input bool In_iEG1=false; // G - R-point limit on the 1st CHOCH leg
input bool In_iEG2=false; // G - R-point limit on the 2nd CHOCH leg
input double In_iASw=10.0; // A: swing 'just beyond the POI' (% of the leg)
input bool In_tpOn=false; // H - tap candle: thin prints + day POC moving (no CHOCH)
input double In_tpTh=10.0; // - thin prints: most volume at the extreme (%)
input bool In_orOn=false; // I - tap candle: opening range break + day POC moving (no CHOCH)
input group "6. Stop and target"
input E_iBfU In_iBfU=E_iBfU_0; // Stop buffer unit
input double In_iBfV=1.0; // Stop buffer
input double In_iPip=0.0; // Pip size (0 = auto)
input E_iTgL In_iTgL=E_iTgL_2; // Target leg
input E_iTgM In_iTgM=E_iTgM_2; // Target mode
input double In_iRR=3.0; // R value
input double In_iMinR=0.0; // Minimum R (0 = off)
input group "7. Trade management"
input bool In_iBeOn=false; // Break-even
input double In_iBeR=1.0; // - at R
input bool In_iPcOn=false; // Partial close
input double In_iPcP=50.0; // - close %
input double In_iPcR=1.0; // - at R
input bool In_iTrOn=false; // Trailing stop (swings of the reaction timeframe)
input group "8. Trades and time exits"
input bool In_xRev=false; // Close and reverse on an opposite setup
input bool In_xFcOn=false; // Force close every day at (IST)
input string In_xFcT="02:00"; // - force close time (IST, HH:MM)
input bool In_xFriOn=false; // Close before the weekend: Friday at (New York)
input string In_xFriT="16:00"; // - Friday close time (New York, HH:MM)
input bool In_kzOn=false; // Only take entries in kill zones
input bool In_kzAs=true; // - Asia (20:00 - 00:00 New York)
input bool In_kzLo=true; // - London (02:00 - 05:00 New York)
input bool In_kzNw=true; // - New York (07:00 - 10:00 New York)
input bool In_kzLc=true; // - London Close (10:00 - 12:00 New York)
input bool In_kzNy=true; // - follow New York summer / winter time
input int In_kzShift=0; // - hour shift (+ / - 1)
input bool In_kzEnd=false; // - close the open trade when a kill zone ends
input group "9. Position size"
input E_xRkM In_xRkM=E_xRkM_0; // Risk per trade
input double In_xRkA=50.0; // - amount
input double In_xRkP=0.5; // - % of equity
input double In_xStep=0.01; // Lot step
input double In_xLev=100.0; // Max leverage (0 = no limit)
input group "10. Account protection"
input bool In_xFlOn=false; // Account floor - only cap the risk
input double In_xFlMost=3000.0; // - most to lose
input double In_xFlLock=50.0; // - lock % of the best profit
input double In_xFlPct=10.0; // - risk at most % of the cushion
input bool In_xPsOn=false; // Pause after losses in a row
input int In_xPsN=4; // - losses in a row
input int In_xPsD=3; // - pause days
input bool In_xDlOn=false; // Daily loss limit
input double In_xDlA=200.0; // - amount
input group "MT5. Broker, orders, chart"
input long InMagic=2512251; // Magic number (another one for each chart)
input double InSrvHours=2.0; // Broker clock: hours from UTC in winter
input EDst InSrvDst=DST_EU; // Broker clock: summer time
input int InWarm=50000; // History candles to read at the start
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
//| STRATEGY: objects                                                |
//+------------------------------------------------------------------+
class ArrD;
class ArrB;
class ArrS;
class SLine;
class SwingTracker;
class TLvl;
class Tier;
class Iv;
class Eng;
class Ev;
class Ag;
class Cd;
class Zn;
class ZS;
class Lg;
class Rc;
class Od;
class Tr;
class Of;
class Arr_Ag;
class Arr_Eng;
class Arr_Ev;
class Arr_Iv;
class Arr_Od;
class Arr_Rc;
class Arr_Tr;
class Arr_ZS;
class Arr_Zn;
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
   bool idmHit;
   bool swpT;
   bool sg;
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
      idmHit=false;
      swpT=false;
      sg=false;
   }
   virtual void Mark();
};
class SwingTracker : public GcObj
{
public:
   double potential;
   double potentialBar;
   double count;
   double refLevel;
   bool swept;
   double cP;
   double cB;
   double at;
   double sw;
   ArrD *wN;
   ArrD *wV;
   ArrD *cL;
   SwingTracker()
   {
      potential=-(1e+18);
      potentialBar=NA;
      count=0.0;
      refLevel=NA;
      swept=false;
      cP=NA;
      cB=NA;
      at=-1.0;
      sw=-(1e+18);
      wN=NULL;
      wV=NULL;
      cL=NULL;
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
   bool sg;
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
      sg=false;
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
   bool ev;
   double hi;
   double lo;
   Tier()
   {
      tr=0.0;
      anc=NA;
      c=NULL;
      f=NULL;
      ev=false;
      hi=NA;
      lo=NA;
   }
   virtual void Mark();
};
class Iv : public GcObj
{
public:
   bool n;
   double d;
   double kind;
   bool sg;
   double p;
   double bt;
   double t;
   double sp;
   double sw;
   double key;
   double c;
   Iv()
   {
      n=false;
      d=NA;
      kind=NA;
      sg=false;
      p=NA;
      bt=NA;
      t=NA;
      sp=NA;
      sw=NA;
      key=NA;
      c=NA;
   }
   virtual void Mark();
};
class Eng : public GcObj
{
public:
   double k;
   double n;
   double q;
   double off;
   ArrD *bO;
   ArrD *bH;
   ArrD *bL;
   ArrD *bC;
   ArrD *bT;
   double o;
   double h;
   double l;
   double c;
   double t;
   SwingTracker *hT;
   SwingTracker *lT;
   double tr;
   SLine *cl;
   SLine *fl;
   double up;
   double dn;
   bool ch;
   double hi;
   double lo;
   double hiB;
   double loB;
   double ev;
   double lastE;
   double lastD;
   bool lastS;
   double swH;
   double swHt;
   double swL;
   double swLt;
   bool pend;
   double pKey;
   double pC;
   bool wkN;
   bool wk;
   bool iOn;
   double key;
   bool huH;
   bool huL;
   double laH;
   double laL;
   double nPh;
   double nPhB;
   double nPl;
   double nPlB;
   SwingTracker *aHT;
   SwingTracker *aLT;
   ArrD *pvHP;
   ArrD *pvHB;
   ArrD *pvLP;
   ArrD *pvLB;
   Tier *I;
   Tier *N;
   Arr_Iv *iq;
   Eng()
   {
      k=NA;
      n=-1.0;
      q=0.0;
      off=0.0;
      bO=NULL;
      bH=NULL;
      bL=NULL;
      bC=NULL;
      bT=NULL;
      o=NA;
      h=NA;
      l=NA;
      c=NA;
      t=NA;
      hT=NULL;
      lT=NULL;
      tr=0.0;
      cl=NULL;
      fl=NULL;
      up=1e+18;
      dn=-(1e+18);
      ch=true;
      hi=-(1e+18);
      lo=1e+18;
      hiB=-1.0;
      loB=-1.0;
      ev=0.0;
      lastE=0.0;
      lastD=0.0;
      lastS=false;
      swH=NA;
      swHt=NA;
      swL=NA;
      swLt=NA;
      pend=false;
      pKey=NA;
      pC=NA;
      wkN=false;
      wk=false;
      iOn=false;
      key=NA;
      huH=true;
      huL=true;
      laH=NA;
      laL=NA;
      nPh=NA;
      nPhB=NA;
      nPl=NA;
      nPlB=NA;
      aHT=NULL;
      aLT=NULL;
      pvHP=NULL;
      pvHB=NULL;
      pvLP=NULL;
      pvLB=NULL;
      I=NULL;
      N=NULL;
      iq=NULL;
   }
   virtual void Mark();
};
class Ev : public GcObj
{
public:
   double k;
   double d;
   double kind;
   bool sg;
   double t;
   double sp;
   double st;
   double bp;
   double bt;
   bool wk;
   Ev()
   {
      k=NA;
      d=NA;
      kind=NA;
      sg=false;
      t=NA;
      sp=NA;
      st=NA;
      bp=NA;
      bt=NA;
      wk=false;
   }
   virtual void Mark();
};
class Ag : public GcObj
{
public:
   double st;
   double cl;
   bool op;
   double o;
   double h;
   double l;
   double v;
   Ag()
   {
      st=NA;
      cl=NA;
      op=false;
      o=NA;
      h=NA;
      l=NA;
      v=0.0;
   }
   virtual void Mark();
};
class Cd : public GcObj
{
public:
   double o;
   double h;
   double l;
   double c;
   double ts;
   double te;
   double v;
   Cd()
   {
      o=NA;
      h=NA;
      l=NA;
      c=NA;
      ts=NA;
      te=NA;
      v=0.0;
   }
   virtual void Mark();
};
class Zn : public GcObj
{
public:
   double top;
   double bot;
   double mid;
   double d;
   double k;
   double t0;
   double te;
   bool ob;
   double uid;
   double ne;
   double fe;
   bool ot;
   double og;
   bool fU;
   bool oU;
   bool fA;
   bool oA;
   bool aS;
   bool aO;
   bool dead;
   double sF;
   double sO;
   bool tU;
   Zn()
   {
      top=NA;
      bot=NA;
      mid=NA;
      d=NA;
      k=NA;
      t0=NA;
      te=NA;
      ob=false;
      uid=NA;
      ne=NA;
      fe=NA;
      ot=false;
      og=NA;
      fU=false;
      oU=false;
      fA=false;
      oA=false;
      aS=false;
      aO=false;
      dead=false;
      sF=0.0;
      sO=0.0;
      tU=false;
   }
   virtual void Mark();
};
class ZS : public GcObj
{
public:
   Arr_Zn *dm;
   Arr_Zn *sp;
   double t1;
   double t2;
   double gD;
   double gS;
   ZS()
   {
      dm=NULL;
      sp=NULL;
      t1=NA;
      t2=NA;
      gD=-(1e+18);
      gS=1e+18;
   }
   virtual void Mark();
};
class Lg : public GcObj
{
public:
   double d;
   double ev;
   double uid;
   double S;
   double X;
   double ln;
   double T;
   bool Tf;
   double SB;
   double XB;
   double lq;
   double lqS;
   double lqX;
   bool lqN;
   double lqB;
   double pn;
   double rx;
   double runX;
   double tX;
   double cH;
   double cL;
   double rSt;
   string rTx;
   bool lnU;
   bool lnA;
   bool g0U;
   bool g0S;
   bool wk;
   bool wU;
   double hY;
   ArrD *mH;
   ArrD *mL;
   Lg()
   {
      d=0.0;
      ev=-1.0;
      uid=0.0;
      S=NA;
      X=NA;
      ln=NA;
      T=NA;
      Tf=false;
      SB=NA;
      XB=NA;
      lq=NA;
      lqS=NA;
      lqX=NA;
      lqN=false;
      lqB=NA;
      pn=0.0;
      rx=NA;
      runX=NA;
      tX=NA;
      cH=NA;
      cL=NA;
      rSt=NA;
      rTx="";
      lnU=false;
      lnA=false;
      g0U=false;
      g0S=false;
      wk=false;
      wU=false;
      hY=NA;
      mH=NULL;
      mL=NULL;
   }
   virtual void Mark();
};
class Rc : public GcObj
{
public:
   bool on;
   double src;
   Zn *zn;
   double zk;
   double d;
   double k1;
   double k2;
   double uid;
   double t;
   double sp;
   double leg;
   bool dNow;
   ArrB *spt;
   string bt;
   string tx;
   double tx2;
   bool i1;
   Arr_Zn *gz;
   double tc;
   double tc2;
   Rc()
   {
      on=true;
      src=NA;
      zn=NULL;
      zk=NA;
      d=NA;
      k1=NA;
      k2=-1.0;
      uid=NA;
      t=NA;
      sp=NA;
      leg=NA;
      dNow=false;
      spt=NULL;
      bt="";
      tx="";
      tx2=-9.0;
      i1=false;
      gz=NULL;
      tc=NA;
      tc2=NA;
   }
   virtual void Mark();
};
class Od : public GcObj
{
public:
   string id;
   double kind;
   Rc *rc;
   Zn *zn;
   double part;
   double leg;
   double ty;
   double d;
   double en;
   double sl;
   double tp;
   bool fx;
   double cls;
   double tk;
   string txt;
   bool hasP;
   double tpP;
   bool vb;
   double ts;
   Od()
   {
      id="";
      kind=NA;
      rc=NULL;
      zn=NULL;
      part=NA;
      leg=NA;
      ty=NA;
      d=NA;
      en=NA;
      sl=NA;
      tp=NA;
      fx=false;
      cls=NA;
      tk=NA;
      txt="";
      hasP=false;
      tpP=NA;
      vb=false;
      ts=NA;
   }
   virtual void Mark();
};
class Tr : public GcObj
{
public:
   string id;
   double d;
   double en;
   double sl;
   double tp;
   double tpP;
   double rk;
   double tk;
   double cls;
   double bar;
   double t0;
   string txt;
   bool m;
   bool p;
   bool be;
   double mfe;
   double xp;
   double ts;
   Tr()
   {
      id="";
      d=NA;
      en=NA;
      sl=NA;
      tp=NA;
      tpP=NA;
      rk=NA;
      tk=NA;
      cls=NA;
      bar=NA;
      t0=NA;
      txt="";
      m=true;
      p=false;
      be=false;
      mfe=NA;
      xp=NA;
      ts=NA;
   }
   virtual void Mark();
};
class Of : public GcObj
{
public:
   double dk;
   double wk;
   double n;
   double h;
   double l;
   double c;
   double dp;
   double dv;
   double wp;
   double wv;
   ArrD *dH;
   ArrD *dL;
   ArrD *dV;
   ArrD *P;
   double st;
   double base;
   double pi;
   double pm;
   double dev;
   double poc;
   double orH;
   double orL;
   double atr;
   ArrD *fH;
   ArrD *fL;
   ArrD *fV;
   double bU;
   double bD;
   double wS;
   double m;
   double oS;
   bool tU;
   bool tD;
   Of()
   {
      dk=NA;
      wk=NA;
      n=0.0;
      h=NA;
      l=NA;
      c=NA;
      dp=0.0;
      dv=0.0;
      wp=0.0;
      wv=0.0;
      dH=NULL;
      dL=NULL;
      dV=NULL;
      P=NULL;
      st=NA;
      base=NA;
      pi=0.0;
      pm=0.0;
      dev=NA;
      poc=NA;
      orH=NA;
      orL=NA;
      atr=NA;
      fH=NULL;
      fL=NULL;
      fV=NULL;
      bU=-999.0;
      bD=-999.0;
      wS=0.0;
      m=0.0;
      oS=0.0;
      tU=false;
      tD=false;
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

class Arr_Ag : public GcObj
{
public:
   Ag *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Ag() { n=0; h=0; cap=0; }
   void   room();
   Ag *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Ag *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Ag *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Ag *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Ag *x);
   Ag *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Ag *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Ag *remove(double i);
   Ag *first() { return(get(0.0)); }
   Ag *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Ag *a,Ag *b);
   bool   includes(Ag *x) { return(indexof(x)>=0.0); }
   double indexof(Ag *x);
   double lastindexof(Ag *x);
   Arr_Ag *slice(double a,double b);
   Arr_Ag *copy() { return(slice(0.0,(double)n)); }
   Arr_Ag *concat(Arr_Ag *o);
   virtual void Mark();
};

class Arr_Eng : public GcObj
{
public:
   Eng *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Eng() { n=0; h=0; cap=0; }
   void   room();
   Eng *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Eng *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Eng *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Eng *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Eng *x);
   Eng *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Eng *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Eng *remove(double i);
   Eng *first() { return(get(0.0)); }
   Eng *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Eng *a,Eng *b);
   bool   includes(Eng *x) { return(indexof(x)>=0.0); }
   double indexof(Eng *x);
   double lastindexof(Eng *x);
   Arr_Eng *slice(double a,double b);
   Arr_Eng *copy() { return(slice(0.0,(double)n)); }
   Arr_Eng *concat(Arr_Eng *o);
   virtual void Mark();
};

class Arr_Ev : public GcObj
{
public:
   Ev *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Ev() { n=0; h=0; cap=0; }
   void   room();
   Ev *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Ev *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Ev *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Ev *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Ev *x);
   Ev *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Ev *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Ev *remove(double i);
   Ev *first() { return(get(0.0)); }
   Ev *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Ev *a,Ev *b);
   bool   includes(Ev *x) { return(indexof(x)>=0.0); }
   double indexof(Ev *x);
   double lastindexof(Ev *x);
   Arr_Ev *slice(double a,double b);
   Arr_Ev *copy() { return(slice(0.0,(double)n)); }
   Arr_Ev *concat(Arr_Ev *o);
   virtual void Mark();
};

class Arr_Iv : public GcObj
{
public:
   Iv *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Iv() { n=0; h=0; cap=0; }
   void   room();
   Iv *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Iv *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Iv *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Iv *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Iv *x);
   Iv *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Iv *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Iv *remove(double i);
   Iv *first() { return(get(0.0)); }
   Iv *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Iv *a,Iv *b);
   bool   includes(Iv *x) { return(indexof(x)>=0.0); }
   double indexof(Iv *x);
   double lastindexof(Iv *x);
   Arr_Iv *slice(double a,double b);
   Arr_Iv *copy() { return(slice(0.0,(double)n)); }
   Arr_Iv *concat(Arr_Iv *o);
   virtual void Mark();
};

class Arr_Od : public GcObj
{
public:
   Od *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Od() { n=0; h=0; cap=0; }
   void   room();
   Od *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Od *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Od *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Od *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Od *x);
   Od *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Od *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Od *remove(double i);
   Od *first() { return(get(0.0)); }
   Od *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Od *a,Od *b);
   bool   includes(Od *x) { return(indexof(x)>=0.0); }
   double indexof(Od *x);
   double lastindexof(Od *x);
   Arr_Od *slice(double a,double b);
   Arr_Od *copy() { return(slice(0.0,(double)n)); }
   Arr_Od *concat(Arr_Od *o);
   virtual void Mark();
};

class Arr_Rc : public GcObj
{
public:
   Rc *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Rc() { n=0; h=0; cap=0; }
   void   room();
   Rc *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Rc *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Rc *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Rc *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Rc *x);
   Rc *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Rc *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Rc *remove(double i);
   Rc *first() { return(get(0.0)); }
   Rc *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Rc *a,Rc *b);
   bool   includes(Rc *x) { return(indexof(x)>=0.0); }
   double indexof(Rc *x);
   double lastindexof(Rc *x);
   Arr_Rc *slice(double a,double b);
   Arr_Rc *copy() { return(slice(0.0,(double)n)); }
   Arr_Rc *concat(Arr_Rc *o);
   virtual void Mark();
};

class Arr_Tr : public GcObj
{
public:
   Tr *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Tr() { n=0; h=0; cap=0; }
   void   room();
   Tr *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Tr *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Tr *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Tr *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Tr *x);
   Tr *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Tr *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Tr *remove(double i);
   Tr *first() { return(get(0.0)); }
   Tr *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Tr *a,Tr *b);
   bool   includes(Tr *x) { return(indexof(x)>=0.0); }
   double indexof(Tr *x);
   double lastindexof(Tr *x);
   Arr_Tr *slice(double a,double b);
   Arr_Tr *copy() { return(slice(0.0,(double)n)); }
   Arr_Tr *concat(Arr_Tr *o);
   virtual void Mark();
};

class Arr_ZS : public GcObj
{
public:
   ZS *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_ZS() { n=0; h=0; cap=0; }
   void   room();
   ZS *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   ZS *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,ZS *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(ZS *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(ZS *x);
   ZS *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   ZS *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   ZS *remove(double i);
   ZS *first() { return(get(0.0)); }
   ZS *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(ZS *a,ZS *b);
   bool   includes(ZS *x) { return(indexof(x)>=0.0); }
   double indexof(ZS *x);
   double lastindexof(ZS *x);
   Arr_ZS *slice(double a,double b);
   Arr_ZS *copy() { return(slice(0.0,(double)n)); }
   Arr_ZS *concat(Arr_ZS *o);
   virtual void Mark();
};

class Arr_Zn : public GcObj
{
public:
   Zn *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_Zn() { n=0; h=0; cap=0; }
   void   room();
   Zn *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   Zn *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,Zn *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(Zn *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(Zn *x);
   Zn *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   Zn *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   Zn *remove(double i);
   Zn *first() { return(get(0.0)); }
   Zn *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(Zn *a,Zn *b);
   bool   includes(Zn *x) { return(indexof(x)>=0.0); }
   double indexof(Zn *x);
   double lastindexof(Zn *x);
   Arr_Zn *slice(double a,double b);
   Arr_Zn *copy() { return(slice(0.0,(double)n)); }
   Arr_Zn *concat(Arr_Zn *o);
   virtual void Mark();
};

ArrD *NewArrD(double m,double x);
ArrB *NewArrB(double m,bool x);
ArrS *NewArrS(double m,string x);
Arr_Ag *NewArr_Ag(double m,Ag *x);
Arr_Eng *NewArr_Eng(double m,Eng *x);
Arr_Ev *NewArr_Ev(double m,Ev *x);
Arr_Iv *NewArr_Iv(double m,Iv *x);
Arr_Od *NewArr_Od(double m,Od *x);
Arr_Rc *NewArr_Rc(double m,Rc *x);
Arr_Tr *NewArr_Tr(double m,Tr *x);
Arr_ZS *NewArr_ZS(double m,ZS *x);
Arr_Zn *NewArr_Zn(double m,Zn *x);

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


void Arr_Ag::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Ag::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Ag::unshift(Ag *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Ag *Arr_Ag::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Ag *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Ag::same(Ag *a,Ag *b)
{
   return(a==b);
}
double Arr_Ag::indexof(Ag *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Ag::lastindexof(Ag *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Ag *Arr_Ag::slice(double a,double b)
{
   Arr_Ag *r=NewArr_Ag(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Ag *Arr_Ag::concat(Arr_Ag *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Ag::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Ag *NewArr_Ag(double m,Ag *x)
{
   Arr_Ag *r=new Arr_Ag;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Eng::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Eng::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Eng::unshift(Eng *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Eng *Arr_Eng::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Eng *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Eng::same(Eng *a,Eng *b)
{
   return(a==b);
}
double Arr_Eng::indexof(Eng *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Eng::lastindexof(Eng *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Eng *Arr_Eng::slice(double a,double b)
{
   Arr_Eng *r=NewArr_Eng(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Eng *Arr_Eng::concat(Arr_Eng *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Eng::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Eng *NewArr_Eng(double m,Eng *x)
{
   Arr_Eng *r=new Arr_Eng;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Ev::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Ev::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Ev::unshift(Ev *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Ev *Arr_Ev::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Ev *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Ev::same(Ev *a,Ev *b)
{
   return(a==b);
}
double Arr_Ev::indexof(Ev *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Ev::lastindexof(Ev *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Ev *Arr_Ev::slice(double a,double b)
{
   Arr_Ev *r=NewArr_Ev(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Ev *Arr_Ev::concat(Arr_Ev *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Ev::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Ev *NewArr_Ev(double m,Ev *x)
{
   Arr_Ev *r=new Arr_Ev;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Iv::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Iv::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Iv::unshift(Iv *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Iv *Arr_Iv::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Iv *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Iv::same(Iv *a,Iv *b)
{
   return(a==b);
}
double Arr_Iv::indexof(Iv *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Iv::lastindexof(Iv *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Iv *Arr_Iv::slice(double a,double b)
{
   Arr_Iv *r=NewArr_Iv(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Iv *Arr_Iv::concat(Arr_Iv *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Iv::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Iv *NewArr_Iv(double m,Iv *x)
{
   Arr_Iv *r=new Arr_Iv;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Od::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Od::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Od::unshift(Od *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Od *Arr_Od::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Od *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Od::same(Od *a,Od *b)
{
   return(a==b);
}
double Arr_Od::indexof(Od *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Od::lastindexof(Od *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Od *Arr_Od::slice(double a,double b)
{
   Arr_Od *r=NewArr_Od(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Od *Arr_Od::concat(Arr_Od *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Od::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Od *NewArr_Od(double m,Od *x)
{
   Arr_Od *r=new Arr_Od;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Rc::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Rc::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Rc::unshift(Rc *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Rc *Arr_Rc::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Rc *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Rc::same(Rc *a,Rc *b)
{
   return(a==b);
}
double Arr_Rc::indexof(Rc *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Rc::lastindexof(Rc *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Rc *Arr_Rc::slice(double a,double b)
{
   Arr_Rc *r=NewArr_Rc(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Rc *Arr_Rc::concat(Arr_Rc *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Rc::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Rc *NewArr_Rc(double m,Rc *x)
{
   Arr_Rc *r=new Arr_Rc;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Tr::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Tr::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Tr::unshift(Tr *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Tr *Arr_Tr::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Tr *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Tr::same(Tr *a,Tr *b)
{
   return(a==b);
}
double Arr_Tr::indexof(Tr *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Tr::lastindexof(Tr *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Tr *Arr_Tr::slice(double a,double b)
{
   Arr_Tr *r=NewArr_Tr(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Tr *Arr_Tr::concat(Arr_Tr *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Tr::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Tr *NewArr_Tr(double m,Tr *x)
{
   Arr_Tr *r=new Arr_Tr;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_ZS::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_ZS::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_ZS::unshift(ZS *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
ZS *Arr_ZS::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   ZS *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_ZS::same(ZS *a,ZS *b)
{
   return(a==b);
}
double Arr_ZS::indexof(ZS *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_ZS::lastindexof(ZS *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_ZS *Arr_ZS::slice(double a,double b)
{
   Arr_ZS *r=NewArr_ZS(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_ZS *Arr_ZS::concat(Arr_ZS *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_ZS::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_ZS *NewArr_ZS(double m,ZS *x)
{
   Arr_ZS *r=new Arr_ZS;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_Zn::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_Zn::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_Zn::unshift(Zn *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
Zn *Arr_Zn::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   Zn *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_Zn::same(Zn *a,Zn *b)
{
   return(a==b);
}
double Arr_Zn::indexof(Zn *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_Zn::lastindexof(Zn *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_Zn *Arr_Zn::slice(double a,double b)
{
   Arr_Zn *r=NewArr_Zn(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_Zn *Arr_Zn::concat(Arr_Zn *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_Zn::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_Zn *NewArr_Zn(double m,Zn *x)
{
   Arr_Zn *r=new Arr_Zn;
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
string g_iLegTf="";
bool g_iChkC=false;
bool g_iChkB=false;
double g_iPct=0.0;
bool g_altMode=false;
bool g_pbR1=false;
bool g_pbR2=false;
bool g_pbR3=false;
bool g_dStudy=false;
bool g_iWeak=false;
double g_iLtN=0.0;
double g_iCbN=0.0;
bool g_iRtS=false;
bool g_iRtN=false;
bool g_iFvg=false;
bool g_iOb=false;
double g_iZCap=0.0;
bool g_iLine=false;
double g_iNear=0.0;
bool g_iLqA=false;
bool g_iSwB=false;
bool g_iBig=false;
bool g_iStk=false;
bool g_iLnF=false;
bool g_iSg1=false;
bool g_iSg2=false;
bool g_iMulti=false;
bool g_vwOn=false;
double g_vwN=0.0;
bool g_iEnd=false;
bool g_iEA=false;
bool g_iEB=false;
bool g_iEC=false;
bool g_iED=false;
bool g_iEE=false;
bool g_iEF=false;
bool g_iEG0=false;
bool g_iEG1=false;
bool g_iEG2=false;
double g_iASw=0.0;
bool g_tpOn=false;
double g_tpTh=0.0;
bool g_orOn=false;
string g_iBfU="";
double g_iBfV=0.0;
double g_iPip=0.0;
string g_iTgL="";
string g_iTgM="";
double g_iRR=0.0;
double g_iMinR=0.0;
bool g_iBeOn=false;
double g_iBeR=0.0;
bool g_iPcOn=false;
double g_iPcP=0.0;
double g_iPcR=0.0;
bool g_iTrOn=false;
bool g_xRev=false;
bool g_xFcOn=false;
string g_xFcT="";
bool g_xFriOn=false;
string g_xFriT="";
bool g_kzOn=false;
bool g_kzAs=false;
bool g_kzLo=false;
bool g_kzNw=false;
bool g_kzLc=false;
bool g_kzNy=false;
double g_kzShift=0.0;
bool g_kzEnd=false;
string g_xRkM="";
double g_xRkA=0.0;
double g_xRkP=0.0;
double g_xCs=0.0;
double g_xStep=0.0;
double g_xLev=0.0;
bool g_xFlOn=false;
double g_xFlMost=0.0;
double g_xFlLock=0.0;
double g_xFlPct=0.0;
bool g_xPsOn=false;
double g_xPsN=0.0;
double g_xPsD=0.0;
bool g_xDlOn=false;
double g_xDlA=0.0;
string g_xWhTag="";
bool g_dLbl=false;
bool g_dSig=false;
double g_dSigN=0.0;
double g_dRemN=0.0;
bool g_dInt=false;
bool g_dInn=false;
string g_gA="";
string g_gB="";
string g_gC="";
string g_gD="";
string g_gE="";
string g_gF="";
string g_gG="";
string g_gH="";
string g_gI="";
string g_gJ="";
string g_gK="";
string g_gL="";
string g_NY="";
string g_IST="";
ArrS *g_TFN=NULL;
ArrD *g_ALN=NULL;
ArrS *g_TYN=NULL;
ArrD *g_LVT=NULL;
ArrB *g_ENT=NULL;
double g_csec=0.0;
double g_kC=0.0;
bool g_iMode=false;
bool g_tapOn=false;
double g_kG=0.0;
double g_kB=0.0;
double g_nL=0.0;
bool g_PB1=false;
string g_tkU="";
double g_PIP=0.0;
double g_TGL=0.0;
double g_TGM=0.0;
double g_nReq=0.0;
string g_tfL="";
ArrD *g_uO=NULL;
ArrD *g_uH=NULL;
ArrD *g_uL=NULL;
ArrD *g_uC=NULL;
ArrD *g_uE=NULL;
ArrD *g_uV=NULL;
double g_lenB=0.0;
double g_lenM=0.0;
double g_rat=0.0;
double g_ck0=0.0;
double g_ck1=0.0;
double g_goB=0.0;
bool g_full=false;
Arr_Eng *g_EN=NULL;
Arr_Ag *g_AG=NULL;
Arr_ZS *g_ZT=NULL;
Lg *g_LG=NULL;
Arr_Rc *g_RC=NULL;
Arr_Ev *g_EV=NULL;
Arr_Iv *g_MQ=NULL;
bool g_zAll=false;
ArrD *g_UID=NULL;
Arr_Rc *g_SPR=NULL;
Of *g_OF=NULL;
Arr_Zn *g_TQ=NULL;
ArrD *g_TQp=NULL;
ArrD *g_cbT=NULL;
ArrD *g_cbH=NULL;
ArrD *g_cbL=NULL;
double g_xEq=0.0;
double g_xEqHi=0.0;
double g_xRisk=0.0;
bool g_xFlBlk=false;
double g_xNcQ=0.0;
double g_xNc=0.0;
double g_xRun=0.0;
double g_xPause=0.0;
bool g_xPauseToday=false;
bool g_xPsDay=false;
double g_xDay0=0.0;
double g_xDkL=0.0;
bool g_xDlBlk=false;
double g_xFcM=0.0;
double g_xPc=0.0;
bool g_xFc=false;
double g_xFrM=0.0;
bool g_xFri=false;
bool g_xPsBlk=false;
bool g_kzM=false;
bool g_kzL=false;
bool g_xKz=false;
bool g_xBlk=false;
string g_xTagB="";
double g_pC1=0.0;
double g_pT1=0.0;
bool g_pS1=false;
double g_dA0=0.0;
double g_nP=0.0;
double g_nS=0.0;
double g_cS=0.0;
bool g_run=false;
Arr_Od *g_WO=NULL;
Arr_Tr *g_TRS=NULL;
double g_nOp=0.0;
bool g_LIVE=false;
Arr_Od *g_CV=NULL;
Arr_Od *g_WK=NULL;
double g_xNcF=0.0;
double g_xSer=0.0;
double g_xFills=0.0;
bool g_vwB=false;
bool g_vwS=false;
bool g_gPend=false;
void SLine::Mark()
{
   mk=true;
}
void SwingTracker::Mark()
{
   mk=true;
   if (wN!=NULL && !wN.mk) wN.Mark();
   if (wV!=NULL && !wV.mk) wV.Mark();
   if (cL!=NULL && !cL.mk) cL.Mark();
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
void Iv::Mark()
{
   mk=true;
}
void Eng::Mark()
{
   mk=true;
   if (bO!=NULL && !bO.mk) bO.Mark();
   if (bH!=NULL && !bH.mk) bH.Mark();
   if (bL!=NULL && !bL.mk) bL.Mark();
   if (bC!=NULL && !bC.mk) bC.Mark();
   if (bT!=NULL && !bT.mk) bT.Mark();
   if (hT!=NULL && !hT.mk) hT.Mark();
   if (lT!=NULL && !lT.mk) lT.Mark();
   if (cl!=NULL && !cl.mk) cl.Mark();
   if (fl!=NULL && !fl.mk) fl.Mark();
   if (aHT!=NULL && !aHT.mk) aHT.Mark();
   if (aLT!=NULL && !aLT.mk) aLT.Mark();
   if (pvHP!=NULL && !pvHP.mk) pvHP.Mark();
   if (pvHB!=NULL && !pvHB.mk) pvHB.Mark();
   if (pvLP!=NULL && !pvLP.mk) pvLP.Mark();
   if (pvLB!=NULL && !pvLB.mk) pvLB.Mark();
   if (I!=NULL && !I.mk) I.Mark();
   if (N!=NULL && !N.mk) N.Mark();
   if (iq!=NULL && !iq.mk) iq.Mark();
}
void Ev::Mark()
{
   mk=true;
}
void Ag::Mark()
{
   mk=true;
}
void Cd::Mark()
{
   mk=true;
}
void Zn::Mark()
{
   mk=true;
}
void ZS::Mark()
{
   mk=true;
   if (dm!=NULL && !dm.mk) dm.Mark();
   if (sp!=NULL && !sp.mk) sp.Mark();
}
void Lg::Mark()
{
   mk=true;
   if (mH!=NULL && !mH.mk) mH.Mark();
   if (mL!=NULL && !mL.mk) mL.Mark();
}
void Rc::Mark()
{
   mk=true;
   if (zn!=NULL && !zn.mk) zn.Mark();
   if (spt!=NULL && !spt.mk) spt.Mark();
   if (gz!=NULL && !gz.mk) gz.Mark();
}
void Od::Mark()
{
   mk=true;
   if (rc!=NULL && !rc.mk) rc.Mark();
   if (zn!=NULL && !zn.mk) zn.Mark();
}
void Tr::Mark()
{
   mk=true;
}
void Of::Mark()
{
   mk=true;
   if (dH!=NULL && !dH.mk) dH.Mark();
   if (dL!=NULL && !dL.mk) dL.Mark();
   if (dV!=NULL && !dV.mk) dV.Mark();
   if (P!=NULL && !P.mk) P.Mark();
   if (fH!=NULL && !fH.mk) fH.Mark();
   if (fL!=NULL && !fL.mk) fL.Mark();
   if (fV!=NULL && !fV.mk) fV.Mark();
}
ArrD *Pick_ArrD(bool c, ArrD *a, ArrD *b) { if (c) return(a); return(b); }
Arr_Zn *Pick_Arr_Zn(bool c, Arr_Zn *a, Arr_Zn *b) { if (c) return(a); return(b); }
SLine *Pick_SLine(bool c, SLine *a, SLine *b) { if (c) return(a); return(b); }
SwingTracker *Pick_SwingTracker(bool c, SwingTracker *a, SwingTracker *b) { if (c) return(a); return(b); }
TLvl *Pick_TLvl(bool c, TLvl *a, TLvl *b) { if (c) return(a); return(b); }
Zn *Pick_Zn(bool c, Zn *a, Zn *b) { if (c) return(a); return(b); }
SwingTracker *New_SwingTracker_1(ArrD *p_wN, ArrD *p_wV, ArrD *p_cL)
{
   SwingTracker *o_=new SwingTracker;
   GcAdd(o_);
   o_.wN=p_wN;
   o_.wV=p_wV;
   o_.cL=p_cL;
   return(o_);
}
SwingTracker *New_SwingTracker_2()
{
   SwingTracker *o_=new SwingTracker;
   GcAdd(o_);
   return(o_);
}
Lg *New_Lg_1(ArrD *p_mH, ArrD *p_mL)
{
   Lg *o_=new Lg;
   GcAdd(o_);
   o_.mH=p_mH;
   o_.mL=p_mL;
   return(o_);
}
Of *New_Of_1(ArrD *p_dH, ArrD *p_dL, ArrD *p_dV, ArrD *p_P, ArrD *p_fH, ArrD *p_fL, ArrD *p_fV)
{
   Of *o_=new Of;
   GcAdd(o_);
   o_.dH=p_dH;
   o_.dL=p_dL;
   o_.dV=p_dV;
   o_.P=p_P;
   o_.fH=p_fH;
   o_.fL=p_fL;
   o_.fV=p_fV;
   return(o_);
}
SLine *New_SLine_1(double p_x1, double p_price, double p_sid, double p_born, double p_idmP, bool p_idmHit)
{
   SLine *o_=new SLine;
   GcAdd(o_);
   o_.x1=p_x1;
   o_.price=p_price;
   o_.sid=p_sid;
   o_.born=p_born;
   o_.idmP=p_idmP;
   o_.idmHit=p_idmHit;
   return(o_);
}
Iv *New_Iv_1(bool p_n, double p_d, double p_kind, bool p_sg, double p_p, double p_bt, double p_t, double p_sp, double p_sw, double p_key, double p_c)
{
   Iv *o_=new Iv;
   GcAdd(o_);
   o_.n=p_n;
   o_.d=p_d;
   o_.kind=p_kind;
   o_.sg=p_sg;
   o_.p=p_p;
   o_.bt=p_bt;
   o_.t=p_t;
   o_.sp=p_sp;
   o_.sw=p_sw;
   o_.key=p_key;
   o_.c=p_c;
   return(o_);
}
Ev *New_Ev_1(double p_k, double p_d, double p_kind, bool p_sg, double p_t, double p_sp, double p_st, double p_bp, double p_bt, bool p_wk)
{
   Ev *o_=new Ev;
   GcAdd(o_);
   o_.k=p_k;
   o_.d=p_d;
   o_.kind=p_kind;
   o_.sg=p_sg;
   o_.t=p_t;
   o_.sp=p_sp;
   o_.st=p_st;
   o_.bp=p_bp;
   o_.bt=p_bt;
   o_.wk=p_wk;
   return(o_);
}
Zn *New_Zn_1(double p_top, double p_bot, double p_mid, double p_d, double p_k, double p_t0, double p_te, bool p_ob, double p_uid, double p_ne, double p_fe)
{
   Zn *o_=new Zn;
   GcAdd(o_);
   o_.top=p_top;
   o_.bot=p_bot;
   o_.mid=p_mid;
   o_.d=p_d;
   o_.k=p_k;
   o_.t0=p_t0;
   o_.te=p_te;
   o_.ob=p_ob;
   o_.uid=p_uid;
   o_.ne=p_ne;
   o_.fe=p_fe;
   return(o_);
}
Rc *New_Rc_1(double p_src, Zn *p_zn, double p_zk, double p_d, double p_k1, double p_uid, double p_t, double p_sp, double p_leg, ArrB *p_spt, bool p_i1, Arr_Zn *p_gz, double p_tc)
{
   Rc *o_=new Rc;
   GcAdd(o_);
   o_.src=p_src;
   o_.zn=p_zn;
   o_.zk=p_zk;
   o_.d=p_d;
   o_.k1=p_k1;
   o_.uid=p_uid;
   o_.t=p_t;
   o_.sp=p_sp;
   o_.leg=p_leg;
   o_.spt=p_spt;
   o_.i1=p_i1;
   o_.gz=p_gz;
   o_.tc=p_tc;
   return(o_);
}
Rc *New_Rc_2(bool p_on, double p_src, Zn *p_zn, double p_zk, double p_d, double p_k1)
{
   Rc *o_=new Rc;
   GcAdd(o_);
   o_.on=p_on;
   o_.src=p_src;
   o_.zn=p_zn;
   o_.zk=p_zk;
   o_.d=p_d;
   o_.k1=p_k1;
   return(o_);
}
Cd *New_Cd_1(double p_o, double p_h, double p_l, double p_c, double p_ts, double p_te, double p_v)
{
   Cd *o_=new Cd;
   GcAdd(o_);
   o_.o=p_o;
   o_.h=p_h;
   o_.l=p_l;
   o_.c=p_c;
   o_.ts=p_ts;
   o_.te=p_te;
   o_.v=p_v;
   return(o_);
}
Eng *New_Eng_1(double p_k, ArrD *p_bO, ArrD *p_bH, ArrD *p_bL, ArrD *p_bC, ArrD *p_bT, SwingTracker *p_hT, SwingTracker *p_lT, bool p_iOn, SwingTracker *p_aHT, SwingTracker *p_aLT, ArrD *p_pvHP, ArrD *p_pvHB, ArrD *p_pvLP, ArrD *p_pvLB, Tier *p_I, Tier *p_N, Arr_Iv *p_iq)
{
   Eng *o_=new Eng;
   GcAdd(o_);
   o_.k=p_k;
   o_.bO=p_bO;
   o_.bH=p_bH;
   o_.bL=p_bL;
   o_.bC=p_bC;
   o_.bT=p_bT;
   o_.hT=p_hT;
   o_.lT=p_lT;
   o_.iOn=p_iOn;
   o_.aHT=p_aHT;
   o_.aLT=p_aLT;
   o_.pvHP=p_pvHP;
   o_.pvHB=p_pvHB;
   o_.pvLP=p_pvLP;
   o_.pvLB=p_pvLB;
   o_.I=p_I;
   o_.N=p_N;
   o_.iq=p_iq;
   return(o_);
}
Tier *New_Tier_1(TLvl *p_c, TLvl *p_f)
{
   Tier *o_=new Tier;
   GcAdd(o_);
   o_.c=p_c;
   o_.f=p_f;
   return(o_);
}
TLvl *New_TLvl_1()
{
   TLvl *o_=new TLvl;
   GcAdd(o_);
   return(o_);
}
Ag *New_Ag_1()
{
   Ag *o_=new Ag;
   GcAdd(o_);
   return(o_);
}
ZS *New_ZS_1(Arr_Zn *p_dm, Arr_Zn *p_sp)
{
   ZS *o_=new ZS;
   GcAdd(o_);
   o_.dm=p_dm;
   o_.sp=p_sp;
   return(o_);
}
Tr *New_Tr_1(string p_id, double p_d, double p_en, double p_sl, double p_tp, double p_tpP, double p_rk, double p_tk, double p_cls, double p_bar, double p_t0, string p_txt, bool p_m, bool p_p, double p_ts)
{
   Tr *o_=new Tr;
   GcAdd(o_);
   o_.id=p_id;
   o_.d=p_d;
   o_.en=p_en;
   o_.sl=p_sl;
   o_.tp=p_tp;
   o_.tpP=p_tpP;
   o_.rk=p_rk;
   o_.tk=p_tk;
   o_.cls=p_cls;
   o_.bar=p_bar;
   o_.t0=p_t0;
   o_.txt=p_txt;
   o_.m=p_m;
   o_.p=p_p;
   o_.ts=p_ts;
   return(o_);
}
Od *New_Od_1(string p_id, double p_kind, Rc *p_rc, Zn *p_zn, double p_part, double p_leg, double p_ty, double p_d, double p_en, double p_sl, double p_tp, bool p_fx, double p_cls, double p_tk, string p_txt, double p_ts)
{
   Od *o_=new Od;
   GcAdd(o_);
   o_.id=p_id;
   o_.kind=p_kind;
   o_.rc=p_rc;
   o_.zn=p_zn;
   o_.part=p_part;
   o_.leg=p_leg;
   o_.ty=p_ty;
   o_.d=p_d;
   o_.en=p_en;
   o_.sl=p_sl;
   o_.tp=p_tp;
   o_.fx=p_fx;
   o_.cls=p_cls;
   o_.tk=p_tk;
   o_.txt=p_txt;
   o_.ts=p_ts;
   return(o_);
}
Od *New_Od_2(string p_id, double p_kind, Rc *p_rc, Zn *p_zn, double p_part, double p_leg, double p_ty, double p_d, double p_en, double p_sl, double p_tp, bool p_fx, double p_cls, double p_tk, string p_txt)
{
   Od *o_=new Od;
   GcAdd(o_);
   o_.id=p_id;
   o_.kind=p_kind;
   o_.rc=p_rc;
   o_.zn=p_zn;
   o_.part=p_part;
   o_.leg=p_leg;
   o_.ty=p_ty;
   o_.d=p_d;
   o_.en=p_en;
   o_.sl=p_sl;
   o_.tp=p_tp;
   o_.fx=p_fx;
   o_.cls=p_cls;
   o_.tk=p_tk;
   o_.txt=p_txt;
   return(o_);
}
void GcRoots()
{
   if (g_TFN!=NULL && !g_TFN.mk) g_TFN.Mark();
   if (g_ALN!=NULL && !g_ALN.mk) g_ALN.Mark();
   if (g_TYN!=NULL && !g_TYN.mk) g_TYN.Mark();
   if (g_LVT!=NULL && !g_LVT.mk) g_LVT.Mark();
   if (g_ENT!=NULL && !g_ENT.mk) g_ENT.Mark();
   if (g_uO!=NULL && !g_uO.mk) g_uO.Mark();
   if (g_uH!=NULL && !g_uH.mk) g_uH.Mark();
   if (g_uL!=NULL && !g_uL.mk) g_uL.Mark();
   if (g_uC!=NULL && !g_uC.mk) g_uC.Mark();
   if (g_uE!=NULL && !g_uE.mk) g_uE.Mark();
   if (g_uV!=NULL && !g_uV.mk) g_uV.Mark();
   if (g_EN!=NULL && !g_EN.mk) g_EN.Mark();
   if (g_AG!=NULL && !g_AG.mk) g_AG.Mark();
   if (g_ZT!=NULL && !g_ZT.mk) g_ZT.Mark();
   if (g_LG!=NULL && !g_LG.mk) g_LG.Mark();
   if (g_RC!=NULL && !g_RC.mk) g_RC.Mark();
   if (g_EV!=NULL && !g_EV.mk) g_EV.Mark();
   if (g_MQ!=NULL && !g_MQ.mk) g_MQ.Mark();
   if (g_UID!=NULL && !g_UID.mk) g_UID.Mark();
   if (g_SPR!=NULL && !g_SPR.mk) g_SPR.Mark();
   if (g_OF!=NULL && !g_OF.mk) g_OF.Mark();
   if (g_TQ!=NULL && !g_TQ.mk) g_TQ.Mark();
   if (g_TQp!=NULL && !g_TQp.mk) g_TQp.Mark();
   if (g_cbT!=NULL && !g_cbT.mk) g_cbT.Mark();
   if (g_cbH!=NULL && !g_cbH.mk) g_cbH.Mark();
   if (g_cbL!=NULL && !g_cbL.mk) g_cbL.Mark();
   if (g_WO!=NULL && !g_WO.mk) g_WO.Mark();
   if (g_TRS!=NULL && !g_TRS.mk) g_TRS.Mark();
   if (g_CV!=NULL && !g_CV.mk) g_CV.Mark();
   if (g_WK!=NULL && !g_WK.mk) g_WK.Mark();
}

//+------------------------------------------------------------------+
//| MT5: hooks                                                       |
//+------------------------------------------------------------------+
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
   if (g_LG==NULL || g_LG.d==0.0) { Row("leg "+g_TFN.get(g_kG)+": none yet"); return; }
   Row("leg "+g_TFN.get(g_kG)+(g_LG.d>0.0 ? " up: " : " down: ")+TSf(g_LG.S,"mintick")+" -> "+TSf(g_LG.X,"mintick")+", line "+TSf(g_LG.ln,"mintick"));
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
   b_vol=(double)r.tick_volume;
}
// the smaller candles of the candle being worked on
void FeedLtf(string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c,ArrD *&e,ArrD *&v)
{
   o=NewArrD(0.0,0.0);
   h=NewArrD(0.0,0.0);
   l=NewArrD(0.0,0.0);
   c=NewArrD(0.0,0.0);
   e=NewArrD(0.0,0.0);
   v=NewArrD(0.0,0.0);
   int      s=TfSecs0(tf);
   MqlRates r[];
   int      n=CopyRates(g_sym,TfEnum(s),g_barSrv,g_barEnd-1,r);
   for (int i=0; i<n; i++)
   {
      if (r[i].time<g_barSrv || r[i].time>=g_barEnd) continue;
      o.push(r[i].open);
      h.push(r[i].high);
      l.push(r[i].low);
      c.push(r[i].close);
      e.push((double)SrvToUtc(r[i].time+s)*1000.0);
      v.push((double)r[i].tick_volume);
   }
   if (g_ltf0==0 && o.n>0) g_ltf0=(long)g_barSrv;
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
string f_tfS(double k)
{
   return(EQ(k,0.0) ? "1" : (EQ(k,1.0) ? "5" : (EQ(k,2.0) ? "15" : (EQ(k,3.0) ? "60" : (EQ(k,4.0) ? "240" : (EQ(k,5.0) ? "D" : "W"))))));
}
SwingTracker *f_swNew()
{
   return(New_SwingTracker_1(NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA)));
}
Of *f_ofNew()
{
   return(New_Of_1(NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(4000.0,0.0), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA)));
}
bool m_SwingTracker_upd(SwingTracker *t, double n, double o, double h, double l, double c, double sw)
{
   bool ok=false;
   bool pb=LT(c,o) && (!g_PB1 || GT(o - c,Mx(h - o,c - l)));
   if (GE(h,t.potential)) {
      t.potential=h;
      t.potentialBar=n;
      t.swept=false;
      t.count=pb ? 1.0 : 0.0;
      t.refLevel=g_pbR2 ? c : l;
   } else {
      if (LT(l,sw)) {
         t.swept=true;
      }
      if (pb && (EQ(t.count,0.0) || LT(c,t.refLevel))) {
         if (EQ(t.count,2.0) || (EQ(t.count,1.0) && t.swept)) {
            ok=true;
            t.cP=t.potential;
            t.cB=t.potentialBar;
            t.potential=h;
            t.potentialBar=n;
            t.swept=false;
            t.count=0.0;
         }
         t.count+=1.0;
         t.refLevel=g_pbR2 ? c : l;
      }
   }
   return(ok);
}
bool m_SwingTracker_sync(SwingTracker *t, Eng *e, double d, bool all)
{
   bool ok=false;
   double z=e.n - e.off;
   double i=(t.at + 1.0) - e.off;
   if (LE(i,z)) {
      ArrD *H=Pick_ArrD(EQ(d,1.0),e.bH,e.bL);
      ArrD *L=Pick_ArrD(EQ(d,1.0),e.bL,e.bH);
      double m=t.wN.size();
      double q=0.0;
      ok=true;
      while (LE(i,z)) {
         if ((ok && LT(i,z)) && !all) {
            ArrD *w=H.slice(i, z + 1.0);
            double x=EQ(d,1.0) ? w.vmax() : w.vmin();
            if (GE(x * d,t.potential)) {
               i+=w.lastindexof(x);
            }
         }
         while ((q < m) && LT(t.wN.get(q),i + e.off)) {
            q+=1.0;
         }
         ok=m_SwingTracker_upd(t, i + e.off, d * e.bO.get(i), d * H.get(i), d * L.get(i), d * e.bC.get(i), (q < m) ? t.wV.get(q) : t.sw);
         if (ok) {
            t.cL.push(t.cB);
            if (t.cL.size() > 300.0) {
               t.cL.shift();
            }
         }
         i+=1.0;
      }
      t.at=e.n;
      if (m > 0.0) {
         t.wN.clear();
         t.wV.clear();
      }
   }
   return(ok);
}
bool m_SwingTracker_setSw(SwingTracker *t, double n, double v)
{
   if (NQ(t.sw,v)) {
      if (LT(t.at,n)) {
         t.wN.push(n);
         t.wV.push(t.sw);
      }
      t.sw=v;
   }
   return(true);
}
double f_base(double n)
{
   return(LT(n,5150.0) ? 0.0 : (251.0 * (1.0 + TrI((n - 5150.0) / 251.0))));
}
void f_retExt(Eng *e, double fromBar, bool findHigh, bool inc, double &r0_, double &r1_)
{
   double en=inc ? e.n : (e.n - 1.0);
   double p=NA;
   double b=NA;
   if (GE(en,0.0)) {
      double st=Mx(f_base(e.n),Mn(fromBar + 1.0,en));
      ArrD *src=Pick_ArrD(findHigh,e.bH,e.bL);
      ArrD *w=src.slice(st - e.off, (en - e.off) + 1.0);
      p=findHigh ? w.vmax() : w.vmin();
      b=st + w.lastindexof(p);
   }
   r0_=p;
   r1_=b;
   return;
}
bool f_anti(Eng *e, double b, double d)
{
   bool ok=GE(b,f_base(e.n)) && LE(b,e.n);
   return(ok && LT((e.bC.get(b - e.off) - e.bO.get(b - e.off)) * d,0.0));
}
double f_srcB(Eng *e, double b, double d)
{
   return(f_anti(e, b, d) ? (b - 1.0) : b);
}
double f_bTm(Eng *e, double b)
{
   return(((IsNa(b) || LT(b,f_base(e.n))) || GT(b,e.n)) ? NA : e.bT.get(b - e.off));
}
void f_idm(Eng *e, double b, bool up, double &r0_, bool &r1_)
{
   ArrD *A=Pick_ArrD(up,e.bL,e.bH);
   double d=up ? 1.0 : -1.0;
   double p=NA;
   bool ih=false;
   double i=(b - 1.0) - e.off;
   while (IsNa(p) && GT(i,0.0)) {
      double v=A.get(i);
      if (GT((A.get(i - 1.0) - v) * d,0.0) && GT((A.get(i + 1.0) - v) * d,0.0)) {
         p=v;
      }
      i-=1.0;
   }
   if (!IsNa(p) && GE(e.n - b,399.0)) {
      double m=0.0;
      double w_9=b - e.off, e_7=(e.n - 1.0) - e.off, q_8=(w_9<=e_7 ? 1.0 : -1.0);
      for (double x=w_9; q_8>0.0 ? x<=e_7 : x>=e_7; x+=q_8) {
         if (GT((A.get(x - 1.0) - A.get(x)) * d,0.0) && GT((A.get(x + 1.0) - A.get(x)) * d,0.0)) {
            m+=1.0;
         }
      }
      if (m >= 200.0) {
         p=NA;
      }
   }
   if (!IsNa(p)) {
      double xp=NA;
      double xb=NA;
      f_retExt(e, Mn(b,e.n - 2.0), !up, true, xp, xb);
      ih=up ? LT(xp,p) : GT(xp,p);
   }
   r0_=p;
   r1_=ih;
   return;
}
SLine *f_sl(Eng *e, double p, double b, double sid)
{
   double ip=NA;
   bool ih=false;
   f_idm(e, b, EQ(Mod(sid,2.0),0.0), ip, ih);
   return(New_SLine_1(b, p, sid, e.n, ip, ih));
}
bool f_gate(Eng *e)
{
   SLine *c=e.cl;
   SLine *f=e.fl;
   double u=1e+18;
   double d=-(1e+18);
   if (!(c==NULL)) {
      u=c.price;
      if (!(c.idmHit) && !IsNa(c.idmP)) {
         d=c.idmP;
      }
      if (EQ(e.tr,1.0) && !IsNa(c.refP)) {
         d=Mx(d,c.refP);
      }
   }
   m_SwingTracker_setSw(e.lT, e.n, g_pbR3 ? -u : -(1e+18));
   m_SwingTracker_setSw(e.hT, e.n, (g_pbR3 && !(f==NULL)) ? f.price : -(1e+18));
   if (!(f==NULL)) {
      d=Mx(d,f.price);
      if (!(f.idmHit) && !IsNa(f.idmP)) {
         u=Mn(u,f.idmP);
      }
      if (EQ(e.tr,-1.0) && !IsNa(f.refP)) {
         u=Mn(u,f.refP);
      }
   }
   e.up=u;
   e.dn=d;
   return(true);
}
bool f_put(Eng *e)
{
   double j=e.n - e.off;
   e.o=e.bO.get(j);
   e.h=e.bH.get(j);
   e.l=e.bL.get(j);
   e.c=e.bC.get(j);
   e.t=e.bT.get(j);
   e.ch=true;
   return(true);
}
bool f_mAdopt(Eng *e, SwingTracker *t, double d)
{
   double p=t.cP * d;
   SLine *s=Pick_SLine(EQ(d,1.0),e.cl,e.fl);
   if (EQ(d,1.0)) {
      e.swH=p;
      e.swHt=e.t;
   } else {
      e.swL=p;
      e.swLt=e.t;
   }
   bool ok=s==NULL;
   if (EQ(e.tr,0.0)) {
      ok=(EQ(d,1.0) ? GE(p,Mx(e.hi,e.h)) : LE(p,Mn(e.lo,e.l))) && ((s==NULL) || (IsNa(s.swpP) && NQ(p,s.price)));
   }
   if (ok) {
      SLine *r=f_sl(e, p, t.cB, (EQ(e.tr,-d) ? 2.0 : 0.0) + (EQ(d,1.0) ? 0.0 : 1.0));
      if (EQ(d,1.0)) {
         e.cl=r;
      } else {
         e.fl=r;
      }
      f_gate(e);
   }
   return(true);
}
double f_mSide(Eng *e, double d, double upC)
{
   SLine *s=Pick_SLine(EQ(d,1.0),e.cl,e.fl);
   double ek=0.0;
   if (GT(e.n,s.born)) {
      bool cho=EQ(e.tr,-d);
      bool cb=GT((e.c - s.price) * d,0.0);
      bool ok=cb && (((cho || !g_altMode) || s.idmHit) || IsNa(s.idmP));
      if (((ok && !IsNa(upC)) && LE((upC - s.price) * d,0.0)) && (cho ? g_iChkC : g_iChkB)) {
         if (g_iWeak && EQ(e.k,g_kG)) {
            e.wkN=true;
         } else {
            ok=false;
            cb=false;
         }
      }
      if (ok) {
         ek=cho ? (s.sg ? 3.0 : 2.0) : 1.0;
         double rp=NA;
         double rb=NA;
         f_retExt(e, f_srcB(e, s.x1, d), EQ(d,-1.0), true, rp, rb);
         SLine *o=f_sl(e, rp, rb, EQ(d,1.0) ? 3.0 : 2.0);
         o.sg=!cho && s.idmHit;
         e.tr=d;
         e.cl=Pick_SLine(EQ(d,1.0),NULL,o);
         e.fl=Pick_SLine(EQ(d,1.0),o,NULL);
      } else {
         double ex=EQ(d,1.0) ? e.h : e.l;
         if (GT((ex - s.price) * d,0.0)) {
            if (IsNa(s.swpP) || GT((ex - s.swpP) * d,0.0)) {
               s.swpP=ex;
               s.swpB=e.n;
               s.swpT=false;
            }
            if (((g_altMode && !(s.idmHit)) && !IsNa(s.idmP)) && cb) {
               s=f_sl(e, s.swpP, s.swpB, s.sid);
            }
         }
         if (!IsNa(s.swpP) && IsNa(s.refP)) {
            double rfp=NA;
            double rfb=NA;
            f_retExt(e, s.x1, EQ(d,-1.0), false, rfp, rfb);
            s.refP=rfp;
         }
         if ((EQ(e.tr,d) && !IsNa(s.swpP)) && (EQ(d,1.0) ? LT(e.l,s.refP) : GT(e.h,s.refP))) {
            if (EQ(s.swpB,e.n)) {
               s.swpT=true;
            }
            bool mv=!(s.swpT);
            if (s.swpT) {
               SwingTracker *t=Pick_SwingTracker(EQ(d,1.0),e.hT,e.lT);
               m_SwingTracker_sync(t, e, d, NQ(s.swpB,e.n));
               mv=t.cL.includes(s.swpB);
            }
            if (mv) {
               s=f_sl(e, s.swpP, s.x1, s.sid);
            }
         }
         if (EQ(d,1.0)) {
            e.cl=s;
         } else {
            e.fl=s;
         }
      }
   }
   return(ek);
}
bool m_TLvl_lvSet(TLvl *l, Eng *e, double p, double b, bool up)
{
   double ip=NA;
   bool ih=false;
   f_idm(e, b, up, ip, ih);
   l.p=p;
   l.b=b;
   l.born=e.n;
   l.swp=NA;
   l.swpB=NA;
   l.ref=NA;
   l.idmP=ip;
   l.idmHit=ih;
   l.sg=false;
   return(true);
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
   l.sg=false;
   return(true);
}
bool m_SwingTracker_rearm(SwingTracker *t, Eng *e, double d, double p, double b)
{
   bool pb=f_anti(e, b, d);
   t.potential=p * d;
   t.potentialBar=b;
   t.count=pb ? 1.0 : 0.0;
   t.refLevel=!pb ? NA : (EQ(d,1.0) ? e.bL.get(b - e.off) : -(e.bH.get(b - e.off)));
   t.swept=false;
   return(true);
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
bool f_alt(Eng *e)
{
   e.nPh=NA;
   e.nPhB=NA;
   e.nPl=NA;
   e.nPlB=NA;
   if (e.huH) {
      if (m_SwingTracker_upd(e.aHT, e.n, e.o, e.h, e.l, e.c, g_pbR3 ? e.I.f.p : NA)) {
         e.nPh=e.aHT.cP;
         e.nPhB=e.aHT.cB;
      }
   }
   if (e.huL) {
      if (m_SwingTracker_upd(e.aLT, e.n, -(e.o), -(e.l), -(e.h), -(e.c), g_pbR3 ? -(e.I.c.p) : NA)) {
         e.nPl=-(e.aLT.cP);
         e.nPlB=e.aLT.cB;
      }
   }
   if (!IsNa(e.nPh)) {
      e.huH=false;
      e.huL=true;
      e.laH=e.nPh;
      double rl=NA;
      double rb=NA;
      f_retExt(e, e.nPhB, false, false, rl, rb);
      bool nw=IsNa(rl) || LE(e.l,rl);
      m_SwingTracker_rearm(e.aLT, e, -1.0, nw ? e.l : rl, nw ? e.n : rb);
   }
   if (!IsNa(e.nPl)) {
      e.huL=false;
      e.huH=true;
      e.laL=e.nPl;
      double rh=NA;
      double rc=NA;
      f_retExt(e, e.nPlB, true, false, rh, rc);
      bool nh=IsNa(rh) || GE(e.h,rh);
      m_SwingTracker_rearm(e.aHT, e, 1.0, nh ? e.h : rh, nh ? e.n : rc);
   }
   if ((!(e.huH) && !IsNa(e.laH)) && GE(e.h,e.laH)) {
      e.huH=true;
      e.huL=false;
      m_SwingTracker_rearm(e.aHT, e, 1.0, e.h, e.n);
   } else if ((!(e.huL) && !IsNa(e.laL)) && LE(e.l,e.laL)) {
      e.huL=true;
      e.huH=false;
      m_SwingTracker_rearm(e.aLT, e, -1.0, e.l, e.n);
   }
   if (!IsNa(e.nPh)) {
      f_pq(e.pvHP, e.pvHB, e.nPh, e.nPhB, 300.0);
   }
   if (!IsNa(e.nPl)) {
      f_pq(e.pvLP, e.pvLB, e.nPl, e.nPlB, 300.0);
   }
   return(true);
}
bool f_tSeed(Eng *e, Tier *t, double d)
{
   TLvl *l=Pick_TLvl(EQ(d,1.0),t.c,t.f);
   ArrD *ab=Pick_ArrD(EQ(d,1.0),e.pvHB,e.pvLB);
   ArrD *ap=Pick_ArrD(EQ(d,1.0),e.pvHP,e.pvLP);
   if (IsNa(l.p)) {
      for (int j_10=0; j_10<ab.n; j_10++) {
         double j=j_10;
         double b=ab.at(j_10);
         if (GT(b,t.anc) && LT((e.c - ap.get(j)) * d,0.0)) {
            m_TLvl_lvSet(l, e, ap.get(j), b, EQ(d,1.0));
            break;
         }
      }
   }
   return(true);
}
bool f_tAdopt(Eng *e, Tier *t, double d)
{
   TLvl *l=Pick_TLvl(EQ(d,1.0),t.c,t.f);
   double p=EQ(d,1.0) ? e.nPh : e.nPl;
   double b=EQ(d,1.0) ? e.nPhB : e.nPlB;
   if (((!IsNa(p) && GT(b,t.anc)) && LT((e.c - p) * d,0.0)) && IsNa(l.p)) {
      m_TLvl_lvSet(l, e, p, b, EQ(d,1.0));
   }
   return(true);
}
bool f_tBrk(Eng *e, Tier *t, double d, bool inn)
{
   TLvl *l=Pick_TLvl(EQ(d,1.0),t.c,t.f);
   TLvl *o=Pick_TLvl(EQ(d,1.0),t.f,t.c);
   double x=EQ(d,1.0) ? e.h : e.l;
   double y=EQ(d,1.0) ? e.l : e.h;
   if (!IsNa(l.p) && GT(e.n,l.born)) {
      if (GT((e.c - l.p) * d,0.0) && (((NQ(t.tr,d) || !g_altMode) || l.idmHit) || IsNa(l.idmP))) {
         bool cho=NQ(t.tr,d);
         double rp=NA;
         double rb=NA;
         f_retExt(e, f_srcB(e, l.b, d), EQ(d,-1.0), true, rp, rb);
         Iv *v=New_Iv_1(inn, d, cho ? 4.0 : 3.0, cho && l.sg, l.p, f_bTm(e, l.b), e.t, rp, f_bTm(e, rb), e.key, e.c);
         if (!inn && g_iMode) {
            e.iq.push(v);
         }
         if ((g_full && EQ(e.k,g_kG)) && (inn ? g_dInn : g_dInt)) {
            g_MQ.push(v);
         }
         if (!IsNa(rp)) {
            m_TLvl_lvSet(o, e, rp, rb, EQ(d,-1.0));
            o.sg=!cho && l.idmHit;
         }
         t.tr=d;
         t.ev=true;
         m_TLvl_lvClr(l);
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
               l.swpB=e.n;
               l.swpT=false;
            }
            if ((((g_altMode && !(l.idmHit)) && !IsNa(l.idmP)) && GT((e.c - l.p) * d,0.0)) && !IsNa(l.swp)) {
               m_TLvl_lvSet(l, e, l.swp, l.swpB, EQ(d,1.0));
               l.swpT=false;
            }
         }
         if ((((!IsNa(l.swpB) && EQ(l.swpB,e.n)) && EQ(t.tr,d)) && !IsNa(l.ref)) && LT((y - l.ref) * d,0.0)) {
            l.swpT=true;
         }
         if ((((EQ(t.tr,d) && !IsNa(l.swp)) && !IsNa(l.ref)) && LT((y - l.ref) * d,0.0)) && (!(l.swpT) || Pick_ArrD(EQ(d,1.0),e.pvHB,e.pvLB).includes(l.swpB))) {
            m_TLvl_lvSet(l, e, l.swp, l.b, EQ(d,1.0));
         }
      }
   }
   return(true);
}
bool f_tier(Eng *e, Tier *t, bool rst, double anc, bool inn)
{
   t.ev=false;
   if (rst) {
      t.tr=0.0;
      t.anc=NA;
      m_TLvl_lvClr(t.c);
      m_TLvl_lvClr(t.f);
   }
   if (IsNa(t.anc) && !IsNa(anc)) {
      t.anc=anc;
      f_tSeed(e, t, 1.0);
      f_tSeed(e, t, -1.0);
   }
   if (!rst && !IsNa(t.anc)) {
      f_tAdopt(e, t, 1.0);
      f_tAdopt(e, t, -1.0);
      TLvl *c=t.c;
      TLvl *f=t.f;
      if (((!IsNa(c.p) && !(c.idmHit)) && !IsNa(c.idmP)) && LT(e.l,c.idmP)) {
         c.idmHit=true;
      }
      if (((!IsNa(f.p) && !(f.idmHit)) && !IsNa(f.idmP)) && GT(e.h,f.idmP)) {
         f.idmHit=true;
      }
      f_tBrk(e, t, 1.0, inn);
      f_tBrk(e, t, -1.0, inn);
   }
   bool ev=rst || t.ev;
   t.hi=(ev || IsNa(t.hi)) ? e.h : Mx(t.hi,e.h);
   t.lo=(ev || IsNa(t.lo)) ? e.l : Mn(t.lo,e.l);
   return(true);
}
double f_liq(Eng *e, double d, double sb, double xb, double bs)
{
   double lq=NA;
   double j0=Mx(sb + 1.0,bs + 1.0) - e.off;
   double jx=xb - e.off;
   if (LE(xb,e.n) && GE(jx - 1.0,j0)) {
      ArrD *H=Pick_ArrD(EQ(d,-1.0),e.bH,e.bL);
      ArrD *W=Pick_ArrD(EQ(d,-1.0),e.bL,e.bH);
      double run=W.get(jx);
      double w_13=jx - 1.0, e_11=j0, q_12=(w_13<=e_11 ? 1.0 : -1.0);
      for (double j=w_13; q_12>0.0 ? j<=e_11 : j>=e_11; j+=q_12) {
         double hj=H.get(j);
         double wj=W.get(j);
         if (IsNa(lq) || GT((hj - lq) * d,0.0)) {
            if ((LT((hj - H.get(j - 1.0)) * d,0.0) && LT((hj - H.get(j + 1.0)) * d,0.0)) || (LT((e.bC.get(j) - e.bO.get(j)) * d,0.0) && GT((run - wj) * d,0.0))) {
               lq=hj;
            }
         }
         if (GT((wj - run) * d,0.0)) {
            run=wj;
         }
      }
   }
   return(lq);
}
bool f_lqUpd()
{
   if (g_LG.lqN) {
      g_LG.lqN=false;
      g_LG.lq=f_liq(g_EN.get(g_kG), g_LG.d, g_LG.SB, g_LG.XB, g_LG.lqB);
   }
   return(true);
}
bool f_brk(Eng *e, double upC)
{
   e.wkN=false;
   SLine *c=e.cl;
   SLine *f=e.fl;
   double d=1.0;
   double r=0.0;
   if (!(c==NULL) && (GT(e.h,c.price) || !IsNa(c.swpP))) {
      r=f_mSide(e, 1.0, upC);
   }
   if ((EQ(r,0.0) && !(f==NULL)) && (LT(e.l,f.price) || !IsNa(f.swpP))) {
      r=f_mSide(e, -1.0, upC);
      d=-1.0;
   }
   if (GT(r,0.0)) {
      e.hi=e.h;
      e.lo=e.l;
      e.hiB=e.n;
      e.loB=e.n;
      e.ev+=1.0;
      e.wk=e.wkN;
      e.lastE=Mn(r,2.0);
      e.lastD=d;
      e.lastS=EQ(r,3.0);
      if (g_full) {
         SLine *sw=Pick_SLine(d == 1.0,e.fl,e.cl);
         SLine *br=Pick_SLine(d == 1.0,c,f);
         g_EV.push(New_Ev_1(e.k, d, e.lastE, EQ(r,3.0), e.t, sw.price, f_bTm(e, sw.x1), br.price, f_bTm(e, br.x1), e.wkN));
      }
   } else {
      if (GT(e.h,e.hi)) {
         e.hi=e.h;
         e.hiB=e.n;
      }
      if (LT(e.l,e.lo)) {
         e.lo=e.l;
         e.loB=e.n;
      }
   }
   if (e.iOn) {
      SLine *an=Pick_SLine(EQ(e.tr,1.0),e.cl,e.fl);
      f_tier(e, e.I, GT(r,0.0), (EQ(e.tr,0.0) || (an==NULL)) ? NA : an.x1, false);
      f_tier(e, e.N, GT(r,0.0) || e.I.ev, EQ(e.I.tr,1.0) ? e.I.c.b : (EQ(e.I.tr,-1.0) ? e.I.f.b : NA), true);
   }
   return(f_gate(e));
}
bool m_Eng_step(Eng *e, double key, double upC)
{
   e.n+=1.0;
   bool w=g_iTrOn || EQ(e.tr,0.0);
   bool a=false;
   bool b=false;
   if (w || (e.cl==NULL)) {
      a=m_SwingTracker_sync(e.hT, e, 1.0, g_iTrOn);
   }
   if (w || (e.fl==NULL)) {
      b=m_SwingTracker_sync(e.lT, e, -1.0, g_iTrOn);
   }
   if (a || b) {
      f_put(e);
      if (a) {
         f_mAdopt(e, e.hT, 1.0);
      }
      if (b) {
         f_mAdopt(e, e.lT, -1.0);
      }
   }
   double h=e.bH.get(e.n - e.off);
   double l=e.bL.get(e.n - e.off);
   if ((GT(h,e.up) || LT(l,e.dn)) || e.iOn) {
      f_put(e);
      SLine *s=e.cl;
      SLine *f=e.fl;
      if ((!(s==NULL) && !(s.idmHit)) && LT(l,s.idmP)) {
         s.idmHit=true;
      }
      if ((!(f==NULL) && !(f.idmHit)) && GT(h,f.idmP)) {
         f.idmHit=true;
      }
      if (e.iOn) {
         f_alt(e);
      }
      bool wt=false;
      if ((IsNa(upC) && LT(e.k,7.0)) && !IsNa(key)) {
         if (((!(s==NULL) && GT(e.n,s.born)) && GT(e.c,s.price)) && (((EQ(e.tr,-1.0) || !g_altMode) || s.idmHit) || IsNa(s.idmP))) {
            wt=EQ(e.tr,-1.0) ? g_iChkC : g_iChkB;
         } else if (((!(f==NULL) && GT(e.n,f.born)) && LT(e.c,f.price)) && (((EQ(e.tr,1.0) || !g_altMode) || f.idmHit) || IsNa(f.idmP))) {
            wt=EQ(e.tr,1.0) ? g_iChkC : g_iChkB;
         }
      }
      if (wt) {
         e.pend=true;
         e.pKey=key;
         e.pC=e.c;
      } else {
         f_brk(e, upC);
      }
   } else {
      if (GT(h,e.hi)) {
         e.hi=h;
         e.hiB=e.n;
         e.ch=true;
      }
      if (LT(l,e.lo)) {
         e.lo=l;
         e.loB=e.n;
         e.ch=true;
      }
   }
   return(true);
}
bool f_iChk(Eng *e, double key, double upC, bool old)
{
   double i=0.0;
   while (i < e.iq.size()) {
      Iv *v=e.iq.get(i);
      bool chk=((EQ(v.kind,4.0) ? g_iChkC : g_iChkB) && LT(e.k,7.0)) && !IsNa(v.key);
      bool hit=chk && (old ? (IsNa(key) || NQ(v.key,key)) : (!IsNa(upC) && EQ(v.key,key)));
      bool keep=chk && !hit;
      if (keep) {
         i+=1.0;
      }
      if (!keep) {
         if ((((!hit || old) || GT((upC - v.p) * v.d,0.0)) && EQ(e.I.tr,v.d)) && g_full) {
            g_EV.push(New_Ev_1(e.k, v.d, v.kind, v.sg, v.t, v.sp, v.sw, v.p, v.bt, false));
         }
         e.iq.remove(i);
      }
   }
   return(true);
}
bool f_resolve(Eng *e, double upC)
{
   e.ch=true;
   f_brk(e, upC);
   double m=e.q;
   e.q=0.0;
   e.pend=false;
   if (GT(m,0.0)) {
      double w_16=1.0, e_14=m, q_15=(w_16<=e_14 ? 1.0 : -1.0);
      for (double i=w_16; q_15>0.0 ? i<=e_14 : i>=e_14; i+=q_15) {
         m_Eng_step(e, NA, upC);
      }
   }
   return(true);
}
Arr_Zn *f_zl(double p, double d)
{
   ZS *s=g_ZT.get(p);
   return(Pick_Arr_Zn(EQ(d,1.0),s.dm,s.sp));
}
bool f_obT(Zn *z)
{
   if (!(z.ot)) {
      Eng *g=g_EN.get(g_kG);
      double a=(z.og + 1.0) - g.off;
      double b=g.bH.size();
      if (LT(a,b)) {
         z.ot=EQ(z.d,1.0) ? LE(g.bL.slice(a, b).vmin(),z.mid) : GE(g.bH.slice(a, b).vmax(),z.mid);
         z.og=(b - 1.0) + g.off;
      }
   }
   double x=EQ(z.d,-1.0) ? g_LG.cH : g_LG.cL;
   return(z.ot || (!IsNa(x) && LE((x - z.mid) * z.d,0.0)));
}
double f_zDie(Arr_Zn *L, double d, double c)
{
   double g=-(1e+18);
   double i=L.size() - 1.0;
   while (i >= 0.0) {
      Zn *z=L.get(i);
      if (LT((c - z.fe) * d,0.0)) {
         z.dead=true;
         L.remove(i);
      } else {
         g=Mx(g,z.fe * d);
      }
      i-=1.0;
   }
   return(g * d);
}
Zn *f_zNew(Eng *e, double i, double d, double t0, double id)
{
   ArrD *A=Pick_ArrD(EQ(d,1.0),e.bL,e.bH);
   ArrD *B=Pick_ArrD(EQ(d,1.0),e.bH,e.bL);
   double x=A.get(i);
   double y=A.get(i - 2.0);
   double mid=B.get(i - 2.0);
   bool ob=(LT(i,3.0) || LE((A.get(i - 1.0) - B.get(i - 3.0)) * d,0.0)) || LT((e.bC.get(i - 2.0) - e.bO.get(i - 2.0)) * d,0.0);
   return(New_Zn_1(EQ(d,1.0) ? x : y, EQ(d,1.0) ? y : x, mid, d, e.k, t0, e.bT.get(i), ob, id, g_iFvg ? x : mid, (g_iOb && ob) ? y : mid));
}
bool f_zStep(Eng *e, double j, double ts)
{
   ZS *s=g_ZT.get(e.k);
   double c=e.bC.get(j);
   if (LT(c,s.gD)) {
      s.gD=f_zDie(s.dm, 1.0, c);
   }
   if (GT(c,s.gS)) {
      s.gS=f_zDie(s.sp, -1.0, c);
   }
   if (GT(j,1.0)) {
      double d=GT(e.bL.get(j),e.bH.get(j - 2.0)) ? 1.0 : (LT(e.bH.get(j),e.bL.get(j - 2.0)) ? -1.0 : 0.0);
      if (d != 0.0) {
         g_UID.set(0.0, g_UID.get(0.0) + 1.0);
         Zn *z=f_zNew(e, j, d, s.t2, g_UID.get(0.0));
         Eng *g=g_EN.get(g_kG);
         z.og=(g.bH.size() - 1.0) + g.off;
         Arr_Zn *L=Pick_Arr_Zn(d == 1.0,s.dm,s.sp);
         L.push(z);
         if (GT(L.size(),g_iZCap)) {
            L.shift();
         }
         if (d == 1.0) {
            s.gD=Mx(s.gD,z.fe);
         } else {
            s.gS=Mn(s.gS,z.fe);
         }
      }
   }
   s.t2=s.t1;
   s.t1=ts;
   return(true);
}
void f_legv(Eng *e, double d, bool in1, double &r0_, double &r1_, double &r2_, double &r3_, bool &r4_)
{
   SLine *cs=Pick_SLine(EQ(d,1.0),e.fl,e.cl);
   SLine *bs=Pick_SLine(EQ(d,1.0),e.cl,e.fl);
   double hh=in1 ? e.I.hi : e.hi;
   double ll=in1 ? e.I.lo : e.lo;
   double cp=in1 ? (EQ(d,1.0) ? e.I.f.p : e.I.c.p) : ((cs==NULL) ? NA : cs.price);
   double bp=in1 ? (EQ(d,1.0) ? e.I.c.p : e.I.f.p) : ((bs==NULL) ? NA : bs.price);
   double X=EQ(d,1.0) ? hh : ll;
   double S=IsNa(cp) ? (EQ(d,1.0) ? ll : hh) : cp;
   r0_=S;
   r1_=X;
   r2_=X - (((X - S) * g_iPct) / 100.0);
   r3_=IsNa(bp) ? X : bp;
   r4_=!IsNa(bp);
   return;
}
double f_tr1(Rc *r)
{
   return(r.i1 ? g_EN.get(r.k1).I.tr : g_EN.get(r.k1).tr);
}
bool m_Rc_rOff(Rc *r)
{
   r.on=false;
   if (EQ(r.src,2.0)) {
      if (EQ(r.leg,g_LG.uid)) {
         g_LG.lnA=false;
      }
   } else if (EQ(r.src,0.0)) {
      r.zn.fA=false;
   } else {
      r.zn.oA=false;
   }
   return(true);
}
bool f_lbl(string tx, double d)
{
   if (g_dLbl) {
      if (0.0 > (g_dStudy ? 120.0 : 200.0)) {
      }
   }
   return(true);
}
bool f_half()
{
   {
      g_LG.hY=g_LG.ln;
   }
   return(true);
}
bool f_lgUpd()
{
   Eng *e=g_EN.get(g_kG);
   double d=e.tr;
   if (NQ(d,g_LG.d) || NQ(e.ev,g_LG.ev)) {
      g_UID.set(0.0, g_UID.get(0.0) + 1.0);
      g_LG.uid=g_UID.get(0.0);
      g_LG.d=d;
      g_LG.ev=e.ev;
      g_LG.rSt=NA;
      g_LG.rTx="";
      g_LG.rx=NA;
      g_LG.runX=NA;
      g_LG.lq=NA;
      g_LG.lqS=NA;
      g_LG.lqX=NA;
      g_LG.lqN=false;
      g_LG.lnU=false;
      g_LG.lnA=false;
      g_LG.g0U=false;
      g_LG.g0S=false;
      g_LG.wk=e.wk;
      g_LG.wU=false;
      for (int j_20=0; j_20<g_RC.n; j_20++) {
         Rc *r=g_RC.at(j_20);
         if (r.on) {
            m_Rc_rOff(r);
         }
      }
   }
   if (NQ(d,0.0)) {
      SLine *cs=Pick_SLine(EQ(d,1.0),e.fl,e.cl);
      double S=NA;
      double X=NA;
      double ln=NA;
      double T=NA;
      bool Tf=false;
      f_legv(e, d, false, S, X, ln, T, Tf);
      g_LG.S=S;
      g_LG.X=X;
      g_LG.ln=ln;
      g_LG.T=T;
      g_LG.Tf=Tf;
      g_LG.SB=(cs==NULL) ? (EQ(d,1.0) ? e.loB : e.hiB) : cs.x1;
      g_LG.XB=EQ(d,1.0) ? e.hiB : e.loB;
      if (IsNa(g_LG.runX) || GT((X - g_LG.runX) * d,0.0)) {
         g_LG.runX=X;
         g_LG.tX=f_bTm(e, g_LG.XB);
      }
      if (((g_kG == 0.0) && Tf) && IsNa(g_LG.rSt)) {
         g_LG.rSt=f_bTm(e, e.n);
         g_LG.rTx="1m swing confirmed (3-candle pullback)";
      }
      if ((IsNa(g_LG.lqS) || NQ(g_LG.SB,g_LG.lqS)) || NQ(g_LG.XB,g_LG.lqX)) {
         g_LG.lqS=g_LG.SB;
         g_LG.lqX=g_LG.XB;
         g_LG.lqN=true;
         g_LG.lqB=f_base(e.n);
      }
   }
   return(true);
}
bool f_inLeg(Zn *z, double lo, double hi)
{
   return(((g_iFvg || (g_iOb && z.ob)) && GE(Mx(z.ne,z.fe),lo)) && LE(Mn(z.ne,z.fe),hi));
}
bool f_zHit(double p, double d, double lo, double hi, double sp, double st)
{
   Eng *e=g_EN.get(p);
   ArrD *A=Pick_ArrD(EQ(d,1.0),e.bL,e.bH);
   ArrD *B=Pick_ArrD(EQ(d,1.0),e.bH,e.bL);
   double z=(e.n + e.q) - e.off;
   double i=z;
   double x=1e+18 * d;
   double m=0.0;
   double v=0.0;
   bool ok=false;
   while (GT(i,1.0) && LT(v,g_iZCap)) {
      if (GT((A.get(i) - B.get(i - 2.0)) * d,0.0)) {
         Zn *y=f_zNew(e, i, d, NA, NA);
         if (GE((x - y.fe) * d,0.0)) {
            v+=1.0;
            if ((LT(y.te,st) && LE((sp - y.ne) * d,0.0)) && f_inLeg(y, lo, hi)) {
               v=g_iZCap;
               ok=true;
               if (GE(m,g_iZCap)) {
                  ArrD *F=NewArrD(0,NA);
                  double w_23=i + 1.0, e_21=z, q_22=(w_23<=e_21 ? 1.0 : -1.0);
                  for (double j=w_23; q_22>0.0 ? j<=e_21 : j>=e_21; j+=q_22) {
                     double c=e.bC.get(j);
                     if (F.size() > 0.0) {
                        double w_26=F.size() - 1.0, e_24=0.0, q_25=(w_26<=e_24 ? 1.0 : -1.0);
                        for (double u=w_26; q_25>0.0 ? u<=e_24 : u>=e_24; u+=q_25) {
                           if (LT((c - F.get(u)) * d,0.0)) {
                              F.remove(u);
                           }
                        }
                     }
                     if (GT((A.get(j) - B.get(j - 2.0)) * d,0.0)) {
                        Zn *w=f_zNew(e, j, d, NA, NA);
                        F.push(w.fe);
                        if (GE(F.size(),g_iZCap)) {
                           ok=false;
                           break;
                        }
                     }
                  }
               }
            }
         }
         m+=1.0;
      }
      if (LT((e.bC.get(i) - x) * d,0.0)) {
         x=e.bC.get(i);
      }
      i-=1.0;
   }
   return(ok);
}
bool f_reached()
{
   double d=g_LG.d;
   bool rch=false;
   if (!IsNa(g_LG.rx)) {
      rch=LE((g_LG.rx - g_LG.ln) * d,0.0);
      double lo=Mn(g_LG.ln,g_LG.S);
      double hi=Mx(g_LG.ln,g_LG.S);
      double w_29=g_kG, e_27=7.0, q_28=(w_29<=e_27 ? 1.0 : -1.0);
      for (double p=w_29; q_28>0.0 ? p<=e_27 : p>=e_27; p+=q_28) {
         Arr_Zn *a_30=f_zl(p, d);
         for (int j_31=0; j_31<a_30.n; j_31++) {
            Zn *z=a_30.at(j_31);
            if ((!rch && f_inLeg(z, lo, hi)) && LE((g_LG.rx - z.ne) * d,0.0)) {
               rch=true;
            }
         }
      }
   }
   return(rch);
}
string f_rTx(Rc *r)
{
   if (NQ(r.tx2,r.k2)) {
      r.tx2=r.k2;
      r.tx=(((((EQ(r.src,2.0) ? (g_TFN.get(g_kG) + " 50% line") : (g_TFN.get(r.zk) + (EQ(r.src,1.0) ? " OB" : " FVG"))) + " -> ") + g_TFN.get(r.k1)) + (r.i1 ? " internal" : "")) + (GE(r.k2,0.0) ? (" / " + g_TFN.get(r.k2)) : "")) + " CHOCH";
   }
   return(r.tx);
}
string f_px(double v)
{
   return(TSf(v,"mintick"));
}
bool f_sigBox(Rc *r)
{
   if (g_dSig) {
      double cap=410.0 - g_dRemN;
      double mx=EQ(g_dSigN,0.0) ? cap : Mn(g_dSigN,cap);
      bool hiPart=EQ(r.src,2.0) ? false : (EQ(r.src,1.0) == EQ(r.zn.d,-1.0));
      double bTop=EQ(r.src,2.0) ? g_LG.ln : (hiPart ? r.zn.top : r.zn.mid);
      double bBot=EQ(r.src,2.0) ? g_LG.ln : (hiPart ? r.zn.mid : r.zn.bot);
      string pz=EQ(r.src,2.0) ? ((g_TFN.get(g_kG) + " 50% line ") + f_px(g_LG.ln)) : ((((g_TFN.get(r.zk) + (EQ(r.src,1.0) ? " order block " : " FVG ")) + f_px(bBot)) + " - ") + f_px(bTop));
      r.bt=(((((((("POI " + pz) + (GT(r.zk,g_kG) ? " (higher TF)" : "")) + " | leg ") + g_TFN.get(g_kG)) + " ") + (EQ(r.d,1.0) ? "up" : "down")) + " | reaction ") + g_TFN.get(r.k1)) + " CHOCH";
      g_SPR.push(r);
      while (GT(g_SPR.size(),mx)) {
         g_SPR.shift();
      }
   }
   return(true);
}
double f_part(Zn *z, double d, double sp, bool lqT)
{
   bool hasO=g_iOb && z.ob;
   bool rO=hasO && LE((sp - z.mid) * d,0.0);
   double part=rO ? ((z.oU || z.oA) ? -1.0 : 1.0) : (((((g_iFvg && LE((sp - z.ne) * d,0.0)) && !(z.fU)) && !(z.fA)) && !(hasO && f_obT(z))) ? 0.0 : -1.0);
   bool okB=!g_iSwB || LT((sp - z.fe) * d,0.0);
   bool okA=!g_iLqA || (lqT && GE((g_LG.lq - ((part == 1.0) ? z.mid : z.ne)) * d,0.0));
   return((okB && okA) ? part : -1.0);
}
bool f_ovl(Zn *a, Zn *b)
{
   double a1=a.ne;
   double a2=a.fe;
   double b1=b.ne;
   double b2=b.fe;
   return(GE(Mn(Mx(a1,a2),Mx(b1,b2)) - Mx(Mn(a1,a2),Mn(b1,b2)),(0.5 * Mn(MathAbs(a1 - a2),MathAbs(b1 - b2))) - 1e-09));
}
Zn *f_top(Arr_Zn *L, Zn *z)
{
   Zn *c=z;
   bool up=true;
   while (up) {
      up=false;
      Zn *b=NULL;
      for (int j_32=0; j_32<L.n; j_32++) {
         Zn *x=L.at(j_32);
         if ((GT(x.k,c.k) && f_ovl(x, c)) && (((b==NULL) || GT(x.k,b.k)) || (EQ(x.k,b.k) && GT(x.te,b.te)))) {
            b=x;
         }
      }
      if (!(b==NULL)) {
         c=b;
         up=true;
      }
   }
   return(c);
}
double f_need(double p)
{
   return(Mx(Mn(g_ALN.get(p),g_kG),g_kB));
}
void f_pick(double k, double d, double sp, double st, double lo, double hi, bool lqT, Zn *&r0_, double &r1_, bool &r2_, Arr_Zn *&r3_)
{
   Zn *bz=NULL;
   double bp=-1.0;
   bool tch=false;
   Arr_Zn *L=NewArr_Zn(0,NULL);
   ArrD *tp=NewArrD(0,NA);
   Arr_Zn *gz=NewArr_Zn(0,NULL);
   double w_35=g_kG, e_33=7.0, q_34=(w_35<=e_33 ? 1.0 : -1.0);
   for (double p=w_35; q_34>0.0 ? p<=e_33 : p>=e_33; p+=q_34) {
      Arr_Zn *a_36=f_zl(p, d);
      for (int j_37=0; j_37<a_36.n; j_37++) {
         Zn *z=a_36.at(j_37);
         if (f_inLeg(z, lo, hi) && LT(z.te,st)) {
            L.push(z);
         }
      }
   }
   for (int j_38=0; j_38<L.n; j_38++) {
      Zn *z_=L.at(j_38);
      Zn *u=f_top(L, z_);
      tp.push(u.uid);
      if (LE((sp - z_.ne) * d,0.0)) {
         tch=true;
      }
   }
   for (int j_39=0; j_39<L.n; j_39++) {
      double i=j_39;
      Zn *u_=L.at(j_39);
      if (EQ(tp.get(i),u_.uid)) {
         double cp=f_part(u_, d, sp, lqT);
         if (g_iBig) {
            bool rn=(u_.fA || u_.oA) && LE((sp - u_.ne) * d,0.0);
            if ((GE(cp,0.0) || rn) && (((bz==NULL) || GT(u_.k,bz.k)) || (EQ(u_.k,bz.k) && GT(u_.te,bz.te)))) {
               bz=u_;
               bp=cp;
            }
         } else {
            Zn *pv=u_;
            Zn *fz=u_;
            double fp=cp;
            bool ok=true;
            if (GT(u_.k,g_kG)) {
               double w_42=u_.k - 1.0, e_40=g_kG, q_41=(w_42<=e_40 ? 1.0 : -1.0);
               for (double p_=w_42; q_41>0.0 ? p_<=e_40 : p_>=e_40; p_+=q_41) {
                  Zn *q=NULL;
                  for (int j_43=0; j_43<L.n; j_43++) {
                     double j=j_43;
                     Zn *x=L.at(j_43);
                     if ((EQ(x.k,p_) && EQ(tp.get(j),u_.uid)) && (((q==NULL) || LT((x.ne - q.ne) * d,0.0)) || (EQ(x.ne,q.ne) && GT(x.te,q.te)))) {
                        q=x;
                     }
                  }
                  if (!(q==NULL)) {
                     if (LT((pv.ne - q.ne) * d,0.0)) {
                        ok=false;
                     }
                     pv=q;
                     double qp=f_part(q, d, sp, lqT);
                     if (GE(qp,0.0)) {
                        fz=q;
                        fp=qp;
                     }
                  }
               }
            }
            if (!ok) {
               fz=u_;
               fp=cp;
            }
            if ((GE(fp,0.0) && GE(k,f_need(fz.k))) && (((bz==NULL) || LT(fz.k,bz.k)) || (EQ(fz.k,bz.k) && GT(fz.te,bz.te)))) {
               bz=fz;
               bp=fp;
            }
         }
      }
   }
   if (g_iBig && !(bz==NULL)) {
      bool no=LT(bp,0.0) || LT(k,f_need(bz.k));
      if (no) {
         bz=NULL;
         bp=-1.0;
      }
      if (!no) {
         for (int j_44=0; j_44<L.n; j_44++) {
            double i_=j_44;
            Zn *z_2=L.at(j_44);
            if (EQ(tp.get(i_),bz.uid)) {
               gz.push(z_2);
            }
         }
      }
   }
   r0_=bz;
   r1_=bp;
   r2_=tch;
   r3_=gz;
   return;
}
bool f_r0(double k, double d, bool sg, double sp, double st, bool in1, double tc)
{
   if ((((((((EQ(g_LG.d,d) && !(g_LG.wk && g_LG.wU)) && !IsNa(sp)) && !IsNa(st)) && !IsNa(g_LG.S)) && !IsNa(g_LG.tX)) && GT(st,g_LG.tX)) && (sg || !g_iSg1)) && (!g_iRtN || (!IsNa(g_LG.rSt) && LE(g_LG.rSt,st)))) {
      double lo=Mn(g_LG.ln,g_LG.S);
      double hi=Mx(g_LG.ln,g_LG.S);
      f_lqUpd();
      bool lqT=(!IsNa(g_LG.lq) && !IsNa(g_LG.rx)) && LT((g_LG.rx - g_LG.lq) * d,0.0);
      Zn *bz=NULL;
      double bp=-1.0;
      bool tch=false;
      Arr_Zn *gz=NewArr_Zn(0,NULL);
      if (g_iMode) {
         Zn *z1=NULL;
         double p1=NA;
         bool h1=false;
         Arr_Zn *g1=NULL;
         f_pick(k, d, sp, st, lo, hi, lqT, z1, p1, h1, g1);
         bz=z1;
         bp=p1;
         tch=h1;
         gz=g1;
      } else {
         double w_47=g_kG, e_45=7.0, q_46=(w_47<=e_45 ? 1.0 : -1.0);
         for (double p=w_47; q_46>0.0 ? p<=e_45 : p>=e_45; p+=q_46) {
            if ((bz==NULL) && GE(k,Mx(g_ALN.get(g_LG.wk ? g_kG : p),g_kB))) {
               Arr_Zn *a_48=f_zl(p, d);
               for (int j_49=0; j_49<a_48.n; j_49++) {
                  Zn *z=a_48.at(j_49);
                  if (f_inLeg(z, lo, hi) && LT(z.te,st)) {
                     double part=f_part(z, d, sp, lqT);
                     if (GE(part,0.0) && ((bz==NULL) || GT(z.te,bz.te))) {
                        bz=z;
                        bp=part;
                     }
                  }
               }
            }
         }
      }
      bool lnOk=(((((g_iLine && !(g_LG.lnU)) && !(g_LG.lnA)) && lqT) && GE(k,Mx(g_ALN.get(g_kG),g_kB))) && (g_iMode ? (g_iLnF ? (bz==NULL) : !tch) : ((bz==NULL) || GT(bz.k,g_kG)))) && LE((sp - (g_LG.ln + (((d * MathAbs(g_LG.X - g_LG.S)) * g_iNear) / 100.0))) * d,0.0);
      if (lnOk || !(bz==NULL)) {
         g_UID.set(0.0, g_UID.get(0.0) + 1.0);
         Rc *r=New_Rc_1(lnOk ? 2.0 : bp, Pick_Zn(lnOk,NULL,bz), lnOk ? g_kG : bz.k, d, k, g_UID.get(0.0), st, sp, g_LG.uid, NewArrB(9.0,false), in1, gz, tc);
         g_RC.push(r);
         if (lnOk) {
            g_LG.lnA=true;
         } else if (EQ(bp,0.0)) {
            bz.fA=true;
         } else {
            bz.oA=true;
         }
         f_lbl(((EQ(d,1.0) ? "BUY: " : "SELL: ") + f_rTx(r)) + (sg ? " (strong)" : ""), d);
         f_sigBox(r);
      }
   }
   return(true);
}
bool f_r2(Rc *r, double k, double sp, double st)
{
   bool ok=false;
   Eng *e1=g_EN.get(r.k1);
   if (EQ(f_tr1(r),r.d)) {
      double S1=NA;
      double X1=NA;
      double ln1=NA;
      double T1=NA;
      bool Tf1=false;
      f_legv(e1, r.d, r.i1, S1, X1, ln1, T1, Tf1);
      double lo=Mn(ln1,S1);
      double hi=Mx(ln1,S1);
      double w_52=r.k1, e_50=7.0, q_51=(w_52<=e_50 ? 1.0 : -1.0);
      for (double p=w_52; q_51>0.0 ? p<=e_50 : p>=e_50; p+=q_51) {
         if (!ok && GE(k,Mx(g_ALN.get(p),g_kB))) {
            if ((p < g_kG) && !g_zAll) {
               ok=f_zHit(p, r.d, lo, hi, sp, st);
            } else {
               Arr_Zn *a_53=f_zl(p, r.d);
               for (int j_54=0; j_54<a_53.n; j_54++) {
                  Zn *z=a_53.at(j_54);
                  if ((f_inLeg(z, lo, hi) && LT(z.te,st)) && LE((sp - z.ne) * r.d,0.0)) {
                     ok=true;
                  }
               }
            }
         }
      }
   }
   return(ok);
}
bool f_spt(Rc *r, double lv)
{
   for (double i=0.0; i<=8.0; i++) {
      if (EQ(lv,0.0) || EQ(g_LVT.get(i),lv)) {
         r.spt.set(i, false);
      }
   }
   return(true);
}
bool f_event(Ev *v)
{
   double k=v.k;
   double d=v.d;
   double kind=v.kind;
   bool sg=v.sg;
   double sp=v.sp;
   double st=v.st;
   double ld=g_LG.d;
   if ((g_dStudy && LE(kind,2.0)) && (EQ(k,g_kG) || EQ(k,g_kC))) {
   }
   if (((NQ(ld,0.0) && (g_kG > 0.0)) && EQ(k,g_kG - 1.0)) && EQ(kind,2.0)) {
      if ((EQ(d,-ld) && (sg || !g_iRtS)) && IsNa(g_LG.rSt)) {
         g_LG.rSt=v.t;
         g_LG.rTx=((g_TFN.get(k) + " CHOCH ") + (EQ(d,1.0) ? "up" : "down")) + (sg ? " (strong)" : "");
      } else if ((EQ(d,ld) && !IsNa(g_LG.rSt)) && !f_reached()) {
         g_LG.rSt=NA;
         g_LG.rTx=("ended (" + g_TFN.get(k)) + " CHOCH back before the line / a POI)";
      }
   }
   if (EQ(kind,1.0) || EQ(kind,3.0)) {
      for (int j_55=0; j_55<g_RC.n; j_55++) {
         Rc *r=g_RC.at(j_55);
         if (r.on && EQ(r.d,d)) {
            if (EQ(k,r.k1) && (r.i1 == EQ(kind,3.0))) {
               if (g_iEnd) {
                  m_Rc_rOff(r);
               }
               r.k2=-1.0;
               f_spt(r, 0.0);
            } else if (EQ(k,r.k2) && EQ(kind,1.0)) {
               if (g_iEnd) {
                  r.k2=-1.0;
               }
               f_spt(r, 2.0);
            }
         }
      }
   }
   if ((((EQ(kind,2.0) || EQ(kind,4.0)) && EQ(d,ld)) && !IsNa(sp)) && !IsNa(st)) {
      for (int j_56=0; j_56<g_RC.n; j_56++) {
         Rc *r_=g_RC.at(j_56);
         if (((((((EQ(kind,2.0) && r_.on) && EQ(r_.d,d)) && LT(r_.k2,0.0)) && NQ(k,r_.k1)) && (sg || !g_iSg2)) && GE(st - (TfSecs(f_tfS(k)) * 1000.0),r_.tc)) && f_r2(r_, k, sp, st)) {
            r_.k2=k;
            r_.tc2=v.t;
            r_.dNow=true;
            f_spt(r_, 2.0);
            if (g_dStudy && GE(k,g_kC)) {
               {
               }
            }
         }
      }
      double n0=g_RC.size();
      f_r0(k, d, sg, sp, st, EQ(kind,4.0), v.t);
      if (g_dStudy && (g_RC.size() > n0)) {
         f_half();
         if (GE(k,g_kC)) {
            {
            }
         }
      }
   }
   return(true);
}
bool f_rcChk()
{
   double i=g_RC.size() - 1.0;
   while (i >= 0.0) {
      Rc *r=g_RC.get(i);
      if (r.on) {
         bool off=NQ(r.leg,g_LG.uid) || NQ(f_tr1(r),r.d);
         if (!(r.zn==NULL)) {
            off=(off || r.zn.dead) || (((EQ(r.src,0.0) && g_iOb) && r.zn.ob) && f_obT(r.zn));
         }
         if (off) {
            m_Rc_rOff(r);
         } else if (GE(r.k2,0.0) && NQ(g_EN.get(r.k2).tr,r.d)) {
            r.k2=-1.0;
            f_spt(r, 2.0);
         }
      }
      if (!(r.on)) {
         g_RC.remove(i);
      }
      i-=1.0;
   }
   return(true);
}
ArrD *f_prof(ArrD *H, ArrD *L, ArrD *V, double lo, double st, double n)
{
   ArrD *p=NewArrD(n,0.0);
   for (int j_57=0; j_57<H.n; j_57++) {
      double j=j_57;
      double hj=H.at(j_57);
      double a=Mx(0.0,Mn(n - 1.0,TrI(Div(L.get(j) - lo,st))));
      double b=Mx(a,Mn(n - 1.0,TrI(Div(hj - lo,st))));
      double w=Div(V.get(j),(b - a) + 1.0);
      double w_60=a, e_58=b, q_59=(w_60<=e_58 ? 1.0 : -1.0);
      for (double i=w_60; q_59>0.0 ? i<=e_58 : i>=e_58; i+=q_59) {
         p.set(i, p.get(i) + w);
      }
   }
   return(p);
}
bool f_ofStep(Cd *c)
{
   double pc=g_OF.c;
   double mi=(Cal_hour(c.ts,g_NY) * 60.0) + Cal_minute(c.ts,g_NY);
   double dk=TrI(TStamp("UTC", Cal_year(c.ts,g_NY), Cal_month(c.ts,g_NY), Cal_dayofmonth(c.ts,g_NY), 0.0, 0.0) / 86400000.0) + (GE(mi,1020.0) ? 1.0 : 0.0);
   double wk=TrI((dk + 3.0) / 7.0);
   if (IsNa(g_OF.dk) || NQ(dk,g_OF.dk)) {
      if (GE(g_OF.dH.size() * TfSecs(f_tfS(g_kG)),21600.0)) {
         double lo=g_OF.dL.vmin();
         double sr=(g_OF.dH.vmax() - lo) / 50.0;
         if (GT(sr,0.0)) {
            ArrD *p=f_prof(g_OF.dH, g_OF.dL, g_OF.dV, lo, sr, 50.0);
            g_OF.poc=lo + ((p.indexof(p.vmax()) + 0.5) * sr);
         }
      }
      g_OF.dk=dk;
      g_OF.dH.clear();
      g_OF.dL.clear();
      g_OF.dV.clear();
      g_OF.dp=0.0;
      g_OF.dv=0.0;
      g_OF.P=NewArrD(4000.0,0.0);
      g_OF.st=Mx(c.l * 0.0002,0.05);
      g_OF.base=c.l - (2000.0 * g_OF.st);
      g_OF.pi=0.0;
      g_OF.pm=0.0;
      g_OF.orH=NA;
      g_OF.orL=NA;
   }
   if (IsNa(g_OF.wk) || NQ(wk,g_OF.wk)) {
      g_OF.wk=wk;
      g_OF.wp=0.0;
      g_OF.wv=0.0;
   }
   g_OF.n+=1.0;
   double h3=((c.h + c.l) + c.c) / 3.0;
   g_OF.dp+=h3 * c.v;
   g_OF.dv+=c.v;
   g_OF.wp+=h3 * c.v;
   g_OF.wv+=c.v;
   g_OF.dH.push(c.h);
   g_OF.dL.push(c.l);
   g_OF.dV.push(c.v);
   double a=Mx(0.0,Mn(3999.0,TrI(Div(c.l - g_OF.base,g_OF.st))));
   double b=Mx(a,Mn(3999.0,TrI(Div(c.h - g_OF.base,g_OF.st))));
   double w=Div(c.v,(b - a) + 1.0);
   double w_63=a, e_61=b, q_62=(w_63<=e_61 ? 1.0 : -1.0);
   for (double i=w_63; q_62>0.0 ? i<=e_61 : i>=e_61; i+=q_62) {
      double x=g_OF.P.get(i) + w;
      g_OF.P.set(i, x);
      if (GT(x,g_OF.pm) || (EQ(x,g_OF.pm) && LT(i,g_OF.pi))) {
         g_OF.pm=x;
         g_OF.pi=i;
      }
   }
   g_OF.dev=GT(g_OF.pm,0.0) ? (g_OF.base + ((g_OF.pi + 0.5) * g_OF.st)) : NA;
   double tr=IsNa(pc) ? (c.h - c.l) : (Mx(c.h,pc) - Mn(c.l,pc));
   g_OF.atr=IsNa(g_OF.atr) ? tr : (g_OF.atr + ((tr - g_OF.atr) / 14.0));
   double vd=GT(g_OF.dv,0.0) ? Div(g_OF.dp,g_OF.dv) : NA;
   double vw=GT(g_OF.wv,0.0) ? Div(g_OF.wp,g_OF.wv) : NA;
   if ((LE(c.l,vd) && GT(c.c,vd)) && GT(pc,vd)) {
      g_OF.bU=g_OF.n;
   }
   if ((GE(c.h,vd) && LT(c.c,vd)) && LT(pc,vd)) {
      g_OF.bD=g_OF.n;
   }
   g_OF.wS=GT(c.c,vw) ? 1.0 : (LT(c.c,vw) ? -1.0 : 0.0);
   g_OF.m=(GT(g_OF.dev,g_OF.poc) && GT(c.c,g_OF.dev)) ? 1.0 : ((LT(g_OF.dev,g_OF.poc) && LT(c.c,g_OF.dev)) ? -1.0 : 0.0);
   if (GE(mi,480.0) && LT(mi,510.0)) {
      g_OF.orH=IsNa(g_OF.orH) ? c.h : Mx(g_OF.orH,c.h);
      g_OF.orL=IsNa(g_OF.orL) ? c.l : Mn(g_OF.orL,c.l);
   }
   bool ow=GE(mi,510.0) && LT(mi,720.0);
   g_OF.oS=((ow && GT(c.c,g_OF.orH)) && LE(pc,g_OF.orH)) ? 1.0 : (((ow && LT(c.c,g_OF.orL)) && GE(pc,g_OF.orL)) ? -1.0 : 0.0);
   g_OF.tU=false;
   g_OF.tD=false;
   if ((g_OF.fH.size() >= 5.0) && GT(c.h - c.l,0.8 * g_OF.atr)) {
      ArrD *q=f_prof(g_OF.fH, g_OF.fL, g_OF.fV, c.l, (c.h - c.l) / 10.0, 10.0);
      double s=q.sum();
      g_OF.tU=LT(Div((q.get(0.0) + q.get(1.0)) + (0.5 * q.get(2.0)),s) * 100.0,g_tpTh) && GT(c.c - c.l,0.5 * (c.h - c.l));
      g_OF.tD=LT(Div((q.get(9.0) + q.get(8.0)) + (0.5 * q.get(7.0)),s) * 100.0,g_tpTh) && GT(c.h - c.c,0.5 * (c.h - c.l));
   }
   g_OF.fH.clear();
   g_OF.fL.clear();
   g_OF.fV.clear();
   g_OF.h=c.h;
   g_OF.l=c.l;
   g_OF.c=c.c;
   return(true);
}
void f_tap(Cd *c, double d, double ne, double fe, double s, bool &r0_, double &r1_)
{
   bool rch=LE(((EQ(d,1.0) ? c.l : c.h) - ne) * d,0.0);
   double s1=(EQ(s,0.0) && rch) ? 1.0 : s;
   bool w=GT((c.c - c.o) * d,0.0);
   bool thr=LT((c.c - fe) * d,0.0);
   r0_=((EQ(s1,1.0) && rch) && w) && !thr;
   r1_=(EQ(s1,1.0) && (w || (thr && LT((c.c - c.o) * d,0.0)))) ? 2.0 : s1;
   return;
}
bool f_tapQ(Cd *c)
{
   g_TQ.clear();
   g_TQp.clear();
   for (double i=0.0; i<=1.0; i++) {
      Arr_Zn *a_64=f_zl(g_kG, 1.0 - (2.0 * i));
      for (int j_65=0; j_65<a_64.n; j_65++) {
         Zn *z=a_64.at(j_65);
         if (LT(z.te,c.te)) {
            bool ta1=false;
            double sf=NA;
            f_tap(c, z.d, EQ(z.d,1.0) ? z.top : z.bot, z.mid, z.sF, ta1, sf);
            z.sF=sf;
            if (ta1 && g_iFvg) {
               g_TQ.push(z);
               g_TQp.push(0.0);
            }
            if (z.ob && GT(sf,0.0)) {
               bool tb=false;
               double sb=NA;
               f_tap(c, z.d, z.mid, EQ(z.d,1.0) ? z.bot : z.top, z.sO, tb, sb);
               z.sO=sb;
               if (tb && g_iOb) {
                  g_TQ.push(z);
                  g_TQp.push(1.0);
               }
            }
         }
      }
   }
   return(true);
}
bool f_trim(Eng *e)
{
   double z=e.bH.size();
   double k=(LT(e.k,g_kG) && !g_zAll) ? 20000.0 : 6000.0;
   double m=(z - e.q) - k;
   if ((z > (2.0 * k)) && GT(m,0.0)) {
      m_SwingTracker_sync(e.hT, e, 1.0, !(e.cl==NULL) && e.cl.swpT);
      m_SwingTracker_sync(e.lT, e, -1.0, !(e.fl==NULL) && e.fl.swpT);
      if (EQ(e.k,g_kG)) {
         f_lqUpd();
         double w_68=g_kG, e_66=7.0, q_67=(w_68<=e_66 ? 1.0 : -1.0);
         for (double p=w_68; q_67>0.0 ? p<=e_66 : p>=e_66; p+=q_67) {
            for (double d=0.0; d<=1.0; d++) {
               Arr_Zn *a_69=f_zl(p, 1.0 - (2.0 * d));
               for (int j_70=0; j_70<a_69.n; j_70++) {
                  Zn *u=a_69.at(j_70);
                  f_obT(u);
               }
            }
         }
      }
      e.off+=m;
      e.bO=e.bO.slice(m, z).copy();
      e.bH=e.bH.slice(m, z).copy();
      e.bL=e.bL.slice(m, z).copy();
      e.bC=e.bC.slice(m, z).copy();
      e.bT=e.bT.slice(m, z).copy();
   }
   return(true);
}
bool f_comp(double k, double o, double h, double l, double c, double ts, double te, double key, double v)
{
   Eng *e=g_EN.get(k);
   if (EQ(k,g_kG)) {
      g_LG.cH=NA;
      g_LG.cL=NA;
      if (g_vwOn || g_tapOn) {
         Cd *x=New_Cd_1(o, h, l, c, ts, te, v);
         f_ofStep(x);
         if (g_tapOn) {
            f_tapQ(x);
         }
      }
   } else if (g_tpOn && EQ(k,0.0)) {
      g_OF.fH.push(h);
      g_OF.fL.push(l);
      g_OF.fV.push(v);
   }
   if (e.bH.size() > 12000.0) {
      f_trim(e);
   }
   double j=e.bH.size();
   e.bO.push(o);
   e.bH.push(h);
   e.bL.push(l);
   e.bC.push(c);
   e.bT.push(te);
   if (GE(k,g_kG) || g_zAll) {
      f_zStep(e, j, ts);
   }
   if ((g_iEA && EQ(k,g_kG)) && (j > 1.0)) {
      double h1=e.bH.get(j - 1.0);
      double l1=e.bL.get(j - 1.0);
      if (GT(h1,h) && GT(h1,e.bH.get(j - 2.0))) {
         g_LG.mH.push(h1);
         if (g_LG.mH.size() > 200.0) {
            g_LG.mH.shift();
         }
      }
      if (LT(l1,l) && LT(l1,e.bL.get(j - 2.0))) {
         g_LG.mL.push(l1);
         if (g_LG.mL.size() > 200.0) {
            g_LG.mL.shift();
         }
      }
   }
   if (GT(k,0.0)) {
      Eng *p=g_EN.get(k - 1.0);
      if (p.pend && EQ(p.pKey,ts)) {
         f_resolve(p, c);
      }
      if (p.iOn) {
         f_iChk(p, ts, c, false);
      }
   }
   if (e.pend && (IsNa(key) || NQ(key,e.pKey))) {
      f_resolve(e, e.pC);
   }
   if (e.iOn) {
      f_iChk(e, key, NA, true);
   }
   e.key=key;
   if (e.pend) {
      e.q+=1.0;
   } else {
      m_Eng_step(e, key, NA);
   }
   if (e.iOn) {
      f_iChk(e, NA, NA, false);
   }
   return(true);
}
bool f_group()
{
   Eng *g=g_EN.get(g_kG);
   if (g.ch) {
      g.ch=false;
      f_lgUpd();
   }
   if (g_EV.size() > 0.0) {
      ArrD *ky=NewArrD(0,NA);
      for (int j_71=0; j_71<g_EV.n; j_71++) {
         Ev *v=g_EV.at(j_71);
         ky.push(((((v.t * 8.0) + 7.0) - v.k) * 2.0) + (EQ(v.d,1.0) ? 0.0 : 1.0));
      }
      ArrD *a_72=ky.sort_indices(1.0);
      for (int j_73=0; j_73<a_72.n; j_73++) {
         double i=a_72.at(j_73);
         f_event(g_EV.get(i));
      }
      g_EV.clear();
   }
   if (g_RC.size() > 0.0) {
      f_rcChk();
   }
   if (g_MQ.size() > 0.0) {
      for (int j_74=0; j_74<g_MQ.n; j_74++) {
      }
      g_MQ.clear();
   }
   return(true);
}
bool f_path(Eng *e, double a, double b, double h, double l, double te)
{
   g_LG.cH=IsNa(g_LG.cH) ? h : Mx(g_LG.cH,h);
   g_LG.cL=IsNa(g_LG.cL) ? l : Mn(g_LG.cL,l);
   double d=g_LG.d;
   if (NQ(d,0.0)) {
      double ex=EQ(d,1.0) ? h : l;
      if (IsNa(g_LG.runX) || GT((ex - g_LG.runX) * d,0.0)) {
         double i=LT(a,0.0) ? b : (a + (EQ(d,1.0) ? e.bH.slice(a, b + 1.0).indexof(h) : e.bL.slice(a, b + 1.0).indexof(l)));
         g_LG.runX=ex;
         g_LG.tX=LT(a,0.0) ? te : e.bT.get(i);
         g_LG.rx=GE(i,b) ? NA : (EQ(d,1.0) ? e.bL.slice(i + 1.0, b + 1.0).vmin() : e.bH.slice(i + 1.0, b + 1.0).vmax());
      } else {
         double rv=EQ(d,1.0) ? l : h;
         g_LG.rx=IsNa(g_LG.rx) ? rv : (EQ(d,1.0) ? Mn(g_LG.rx,rv) : Mx(g_LG.rx,rv));
      }
   }
   return(true);
}
bool f_rcOb()
{
   for (int j_75=0; j_75<g_RC.n; j_75++) {
      Rc *r=g_RC.at(j_75);
      if ((((r.on && EQ(r.src,0.0)) && g_iOb) && r.zn.ob) && f_obT(r.zn)) {
         m_Rc_rOff(r);
      }
   }
   return(true);
}
bool f_walk(Eng *e, double b)
{
   double a=g_LG.pn;
   if (GE(b,a)) {
      if (GT(b,a) && (g_RC.size() > 0.0)) {
         f_path(e, a, b - 1.0, e.bH.slice(a, b).vmax(), e.bL.slice(a, b).vmin(), NA);
         f_rcOb();
         a=b;
      }
      f_path(e, a, b, e.bH.slice(a, b + 1.0).vmax(), e.bL.slice(a, b + 1.0).vmin(), NA);
      g_LG.pn=b + 1.0;
   }
   return(true);
}
bool f_fold(Ag *a, double o, double h, double l, double v)
{
   if (a.op) {
      a.h=Mx(a.h,h);
      a.l=Mn(a.l,l);
      a.v+=v;
   } else {
      a.op=true;
      a.o=o;
      a.h=h;
      a.l=l;
      a.v=v;
   }
   return(true);
}
bool f_agEnd(double k, double c, double te)
{
   Ag *a=g_AG.get(k);
   if (GE(k,g_kB)) {
      f_comp(k, a.o, a.h, a.l, c, a.st, te, LT(k,7.0) ? g_AG.get(k + 1.0).st : NA, a.v);
   }
   if (LE(k,5.0)) {
      f_fold(g_AG.get(k + 1.0), a.o, a.h, a.l, a.v);
   }
   if (EQ(k,5.0)) {
      f_fold(g_AG.get(7.0), a.o, a.h, a.l, a.v);
   }
   a.op=false;
   return(true);
}
double f_xMin(string hm)
{
   ArrS *pp=SSplit(STrim(hm), ":");
   double h=(pp.size() == 2.0) ? TrI(SNum(pp.get(0.0))) : NA;
   double m=(pp.size() == 2.0) ? TrI(SNum(pp.get(1.0))) : NA;
   return((((((IsNa(h) || IsNa(m)) || LT(h,0.0)) || GT(h,23.0)) || LT(m,0.0)) || GT(m,59.0)) ? -1.0 : ((h * 60.0) + m));
}
bool f_kzIn(double t, bool on, double h, double n)
{
   double x=((g_kzNy ? (Cal_hour(t,g_NY) + 4.0) : Cal_hour(t,"UTC")) - h) - g_kzShift;
   return(on && LT(Mod(x + 48.0,24.0),n));
}
bool f_kz(double t)
{
   return(((f_kzIn(t, g_kzAs, 0.0, 4.0) || f_kzIn(t, g_kzLo, 6.0, 3.0)) || f_kzIn(t, g_kzNw, 11.0, 3.0)) || f_kzIn(t, g_kzLc, 14.0, 2.0));
}
bool f_low(Eng *e, double i0, double z)
{
   double i=i0;
   double y=b_tclose;
   while (LE(i,z)) {
      double a=i;
      double b=z;
      double x=b_time;
      if (g_nL == 2.0) {
         x=b_time + (TrI(Div((e.bT.get(i) - 1.0) - b_time,g_lenM)) * g_lenM);
         y=Mn(x + g_lenM,b_tclose);
         b=Mn((i + g_rat) - 1.0,z);
         while (GT(e.bT.get(b),y)) {
            b-=1.0;
         }
      }
      ArrD *hs=e.bH.slice(a, b + 1.0);
      ArrD *ls=e.bL.slice(a, b + 1.0);
      double h=hs.vmax();
      double l=ls.vmin();
      if (e.pend && NQ(e.pKey,x)) {
         f_resolve(e, e.pC);
      }
      if ((((((((LE(h,e.up) && GE(l,e.dn)) && !(e.pend)) && NQ(e.tr,0.0)) && !(e.cl==NULL)) && !(e.fl==NULL)) && (g_EV.size() == 0.0)) && !g_zAll) && !g_iTrOn) {
         if (GT(h,e.hi)) {
            e.hi=h;
            e.hiB=(e.n + 1.0) + hs.indexof(h);
         }
         if (LT(l,e.lo)) {
            e.lo=l;
            e.loB=(e.n + 1.0) + ls.indexof(l);
         }
         e.n+=(b - a) + 1.0;
         i=b + 1.0;
      }
      while (LE(i,b)) {
         if (g_zAll) {
            f_zStep(e, i, NA);
         }
         if (e.pend) {
            e.q+=1.0;
         } else {
            m_Eng_step(e, x, NA);
         }
         if ((g_EV.size() > 0.0) && LT(e.bT.get(i),y)) {
            f_walk(e, i);
            f_group();
         }
         i+=1.0;
      }
      if (g_nL == 2.0) {
         if (LT(e.bT.get(b),y)) {
            f_walk(e, b);
            f_rcOb();
            f_path(e, -1.0, -1.0, h, l, y);
         }
         f_comp(g_kC - 1.0, e.bO.get(a), h, l, e.bC.get(b), x, y, b_time, 0.0);
         if ((g_EV.size() > 0.0) && LT(y,b_tclose)) {
            f_walk(e, b);
            f_group();
         }
      }
   }
   f_walk(e, z);
   bool own=LT((g_nL == 2.0) ? y : e.bT.get(z),b_tclose);
   if (own) {
      f_rcOb();
   }
   return(own);
}
double f_buf(double ref)
{
   return((g_iBfU == "Pips") ? (g_iBfV * g_PIP) : ((g_iBfU == "% of price") ? ((ref * g_iBfV) / 100.0) : g_iBfV));
}
void f_fin(double d, double en0, double sl0, double ts, bool tf, bool &r0_, double &r1_, double &r2_, double &r3_, bool &r4_)
{
   bool ok=(!IsNa(en0) && !IsNa(sl0)) && !IsNa(ts);
   double en=NA;
   double sl=NA;
   double tp=NA;
   bool fx=false;
   if (ok) {
      en=RTick(en0);
      sl=RTick(sl0);
      double rk=(en - sl) * d;
      double trr=RTick(en + ((d * g_iRR) * rk));
      double tsr=RTick(ts);
      tp=(g_TGM == 0.0) ? tsr : ((g_TGM == 1.0) ? trr : (EQ(d,1.0) ? Mn(tsr,trr) : Mx(tsr,trr)));
      fx=(g_TGM == 0.0) ? tf : ((g_TGM == 1.0) ? true : (EQ(tp,trr) || tf));
      ok=(((GT(rk,0.0) && GT((tp - en) * d,0.0)) && GT((tp - b_close) * d,0.0)) && GT((b_close - sl) * d,0.0)) && (LE(g_iMinR,0.0) || GE((tp - en) * d,(g_iMinR * rk) - 1e-09));
   }
   r0_=ok;
   r1_=en;
   r2_=sl;
   r3_=tp;
   r4_=fx;
   return;
}
double f_lastPoi(double d, double k0, double ln, double S)
{
   double lo=Mn(ln,S);
   double hi=Mx(ln,S);
   double best=NA;
   double w_85=k0, e_83=7.0, q_84=(w_85<=e_83 ? 1.0 : -1.0);
   for (double p=w_85; q_84>0.0 ? p<=e_83 : p>=e_83; p+=q_84) {
      Arr_Zn *a_86=f_zl(p, d);
      for (int j_87=0; j_87<a_86.n; j_87++) {
         Zn *z=a_86.at(j_87);
         if (f_inLeg(z, lo, hi)) {
            double ne=z.ne;
            if (IsNa(best) || LT((ne - best) * d,0.0)) {
               best=ne;
            }
         }
      }
   }
   return(best);
}
void f_ordR(Rc *r, double ty, bool &r0_, double &r1_, double &r2_, double &r3_, bool &r4_)
{
   double lv=g_LVT.get(ty);
   double kL=EQ(lv,1.0) ? r.k1 : r.k2;
   double en=NA;
   double sl=NA;
   double ts=NA;
   bool tf=false;
   if ((g_ENT.get(ty) && !(r.spt.get(ty))) && GE(kL,0.0)) {
      Eng *e=g_EN.get(kL);
      if ((EQ(EQ(lv,1.0) ? f_tr1(r) : e.tr,r.d) && !(e.pend)) && !(g_EN.get(r.k1).pend)) {
         double S=NA;
         double X=NA;
         double ln=NA;
         double T=NA;
         bool Tf=false;
         f_legv(e, r.d, EQ(lv,1.0) && r.i1, S, X, ln, T, Tf);
         double sb=((EQ(r.src,2.0) && EQ(lv,1.0)) && !IsNa(g_LG.rx)) ? (EQ(r.d,1.0) ? Mn(S,g_LG.rx) : Mx(S,g_LG.rx)) : S;
         sl=sb - (r.d * f_buf(sb));
         double tl=Mn(g_TGL,lv);
         double S1=NA;
         double X1=NA;
         double ln1=NA;
         double T1=NA;
         bool Tf1=false;
         f_legv(g_EN.get(r.k1), r.d, r.i1, S1, X1, ln1, T1, Tf1);
         ts=EQ(tl,0.0) ? g_LG.T : (EQ(tl,1.0) ? T1 : T);
         tf=EQ(tl,0.0) ? g_LG.Tf : (EQ(tl,1.0) ? Tf1 : Tf);
         en=(EQ(ty,1.0) || EQ(ty,4.0)) ? ln : ((EQ(ty,2.0) || EQ(ty,5.0)) ? f_lastPoi(r.d, kL, ln, S) : (EQ(ty,3.0) ? ((r.dNow && g_kzM) ? b_close : NA) : Div((g_iRR * sl) + ts,g_iRR + 1.0)));
      }
   }
   f_fin(r.d, en, sl, ts, tf, r0_, r1_, r2_, r3_, r4_);
   return;
}
double f_swB(double d, double fe, double lim)
{
   ArrD *src=Pick_ArrD(EQ(d,-1.0),g_LG.mH,g_LG.mL);
   double best=NA;
   for (int j_88=0; j_88<src.n; j_88++) {
      double v=src.at(j_88);
      if ((LT((v - fe) * d,0.0) && LE(MathAbs(v - fe),lim)) && (IsNa(best) || GT((v - best) * d,0.0))) {
         best=v;
      }
   }
   return(best);
}
void f_ordA(bool &r0_, double &r1_, double &r2_, double &r3_, bool &r4_, Zn *&r5_, double &r6_)
{
   double d=g_LG.d;
   Zn *bz=NULL;
   double bp=-1.0;
   double bne=NA;
   double sl=NA;
   if ((g_iEA && NQ(d,0.0)) && !(g_LG.wk)) {
      if (g_iLqA) {
         f_lqUpd();
      }
      double lo=Mn(g_LG.ln,g_LG.S);
      double hi=Mx(g_LG.ln,g_LG.S);
      double w_91=g_kG, e_89=7.0, q_90=(w_91<=e_89 ? 1.0 : -1.0);
      for (double p=w_91; q_90>0.0 ? p<=e_89 : p>=e_89; p+=q_90) {
         Arr_Zn *a_92=f_zl(p, d);
         for (int j_93=0; j_93<a_92.n; j_93++) {
            Zn *z=a_92.at(j_93);
            if (f_inLeg(z, lo, hi)) {
               bool hasO=g_iOb && z.ob;
               double part=((((g_iFvg && !(z.fU)) && !(z.fA)) && !(z.aS)) && !(hasO && f_obT(z))) ? 0.0 : ((((hasO && !(z.oU)) && !(z.oA)) && !(z.aO)) ? 1.0 : -1.0);
               double ne=(part == 1.0) ? z.mid : z.ne;
               if (((part >= 0.0) && (!g_iLqA || (!IsNa(g_LG.lq) && GE((g_LG.lq - ne) * d,0.0)))) && (IsNa(bne) || LT((ne - bne) * d,0.0))) {
                  bz=z;
                  bp=part;
                  bne=ne;
               }
            }
         }
      }
      if (!(bz==NULL)) {
         double fe=bz.fe;
         double sw=f_swB(d, fe, (MathAbs(g_LG.X - g_LG.S) * g_iASw) / 100.0);
         double sb=IsNa(sw) ? fe : sw;
         sl=sb - (d * f_buf(sb));
      }
   }
   bool ok=false;
   double en=NA;
   double sl2=NA;
   double tp=NA;
   bool fx=false;
   f_fin(d, bne, sl, g_LG.T, g_LG.Tf, ok, en, sl2, tp, fx);
   r0_=ok;
   r1_=en;
   r2_=sl2;
   r3_=tp;
   r4_=fx;
   r5_=bz;
   r6_=bp;
   return;
}
void f_ordT(bool &r0_, double &r1_, double &r2_, double &r3_, bool &r4_, Zn *&r5_, double &r6_, bool &r7_, bool &r8_)
{
   double d=g_LG.d;
   bool up=EQ(d,1.0);
   bool sH=(g_tpOn && EQ(g_OF.m,d)) && (up ? g_OF.tU : g_OF.tD);
   bool sI=(g_orOn && EQ(g_OF.m,d)) && EQ(g_OF.oS,d);
   Zn *bz=NULL;
   double bp=-1.0;
   double sl=NA;
   double x=up ? g_OF.l : g_OF.h;
   if (((((sH || sI) && g_kzM) && !(g_LG.wk)) && GT((g_LG.ln - g_LG.S) * d,0.0)) && LE((x - g_LG.ln) * d,0.0)) {
      for (int j_94=0; j_94<g_TQ.n; j_94++) {
         double i=j_94;
         Zn *z=g_TQ.at(j_94);
         double pt=g_TQp.get(i);
         double ne=EQ(pt,1.0) ? z.mid : (up ? z.top : z.bot);
         double fe=EQ(pt,0.0) ? z.mid : (up ? z.bot : z.top);
         if (((((EQ(z.d,d) && !(z.dead)) && !(z.tU)) && !(EQ(pt,0.0) ? z.fU : z.oU)) && LE((fe - g_LG.ln) * d,0.0)) && GE((ne - g_LG.S) * d,0.0)) {
            bz=z;
            bp=pt;
            sl=(up ? Mn(x,fe) : Mx(x,fe)) - ((d * 0.1) * g_OF.atr);
         }
      }
      if (LT((b_close - sl) * d,0.5 * g_OF.atr)) {
         sl=b_close - ((d * 0.5) * g_OF.atr);
      }
   }
   bool ok=false;
   double en=NA;
   double sl2=NA;
   double tp=NA;
   bool fx=false;
   f_fin(d, b_close, sl, g_LG.T, g_LG.Tf, ok, en, sl2, tp, fx);
   r0_=ok;
   r1_=en;
   r2_=sl2;
   r3_=tp;
   r4_=fx;
   r5_=bz;
   r6_=bp;
   r7_=sH;
   r8_=sI;
   return;
}
double f_dst(Od *o)
{
   return(GE(o.ty,9.0) ? -1.0 : (EQ(o.ty,3.0) ? 0.0 : MathAbs(o.en - b_close)));
}
void f_openIds(ArrS *&r0_, ArrD *&r1_)
{
   ArrS *ids=NewArrS(0,"");
   ArrD *ds=NewArrD(0,NA);
   double m=bk.NOpen();
   if (m > 0.0) {
      double w_97=0.0, e_95=m - 1.0, q_96=(w_97<=e_95 ? 1.0 : -1.0);
      for (double i=w_97; q_96>0.0 ? i<=e_95 : i>=e_95; i+=q_96) {
         string id=bk.O_entry_id(i);
         if (!(ids.includes(id))) {
            ids.push(id);
            ds.push((bk.O_size(i) > 0.0) ? 1.0 : -1.0);
         }
      }
   }
   r0_=ids;
   r1_=ds;
   return;
}
double f_epx(string id, ArrS *nId, ArrD *nEn)
{
   double px=NA;
   double m=bk.NOpen();
   if (m > 0.0) {
      double w_100=0.0, e_98=m - 1.0, q_99=(w_100<=e_98 ? 1.0 : -1.0);
      for (double i=w_100; q_99>0.0 ? i<=e_98 : i>=e_98; i+=q_99) {
         if (IsNa(px) && (bk.O_entry_id(i) == id)) {
            px=bk.O_entry_price(i);
         }
      }
   }
   double j=nId.indexof(id);
   return((IsNa(px) && (j >= 0.0)) ? nEn.get(j) : px);
}
void Part1()
{
   g_gA="STRATEGY 1. Timeframes and structure";
   g_gB="STRATEGY 2. Retracement";
   g_gC="STRATEGY 3. POIs and liquidity";
   g_gD="STRATEGY 4. Reactions";
   g_gE="STRATEGY 5. Entries";
   g_gF="STRATEGY 6. Stop and target";
   g_gG="STRATEGY 7. Trade management";
   g_gH="STRATEGY 8. Trades and time exits";
   g_gI="STRATEGY 9. Position size";
   g_gJ="STRATEGY 10. Account protection";
   g_gK="STRATEGY 11. Alerts - TheConnector";
   g_gL="STRATEGY 12. Display";
   g_NY="America/New_York";
   g_IST="Asia/Kolkata";
   if (b_index==0) {
      ArrS *h_1=NewArrS(0,"");
      h_1.push("1m");
      h_1.push("5m");
      h_1.push("15m");
      h_1.push("1h");
      h_1.push("4h");
      h_1.push("1D");
      h_1.push("1W");
      h_1.push("1M");
      g_TFN=h_1;
   }
   if (b_index==0) {
      ArrD *h_2=NewArrD(0,NA);
      h_2.push(0.0);
      h_2.push(0.0);
      h_2.push(0.0);
      h_2.push(1.0);
      h_2.push(2.0);
      h_2.push(3.0);
      h_2.push(4.0);
      h_2.push(5.0);
      g_ALN=h_2;
   }
   if (b_index==0) {
      ArrS *h_3=NewArrS(0,"");
      h_3.push("A");
      h_3.push("B");
      h_3.push("C");
      h_3.push("D");
      h_3.push("E");
      h_3.push("F");
      h_3.push("G0");
      h_3.push("G1");
      h_3.push("G2");
      h_3.push("H");
      h_3.push("I");
      g_TYN=h_3;
   }
   if (b_index==0) {
      ArrD *h_4=NewArrD(0,NA);
      h_4.push(0.0);
      h_4.push(1.0);
      h_4.push(1.0);
      h_4.push(2.0);
      h_4.push(2.0);
      h_4.push(2.0);
      h_4.push(0.0);
      h_4.push(1.0);
      h_4.push(2.0);
      h_4.push(0.0);
      h_4.push(0.0);
      g_LVT=h_4;
   }
   if (b_index==0) {
      ArrB *h_5=NewArrB(0,false);
      h_5.push(g_iEA);
      h_5.push(g_iEB);
      h_5.push(g_iEC);
      h_5.push(g_iED);
      h_5.push(g_iEE);
      h_5.push(g_iEF);
      h_5.push(g_iEG0);
      h_5.push(g_iEG1);
      h_5.push(g_iEG2);
      g_ENT=h_5;
   }
}
void Part2()
{
   g_csec=b_csec;
   g_kC=EQ(g_csec,60.0) ? 0.0 : (EQ(g_csec,300.0) ? 1.0 : (EQ(g_csec,900.0) ? 2.0 : (EQ(g_csec,3600.0) ? 3.0 : (EQ(g_csec,14400.0) ? 4.0 : (EQ(g_csec,86400.0) ? 5.0 : (EQ(g_csec,604800.0) ? 6.0 : -1.0))))));
   g_iMode=g_iBig || g_iStk;
   g_tapOn=g_tpOn || g_orOn;
   g_kG=g_dStudy ? (((g_kC >= 0.0) && (g_kC <= 3.0)) ? (g_kC + 2.0) : g_kC) : ((g_iLegTf == "Chart") ? g_kC : ((g_iLegTf == "5m") ? 1.0 : ((g_iLegTf == "15m") ? 2.0 : ((g_iLegTf == "1h") ? 3.0 : ((g_iLegTf == "4h") ? 4.0 : ((g_iLegTf == "1D") ? 5.0 : 6.0))))));
   g_kB=(g_kG <= 2.0) ? 0.0 : (g_kG - 2.0);
   g_nL=MathMax(0.0,g_kC - g_kB);
   if (b_index==0) {
      if (g_kC < 0.0) {
         RtErr("SMC Fractal Strategy: use a 1m, 5m, 15m, 1h, 4h, 1D or 1W chart.");
      }
      if (g_kG < g_kC) {
         RtErr("SMC Fractal Strategy: the leg timeframe cannot be below the chart timeframe.");
      }
      if (!g_iFvg && !g_iOb) {
         RtErr("SMC Fractal Strategy: switch on 'POI: FVG' or 'POI: order block' (or both).");
      }
      if (g_kzOn && !(((g_kzAs || g_kzLo) || g_kzNw) || g_kzLc)) {
         RtErr("SMC Fractal Strategy: tick at least one kill zone.");
      }
      if (g_vwOn && (g_kG > 3.0)) {
         RtErr("SMC Fractal Strategy: the VWAP filter needs a leg timeframe of 1h or lower.");
      }
      if (g_tapOn && ((g_kG < 1.0) || (g_kG > 2.0))) {
         RtErr("SMC Fractal Strategy: entries H and I (tap candle) need a leg timeframe of 5m or 15m.");
      }
   }
   g_PB1=g_pbR1 || g_pbR2;
   if (b_index==0) {
      g_tkU=SUp(b_sym);
   }
   if (b_index==0) {
      g_PIP=GT(g_iPip,0.0) ? g_iPip : ((SHas(g_tkU, "XAU") || SHas(g_tkU, "GOLD")) ? 0.1 : ((SHas(g_tkU, "XAG") || SHas(g_tkU, "SILVER")) ? 0.01 : (SHas(g_tkU, "BTC") ? 1.0 : (SHas(g_tkU, "ETH") ? 0.1 : ((b_symtype == "forex") ? (SHas(g_tkU, "JPY") ? 0.01 : 0.0001) : (b_tick * 10.0))))));
   }
   if (b_index==0) {
      g_TGL=(g_iTgL == "Lower leg") ? 2.0 : ((g_iTgL == "Middle leg") ? 1.0 : 0.0);
   }
   if (b_index==0) {
      g_TGM=(g_iTgM == "Structure") ? 0.0 : ((g_iTgM == "R multiple") ? 1.0 : 2.0);
   }
   g_nReq=(g_nL == 0.0) ? 100.0 : (EQ(g_iLtN,0.0) ? 200000.0 : g_iLtN);
   g_tfL=(g_nL == 0.0) ? b_per : ((g_kB == 0.0) ? "1" : ((g_kB == 1.0) ? "5" : ((g_kB == 2.0) ? "15" : ((g_kB == 3.0) ? "60" : "240"))));
   FeedLtf(g_tfL, g_uO, g_uH, g_uL, g_uC, g_uE, g_uV);
   if (b_index==0) {
      g_lenB=TfSecs(g_tfL) * 1000.0;
   }
   if (b_index==0) {
      g_lenM=(g_kC > 0.0) ? (TfSecs(f_tfS(g_kC - 1.0)) * 1000.0) : g_lenB;
   }
   if (b_index==0) {
      g_rat=TrI(Div(g_lenM,g_lenB));
   }
   if (b_index==0) {
      g_ck0=b_time;
   }
   if (b_index==0) {
      g_ck1=NA;
   }
   if (b_index==0) {
      g_goB=GT(g_iCbN,0.0) ? Mx(0.0,b_last - g_iCbN) : 0.0;
   }
   if (b_index==0) {
      g_full=false;
   }
   if (b_index==0) {
      g_EN=NewArr_Eng(0,NULL);
   }
   if (b_index==0) {
      g_AG=NewArr_Ag(0,NULL);
   }
}
void Part3()
{
   if (b_index==0) {
      g_ZT=NewArr_ZS(0,NULL);
   }
   if (b_index==0) {
      g_LG=New_Lg_1(NewArrD(0,NA), NewArrD(0,NA));
   }
   if (b_index==0) {
      g_RC=NewArr_Rc(0,NULL);
   }
   if (b_index==0) {
      g_EV=NewArr_Ev(0,NULL);
   }
   if (b_index==0) {
      g_MQ=NewArr_Iv(0,NULL);
   }
   g_zAll=g_iEC || g_iEF;
   if (b_index==0) {
      ArrD *h_6=NewArrD(0,NA);
      h_6.push(0.0);
      g_UID=h_6;
   }
   if (b_index==0) {
      g_SPR=NewArr_Rc(0,NULL);
   }
   if (b_index==0) {
      g_OF=f_ofNew();
   }
   if (b_index==0) {
      g_TQ=NewArr_Zn(0,NULL);
   }
   if (b_index==0) {
      g_TQp=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_cbT=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_cbH=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_cbL=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_xEq=bk.cap;
   }
   if (b_index==0) {
      g_xEqHi=bk.cap;
   }
   if (b_index==0) {
      g_xRisk=0.0;
   }
   if (b_index==0) {
      g_xFlBlk=false;
   }
   if (b_index==0) {
      g_xNcQ=-1.0;
   }
   if (bk.NClosed() != g_xNcQ) {
      g_xNcQ=bk.NClosed();
      g_xEq=bk.cap + bk.net;
      g_xEqHi=MathMax(g_xEqHi,g_xEq);
      g_xRisk=(g_xRkM == "Fixed amount") ? g_xRkA : ((g_xEq * g_xRkP) / 100.0);
      if (g_xFlOn) {
         double cu=g_xEq - ((bk.cap - g_xFlMost) + ((g_xFlLock / 100.0) * MathMax(0.0,g_xEqHi - bk.cap)));
         g_xFlBlk=LE(cu,0.0);
         g_xRisk=Mn(g_xRisk,(Mx(0.0,cu) * g_xFlPct) / 100.0);
      }
   }
   if (b_index==0) {
      g_xNc=0.0;
   }
}
void Part4()
{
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
      g_xPsDay=false;
   }
   if (b_index==0) {
      g_xDay0=bk.cap;
   }
   if (b_index==0) {
      g_xDkL=NA;
   }
   g_xDlBlk=false;
   if (g_xPsOn || g_xDlOn) {
      double xDk=TrI((b_time + 19800000.0) / 86400000.0);
      if (IsNa(g_xDkL) || NQ(xDk,g_xDkL)) {
         g_xDkL=xDk;
         g_xDay0=g_xEq;
         g_xPauseToday=false;
         double dw=Cal_dayofweek(b_time,g_IST);
         bool wkd=NQ(dw,7.0) && NQ(dw,1.0);
         g_xPsDay=GT(g_xPause,0.0);
         if (GT(g_xPause,0.0) && wkd) {
            g_xPause-=1.0;
         }
      }
      if (g_xPsOn && (bk.NClosed() > g_xNc)) {
         double w_78=g_xNc, e_76=bk.NClosed() - 1.0, q_77=(w_78<=e_76 ? 1.0 : -1.0);
         for (double i=w_78; q_77>0.0 ? i<=e_76 : i>=e_76; i+=q_77) {
            double pr=bk.C_profit(i);
            if (!g_xPauseToday && !g_xPsDay) {
               if (LT(pr,0.0)) {
                  g_xRun+=1.0;
                  if (GE(g_xRun,g_xPsN)) {
                     g_xPauseToday=true;
                     g_xPause=g_xPsD;
                     g_xRun=0.0;
                  }
               } else if (GT(pr,0.0)) {
                  g_xRun=0.0;
               }
            }
         }
         g_xNc=bk.NClosed();
      }
      g_xDlBlk=g_xDlOn && LE(g_xEq - g_xDay0,-g_xDlA);
   }
   if (b_index==0) {
      g_xFcM=f_xMin(g_xFcT);
   }
   if (b_index==0) {
      g_xPc=NA;
   }
   g_xFc=false;
   if (g_xFcOn) {
      if (GE(g_xFcM,0.0) && !IsNa(b_tclose)) {
         double f1=((TrI((b_tclose + 19800000.0) / 86400000.0) * 86400000.0) - 19800000.0) + (g_xFcM * 60000.0);
         double f0=GT(f1,b_tclose) ? (f1 - 86400000.0) : f1;
         g_xFc=GT(f0,IsNa(g_xPc) ? b_time : g_xPc);
      }
      g_xPc=b_tclose;
   }
   if (b_index==0) {
      g_xFrM=f_xMin(g_xFriT);
   }
}
void Part5()
{
   g_xFri=(((g_xFriOn && GE(g_xFrM,0.0)) && !IsNa(b_tclose)) && EQ(Cal_dayofweek(b_tclose,g_NY),6.0)) && GE((Cal_hour(b_tclose,g_NY) * 60.0) + Cal_minute(b_tclose,g_NY),g_xFrM);
   g_xPsBlk=g_xPauseToday || g_xPsDay;
   g_kzM=(!g_kzOn || IsNa(b_tclose)) || f_kz(b_tclose);
   g_kzL=g_kzM;
   if (!g_kzL && GT(g_csec,3600.0)) {
      double w_81=1.0, e_79=Mn(23.0,TrI(g_csec / 3600.0) - 1.0), q_80=(w_81<=e_79 ? 1.0 : -1.0);
      for (double h=w_81; q_80>0.0 ? h<=e_79 : h>=e_79; h+=q_80) {
         if (f_kz(b_tclose + (h * 3600000.0))) {
            g_kzL=true;
         }
      }
   }
   g_xKz=(g_kzOn && g_kzEnd) && !g_kzL;
   g_xBlk=(((g_xFlBlk || g_xDlBlk) || g_xPsBlk) || g_xFc) || g_xFri;
   if (b_index==0) {
      g_xTagB=SSub(g_xWhTag, 0.0, Mn(7.0,SLen(g_xWhTag)));
   }
   if (b_index==0) {
      g_pC1=NA;
   }
   if (b_index==0) {
      g_pT1=NA;
   }
   if (b_index==0) {
      g_pS1=true;
   }
   if (b_index==0) {
      g_dA0=NA;
   }
   if (b_index==0) {
      g_nP=0.0;
   }
   if (b_index==0) {
      g_nS=0.0;
   }
   if (b_index==0) {
      g_cS=NA;
   }
   g_run=GE(b_index,g_goB);
   if (g_run) {
      if (EQ(b_index,g_goB)) {
         g_EN.clear();
         g_AG.clear();
         g_ZT.clear();
         for (double k=0.0; k<=7.0; k++) {
            g_EN.push(New_Eng_1(k, NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), f_swNew(), f_swNew(), (k >= g_kG) && (g_iMode || ((k == g_kG) && (g_dInt || g_dInn))), New_SwingTracker_2(), New_SwingTracker_2(), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), NewArrD(0,NA), New_Tier_1(New_TLvl_1(), New_TLvl_1()), New_Tier_1(New_TLvl_1(), New_TLvl_1()), NewArr_Iv(0,NULL)));
            g_AG.push(New_Ag_1());
            g_ZT.push(New_ZS_1(NewArr_Zn(0,NULL), NewArr_Zn(0,NULL)));
         }
         g_LG=New_Lg_1(NewArrD(0,NA), NewArrD(0,NA));
         g_OF=f_ofNew();
         g_RC.clear();
         g_full=false;
         g_pS1=b_index == 0.0;
      }
      for (int j_82=0; j_82<g_RC.n; j_82++) {
         Rc *r=g_RC.at(j_82);
         r.dNow=false;
      }
      g_TQ.clear();
      g_TQp.clear();
      if ((g_dStudy || g_dInt) || g_dInn) {
         g_cbT.push(b_time);
         g_cbH.push(b_high);
         g_cbL.push(b_low);
         double cbN=g_cbT.size();
         if (cbN > 9000.0) {
            g_cbT=g_cbT.slice(cbN - 7000.0, cbN).copy();
            g_cbH=g_cbH.slice(cbN - 7000.0, cbN).copy();
            g_cbL=g_cbL.slice(cbN - 7000.0, cbN).copy();
         }
      }
      double mS=((g_nL == 0.0) || (g_uC==NULL)) ? 0.0 : g_uC.size();
      if (!g_full) {
         if ((g_nL == 0.0) || ((mS > 0.0) ? (g_pS1 || LE(g_uE.first() - g_lenB,b_time)) : GE(b_index,b_last - Div(g_nReq * g_lenB,g_csec * 1000.0)))) {
            g_full=true;
            f_lgUpd();
            Eng *g=g_EN.get(g_kG);
            g.ch=false;
            if (NQ(g_LG.d,0.0) && LT(g_LG.XB,g.n)) {
               ArrD *w=Pick_ArrD(EQ(g_LG.d,1.0),g.bL,g.bH);
               ArrD *v=w.slice((g_LG.XB + 1.0) - g.off, (g.n + 1.0) - g.off);
               g_LG.rx=EQ(g_LG.d,1.0) ? v.vmin() : v.vmax();
            }
         }
         g_pS1=mS > 0.0;
      }
      Ag *a1=g_AG.get(g_kC + 1.0);
      if ((IsNa(a1.cl) || GE(b_time,a1.cl)) || ((g_kC == 5.0) && GE(b_time,g_AG.get(7.0).cl))) {
         bool any=false;
         double k_=g_kC + 1.0;
         while (k_ <= 7.0) {
            Ag *a=g_AG.get(k_);
            bool ov=IsNa(a.cl) || GE(b_time,a.cl);
            if (ov) {
               string tf=(k_ == 7.0) ? "M" : f_tfS(k_);
               double st=Nz(TfOpen(tf),a.st);
               a.cl=TfClose(tf);
               if ((a.op && !IsNa(a.st)) && NQ(st,a.st)) {
                  f_agEnd(k_, g_pC1, g_pT1);
                  any=true;
               }
               a.st=st;
            }
            k_+=(ov || (k_ == 6.0)) ? 1.0 : 8.0;
         }
         if (any && g_full) {
            f_group();
         }
      }
      bool own=g_full;
      if (g_full && (mS > 0.0)) {
         if (IsNa(g_dA0)) {
            g_dA0=b_time;
         }
         Eng *e=g_EN.get(g_kB);
         if (e.bH.size() > 12000.0) {
            f_trim(e);
         }
         double i_=e.bH.size();
         e.bO.concat(g_uO);
         e.bH.concat(g_uH);
         e.bL.concat(g_uL);
         e.bC.concat(g_uC);
         e.bT.concat(g_uE);
         if (g_tpOn && (g_kB == 0.0)) {
            g_OF.fH.concat(g_uH);
            g_OF.fL.concat(g_uL);
            g_OF.fV.concat(g_uV);
         }
         g_LG.pn=i_;
         own=f_low(e, i_, (i_ + mS) - 1.0);
      }
      if (own) {
         f_path(g_EN.get(g_kB), -1.0, -1.0, b_high, b_low, b_tclose);
      }
      if (g_kC >= g_kB) {
         f_comp(g_kC, b_open, b_high, b_low, b_close, b_time, b_tclose, a1.st, Nz(b_vol,0.0));
      }
      f_fold(a1, b_open, b_high, b_low, Nz(b_vol,0.0));
      if (g_kC == 5.0) {
         f_fold(g_AG.get(7.0), b_open, b_high, b_low, Nz(b_vol,0.0));
      }
      if ((GE(b_tclose,a1.cl) || (g_kC == 5.0)) || SesLast()) {
         double k_2=g_kC + 1.0;
         while (k_2 <= 7.0) {
            bool ov_=GE(b_tclose,g_AG.get(k_2).cl) || (SesLast() && (k_2 <= 5.0));
            if (ov_) {
               f_agEnd(k_2, b_close, b_tclose);
            }
            k_2+=(ov_ || (k_2 == 6.0)) ? 1.0 : 8.0;
         }
      }
      if (g_full) {
         f_group();
      }
      g_pC1=b_close;
      g_pT1=b_tclose;
      if (g_full && (mS > 0.0)) {
         g_cS=Nz(g_cS,b_time);
         g_nS+=1.0;
      } else {
         g_nP+=1.0;
      }
   }
}
void Part6()
{
   if (b_index==0) {
      g_WO=NewArr_Od(0,NULL);
   }
   if (b_index==0) {
      g_TRS=NewArr_Tr(0,NULL);
   }
   if (b_index==0) {
      g_nOp=0.0;
   }
   g_LIVE=b_index >= b_last;
   if (b_index==0) {
      g_CV=NewArr_Od(0,NULL);
   }
   if (b_index==0) {
      g_WK=NewArr_Od(0,NULL);
   }
   if (b_index==0) {
      g_xNcF=0.0;
   }
   if (b_index==0) {
      g_xSer=0.0;
   }
   if (b_index==0) {
      g_xFills=0.0;
   }
   g_vwB=!g_vwOn || (LT(g_OF.n - g_OF.bU,g_vwN) && EQ(g_OF.wS,1.0));
   g_vwS=!g_vwOn || (LT(g_OF.n - g_OF.bD,g_vwN) && EQ(g_OF.wS,-1.0));
   g_gPend=g_run && g_EN.get(g_kG).pend;
   if (g_run && (((((((((g_RC.size() > 0.0) || (g_WO.size() > 0.0)) || (g_WK.size() > 0.0)) || (g_TQ.size() > 0.0)) || (g_nOp > 0.0)) || (bk.NOpen() > 0.0)) || (bk.NClosed() > g_xNcF)) || ((g_iEA || g_iEG0) && NQ(g_LG.d,0.0))) || g_LIVE)) {
      ArrS *oIds=NewArrS(0,"");
      if (bk.NOpen() > 0.0) {
         double w_103=0.0, e_101=bk.NOpen() - 1.0, q_102=(w_103<=e_101 ? 1.0 : -1.0);
         for (double i_2=w_103; q_102>0.0 ? i_2<=e_101 : i_2>=e_101; i_2+=q_102) {
            oIds.push(bk.O_entry_id(i_2));
         }
      }
      ArrS *nId=NewArrS(0,"");
      ArrD *nPx=NewArrD(0,NA);
      ArrD *nEn=NewArrD(0,NA);
      if (bk.NClosed() > g_xNcF) {
         double w_106=g_xNcF, e_104=bk.NClosed() - 1.0, q_105=(w_106<=e_104 ? 1.0 : -1.0);
         for (double i_3=w_106; q_105>0.0 ? i_3<=e_104 : i_3>=e_104; i_3+=q_105) {
            nId.push(bk.C_entry_id(i_3));
            nPx.push(bk.C_exit_price(i_3));
            nEn.push(bk.C_entry_price(i_3));
         }
         g_xNcF=bk.NClosed();
      }
      if (g_WO.size() > 0.0) {
         double w_109=g_WO.size() - 1.0, e_107=0.0, q_108=(w_109<=e_107 ? 1.0 : -1.0);
         for (double i_4=w_109; q_108>0.0 ? i_4<=e_107 : i_4>=e_107; i_4+=q_108) {
            Od *o=g_WO.get(i_4);
            bool fm=oIds.includes(o.id) || nId.includes(o.id);
            bool fp=o.hasP && (oIds.includes(o.id + "p") || nId.includes(o.id + "p"));
            if (fm || fp) {
               if (EQ(o.leg,g_LG.uid) && g_LG.wk) {
                  g_LG.wU=true;
               }
               if (EQ(o.kind,0.0)) {
                  Rc *r_=o.rc;
                  if (r_.gz.size() > 1.0) {
                     Arr_Zn *a_110=r_.gz;
                     for (int j_111=0; j_111<a_110.n; j_111++) {
                        Zn *z=a_110.at(j_111);
                        z.fU=true;
                        z.oU=true;
                     }
                  }
                  if (r_.on) {
                     m_Rc_rOff(r_);
                  }
                  if (EQ(r_.src,2.0)) {
                     if (EQ(r_.leg,g_LG.uid)) {
                        g_LG.lnU=true;
                     }
                  } else if (EQ(r_.src,0.0)) {
                     r_.zn.fU=true;
                  } else {
                     r_.zn.oU=true;
                  }
               } else if (EQ(o.kind,1.0)) {
                  if (EQ(o.part,0.0)) {
                     o.zn.fU=true;
                  } else {
                     o.zn.oU=true;
                  }
               } else if (EQ(o.kind,3.0)) {
                  o.zn.tU=true;
                  if (EQ(o.part,0.0)) {
                     o.zn.fU=true;
                  } else {
                     o.zn.oU=true;
                  }
                  for (int j_112=0; j_112<g_RC.n; j_112++) {
                     Rc *r_2=g_RC.at(j_112);
                     if ((r_2.on && EQ(r_2.src,o.part)) && EQ(r_2.zn.uid,o.zn.uid)) {
                        m_Rc_rOff(r_2);
                     }
                  }
               } else if (EQ(o.leg,g_LG.uid)) {
                  g_LG.g0U=true;
               }
               if (o.hasP && !fp) {
                  bk.Cancel(o.id + "p");
                  bk.Cancel(o.id + "px");
               }
               if (!fm) {
                  bk.Cancel(o.id);
                  bk.Cancel(o.id + "x");
               }
               double px=f_epx(fm ? o.id : (o.id + "p"), nId, nEn);
               Tr *t=New_Tr_1(o.id, o.d, px, o.sl, o.tp, fp ? o.tpP : NA, MathAbs(px - o.sl), o.tk, o.cls, b_index, b_time, o.txt, fm, fp, o.ts);
               g_TRS.push(t);
               g_nOp+=1.0;
               g_xFills+=1.0;
               g_WO.remove(i_4);
            }
         }
      }
      if (nId.size() > 0.0) {
         for (int j_113=0; j_113<g_TRS.n; j_113++) {
            Tr *t_=g_TRS.at(j_113);
            if (t_.m || t_.p) {
               double j=nId.indexof(t_.id);
               if ((j >= 0.0) && t_.m) {
                  t_.m=false;
                  t_.xp=nPx.get(j);
               }
               if (t_.p && nId.includes(t_.id + "p")) {
                  t_.p=false;
               }
               if (!(t_.m) && !(t_.p)) {
                  g_nOp-=1.0;
               }
            }
         }
      }
      if (g_nOp > 0.0) {
         for (int j_114=0; j_114<g_TRS.n; j_114++) {
            Tr *t_2=g_TRS.at(j_114);
            if (t_2.m || t_2.p) {
               double ns=t_2.sl;
               if (GT(b_index,t_2.bar)) {
                  t_2.mfe=IsNa(t_2.mfe) ? (EQ(t_2.d,1.0) ? b_high : b_low) : (EQ(t_2.d,1.0) ? Mx(t_2.mfe,b_high) : Mn(t_2.mfe,b_low));
                  if (((g_iBeOn && !(t_2.be)) && GE((t_2.mfe - t_2.en) * t_2.d,g_iBeR * t_2.rk)) && GT((b_close - t_2.en) * t_2.d,0.0)) {
                     t_2.be=true;
                     double b=RTick(t_2.en);
                     if (GT((b - ns) * t_2.d,0.0)) {
                        ns=b;
                     }
                  }
               }
               if (g_iTrOn && GE(t_2.tk,0.0)) {
                  Eng *e_=g_EN.get(t_2.tk);
                  double sw=EQ(t_2.d,1.0) ? e_.swL : e_.swH;
                  double swt=EQ(t_2.d,1.0) ? e_.swLt : e_.swHt;
                  if (!IsNa(sw) && GT(swt,t_2.t0)) {
                     double c2=RTick(sw - (t_2.d * f_buf(sw)));
                     if (GT((c2 - ns) * t_2.d,0.0) && GT((b_close - c2) * t_2.d,0.0)) {
                        ns=c2;
                     }
                  }
               }
               if (NQ(ns,t_2.sl)) {
                  t_2.sl=ns;
                  if (t_2.m) {
                     bk.Exit(t_2.id + "x",t_2.id,ns,t_2.tp);
                  }
                  if (t_2.p) {
                     bk.Exit(t_2.id + "px",t_2.id + "p",ns,t_2.tpP);
                  }
               }
               if (g_LIVE) {
               }
            }
         }
      }
      if (g_TRS.size() > 40.0) {
         for (int j_115=0; j_115<g_TRS.n; j_115++) {
            double i_5=j_115;
            Tr *t_3=g_TRS.at(j_115);
            if (!(t_3.m) && !(t_3.p)) {
               g_TRS.remove(i_5);
               break;
            }
         }
      }
      if ((g_WO.size() + g_WK.size()) > 0.0) {
         Arr_Od *a_116=g_WO.copy().concat(g_WK);
         for (int j_117=0; j_117<a_116.n; j_117++) {
            Od *o_=a_116.at(j_117);
            if (((o_.vb && (EQ(o_.d,1.0) ? LE(b_low,o_.en) : GE(b_high,o_.en))) || (o_.fx && (EQ(o_.d,1.0) ? GE(b_high,o_.tp) : LE(b_low,o_.tp)))) || LE((b_close - o_.sl) * o_.d,0.0)) {
               if (EQ(o_.kind,0.0)) {
                  o_.rc.spt.set(o_.ty, true);
               } else if (EQ(o_.kind,1.0)) {
                  if (EQ(o_.part,0.0)) {
                     o_.zn.aS=true;
                  } else {
                     o_.zn.aO=true;
                  }
               } else if (EQ(o_.kind,2.0) && EQ(o_.leg,g_LG.uid)) {
                  g_LG.g0S=true;
               }
            }
         }
      }
      Arr_Od *CA=NewArr_Od(0,NULL);
      g_CV.clear();
      if (((NQ(g_LG.d,0.0) && !g_gPend) && !g_xBlk) && !(g_LG.wk && g_LG.wU)) {
         for (int j_118=0; j_118<g_RC.n; j_118++) {
            Rc *r_3=g_RC.at(j_118);
            if (r_3.on) {
               double bt=-1.0;
               double bd=NA;
               double ben=NA;
               double bsl=NA;
               double btp=NA;
               bool bfx=false;
               for (double ty=1.0; ty<=8.0; ty++) {
                  if ((ty != 6.0) && g_ENT.get(ty)) {
                     bool ok=false;
                     double en=NA;
                     double sl=NA;
                     double tp=NA;
                     bool fx=false;
                     f_ordR(r_3, ty, ok, en, sl, tp, fx);
                     if (ok) {
                        double ds=(ty == 3.0) ? 0.0 : MathAbs(en - b_close);
                        if (IsNa(bd) || LT(ds,bd)) {
                           bt=ty;
                           bd=ds;
                           ben=en;
                           bsl=sl;
                           btp=tp;
                           bfx=fx;
                        }
                     }
                  }
               }
               if (bt >= 0.0) {
                  bool vk=EQ(r_3.d,1.0) ? g_vwB : g_vwS;
                  Od *oc=New_Od_1((g_TYN.get(bt) + "-") + TS(r_3.uid), 0.0, r_3, r_3.zn, r_3.src, r_3.leg, bt, r_3.d, ben, bsl, btp, bfx, r_3.zk, EQ(g_LVT.get(bt),1.0) ? r_3.k1 : r_3.k2, (((EQ(r_3.d,1.0) ? "BUY " : "SELL ") + g_TYN.get(bt)) + " | ") + f_rTx(r_3), EQ(g_LVT.get(bt),1.0) ? r_3.tc : r_3.tc2);
                  if (vk) {
                     CA.push(oc);
                  } else {
                     oc.vb=g_kzL;
                     g_CV.push(oc);
                  }
               }
            }
         }
         if (g_TQ.size() > 0.0) {
            bool tok=false;
            double ten=NA;
            double tsl=NA;
            double ttp=NA;
            bool tfx=false;
            Zn *tz=NULL;
            double tpt=NA;
            bool tH=false;
            bool tI=false;
            f_ordT(tok, ten, tsl, ttp, tfx, tz, tpt, tH, tI);
            if (tok) {
               string ts=((g_TFN.get(g_kG) + (EQ(tpt,1.0) ? " OB tap: " : " FVG tap: ")) + ((tH && tI) ? "thin prints + opening range" : (tH ? "thin prints" : "opening range"))) + " + day POC";
               Rc *tr=New_Rc_2(false, tpt, tz, g_kG, g_LG.d, g_kG);
               f_sigBox(tr);
               CA.push(New_Od_2((tH ? "H-" : "I-") + TS(tz.uid), 3.0, tr, tz, tpt, g_LG.uid, tH ? 9.0 : 10.0, g_LG.d, ten, tsl, ttp, tfx, g_kG, Mx(g_ALN.get(g_kG),g_kB), ((EQ(g_LG.d,1.0) ? "BUY " : "SELL ") + (tH ? "H | " : "I | ")) + ts));
            }
         }
         if (g_iEA) {
            bool aok=false;
            double aen=NA;
            double asl=NA;
            double atp=NA;
            bool afx=false;
            Zn *az=NULL;
            double ap=NA;
            f_ordA(aok, aen, asl, atp, afx, az, ap);
            if (aok) {
               CA.push(New_Od_2(("A-" + TS(az.uid)) + (EQ(ap,0.0) ? "f" : "o"), 1.0, NULL, az, ap, g_LG.uid, 0.0, g_LG.d, aen, asl, atp, afx, az.k, Mx(g_ALN.get(az.k),g_kB), ((EQ(g_LG.d,1.0) ? "BUY A | " : "SELL A | ") + g_TFN.get(az.k)) + (EQ(ap,1.0) ? " OB" : " FVG")));
            }
         }
         if (((g_iEG0 && !(g_LG.wk)) && !(g_LG.g0U)) && !(g_LG.g0S)) {
            double gsl=g_LG.S - (g_LG.d * f_buf(g_LG.S));
            bool gok=false;
            double gen=NA;
            double gsl2=NA;
            double gtp=NA;
            bool gfx=false;
            f_fin(g_LG.d, Div((g_iRR * gsl) + g_LG.T,g_iRR + 1.0), gsl, g_LG.T, g_LG.Tf, gok, gen, gsl2, gtp, gfx);
            if (gok) {
               CA.push(New_Od_2("G0-" + TS(g_LG.uid), 2.0, NULL, NULL, -1.0, g_LG.uid, 6.0, g_LG.d, gen, gsl2, gtp, gfx, g_kG, Mx(g_ALN.get(g_kG),g_kB), ((EQ(g_LG.d,1.0) ? "BUY G | " : "SELL G | ") + g_TFN.get(g_kG)) + " leg"));
            }
         }
      }
      double pos=bk.Pos();
      double pd=(pos > 0.0) ? 1.0 : ((pos < 0.0) ? -1.0 : 0.0);
      double keepD=0.0;
      bool doRev=false;
      if (CA.size() > 0.0) {
         if (pd == 0.0) {
            double bd_=NA;
            for (int j_119=0; j_119<CA.n; j_119++) {
               Od *o_2=CA.at(j_119);
               double ds_=f_dst(o_2);
               if (IsNa(bd_) || LT(ds_,bd_)) {
                  bd_=ds_;
                  keepD=o_2.d;
               }
            }
         } else {
            keepD=pd;
            for (int j_120=0; j_120<CA.n; j_120++) {
               Od *o_3=CA.at(j_120);
               if ((g_xRev && g_kzL) && EQ(o_3.d,-pd)) {
                  keepD=-pd;
                  doRev=true;
               }
            }
         }
      }
      ArrD *busy=NewArrD(0,NA);
      if ((g_nOp > 0.0) && !doRev) {
         for (int j_121=0; j_121<g_TRS.n; j_121++) {
            Tr *t_4=g_TRS.at(j_121);
            if (t_4.m || t_4.p) {
               busy.push(t_4.cls);
            }
         }
      }
      Arr_Od *WA=NewArr_Od(0,NULL);
      for (int j_122=0; j_122<CA.n; j_122++) {
         Od *o_4=CA.at(j_122);
         if (EQ(o_4.d,keepD) && (g_iMulti ? !(busy.includes(o_4.cls)) : ((pd == 0.0) || doRev))) {
            double ci=-1.0;
            for (int j_123=0; j_123<WA.n; j_123++) {
               double j_=j_123;
               Od *w_=WA.at(j_123);
               if ((!g_iMulti || g_LG.wk) || EQ(w_.cls,o_4.cls)) {
                  ci=j_;
               }
            }
            if (ci < 0.0) {
               WA.push(o_4);
            } else {
               Od *w_2=WA.get(ci);
               if (LT(f_dst(o_4),f_dst(w_2))) {
                  WA.set(ci, o_4);
               }
            }
         }
      }
      g_WK.clear();
      if (!g_kzL) {
         g_WK=WA;
         WA=NewArr_Od(0,NULL);
      }
      g_WK.concat(g_CV);
      if ((bk.NOpen() > 0.0) && (((g_xFc || g_xFri) || g_xKz) || doRev)) {
         ArrS *cIds=NULL;
         ArrD *cDs=NULL;
         f_openIds(cIds, cDs);
         for (int j_124=0; j_124<cIds.n; j_124++) {
            string id=cIds.at(j_124);
            bk.Close(id,g_xFc ? "Time flat" : (g_xFri ? "Weekend" : (g_xKz ? "Kill zone end" : "Reverse")));
         }
      }
      ArrS *kIds=NewArrS(0,"");
      for (int j_125=0; j_125<WA.n; j_125++) {
         Od *w_3=WA.at(j_125);
         kIds.push(w_3.id);
      }
      if (g_WO.size() > 0.0) {
         double w_128=g_WO.size() - 1.0, e_126=0.0, q_127=(w_128<=e_126 ? 1.0 : -1.0);
         for (double i_6=w_128; q_127>0.0 ? i_6<=e_126 : i_6>=e_126; i_6+=q_127) {
            Od *o_5=g_WO.get(i_6);
            if (!(kIds.includes(o_5.id))) {
               bk.Cancel(o_5.id);
               bk.Cancel(o_5.id + "x");
               bk.Cancel(o_5.id + "p");
               bk.Cancel(o_5.id + "px");
               g_WO.remove(i_6);
            }
         }
      }
      double qs=g_xStep * g_xCs;
      for (int j_129=0; j_129<WA.n; j_129++) {
         Od *w_4=WA.at(j_129);
         double rk=MathAbs(w_4.en - w_4.sl);
         double q=MathFloor(Div(Div(g_xRisk,rk * b_fx),qs)) * qs;
         if (GT(g_xLev,0.0)) {
            q=Mn(q,MathFloor(Div(Div(g_xEq * g_xLev,w_4.en * b_fx),qs)) * qs);
         }
         double li=-1.0;
         for (int j_130=0; j_130<g_WO.n; j_130++) {
            double j_3=j_130;
            Od *o_6=g_WO.at(j_130);
            if (o_6.id == w_4.id) {
               li=j_3;
            }
         }
         bool hadP=(li >= 0.0) && g_WO.get(li).hasP;
         double tpP=RTick(w_4.en + ((w_4.d * g_iPcR) * rk));
         double qa=g_iPcOn ? (MathFloor(Div((q * g_iPcP) / 100.0,qs)) * qs) : 0.0;
         if (LT(qa,qs) || LE((w_4.tp - tpP) * w_4.d,0.0)) {
            qa=0.0;
         }
         double qb=q - qa;
         if (GE(qb,qs)) {
            double lim=(EQ(w_4.ty,3.0) || GE(w_4.ty,9.0)) ? NA : w_4.en;
            double w_133=0.0, e_131=GT(qa,0.0) ? 1.0 : 0.0, q_132=(w_133<=e_131 ? 1.0 : -1.0);
            for (double pp=w_133; q_132>0.0 ? pp<=e_131 : pp>=e_131; pp+=q_132) {
               string id_=w_4.id + ((pp == 1.0) ? "p" : "");
               double qq=(pp == 1.0) ? qa : qb;
               double tt=(pp == 1.0) ? tpP : w_4.tp;
               bk.Entry(id_,EQ(w_4.d,1.0) ? 1.0 : -1.0,qq,lim,NA);
               bk.Exit(id_ + "x",id_,w_4.sl,tt);
            }
            if (hadP && EQ(qa,0.0)) {
               bk.Cancel(w_4.id + "p");
               bk.Cancel(w_4.id + "px");
            }
            w_4.hasP=GT(qa,0.0);
            w_4.tpP=tpP;
            if (li < 0.0) {
               g_WO.push(w_4);
            } else {
               g_WO.set(li, w_4);
            }
         } else if (li >= 0.0) {
            bk.Cancel(w_4.id);
            bk.Cancel(w_4.id + "x");
            bk.Cancel(w_4.id + "p");
            bk.Cancel(w_4.id + "px");
            g_WO.remove(li);
         }
      }
   }
}
void PushHist()
{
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
}

//+------------------------------------------------------------------+
//| MT5: settings                                                    |
//+------------------------------------------------------------------+
void LoadInputs()
{
   g_iLegTf=Tx(In_iLegTf);
   g_iChkC=In_iChkC;
   g_iChkB=In_iChkB;
   g_iPct=In_iPct;
   g_altMode=In_altMode;
   g_pbR1=In_pbR1;
   g_pbR2=In_pbR2;
   g_pbR3=In_pbR3;
   g_dStudy=false;
   g_iWeak=In_iWeak;
   g_iLtN=0.0;
   g_iCbN=0.0;
   g_iRtS=In_iRtS;
   g_iRtN=In_iRtN;
   g_iFvg=In_iFvg;
   g_iOb=In_iOb;
   g_iZCap=(double)In_iZCap;
   g_iLine=In_iLine;
   g_iNear=In_iNear;
   g_iLqA=In_iLqA;
   g_iSwB=In_iSwB;
   g_iBig=In_iBig;
   g_iStk=In_iStk;
   g_iLnF=In_iLnF;
   g_iSg1=In_iSg1;
   g_iSg2=In_iSg2;
   g_iMulti=In_iMulti;
   g_vwOn=In_vwOn;
   g_vwN=(double)In_vwN;
   g_iEnd=In_iEnd;
   g_iEA=In_iEA;
   g_iEB=In_iEB;
   g_iEC=In_iEC;
   g_iED=In_iED;
   g_iEE=In_iEE;
   g_iEF=In_iEF;
   g_iEG0=In_iEG0;
   g_iEG1=In_iEG1;
   g_iEG2=In_iEG2;
   g_iASw=In_iASw;
   g_tpOn=In_tpOn;
   g_tpTh=In_tpTh;
   g_orOn=In_orOn;
   g_iBfU=Tx(In_iBfU);
   g_iBfV=In_iBfV;
   g_iPip=In_iPip;
   g_iTgL=Tx(In_iTgL);
   g_iTgM=Tx(In_iTgM);
   g_iRR=In_iRR;
   g_iMinR=In_iMinR;
   g_iBeOn=In_iBeOn;
   g_iBeR=In_iBeR;
   g_iPcOn=In_iPcOn;
   g_iPcP=In_iPcP;
   g_iPcR=In_iPcR;
   g_iTrOn=In_iTrOn;
   g_xRev=In_xRev;
   g_xFcOn=In_xFcOn;
   g_xFcT=In_xFcT;
   g_xFriOn=In_xFriOn;
   g_xFriT=In_xFriT;
   g_kzOn=In_kzOn;
   g_kzAs=In_kzAs;
   g_kzLo=In_kzLo;
   g_kzNw=In_kzNw;
   g_kzLc=In_kzLc;
   g_kzNy=In_kzNy;
   g_kzShift=(double)In_kzShift;
   g_kzEnd=In_kzEnd;
   g_xRkM=Tx(In_xRkM);
   g_xRkA=In_xRkA;
   g_xRkP=In_xRkP;
   g_xCs=g_contract;
   g_xStep=MathMax(In_xStep,g_volStep);
   g_xLev=In_xLev;
   g_xFlOn=In_xFlOn;
   g_xFlMost=In_xFlMost;
   g_xFlLock=In_xFlLock;
   g_xFlPct=In_xFlPct;
   g_xPsOn=In_xPsOn;
   g_xPsN=(double)In_xPsN;
   g_xPsD=(double)In_xPsD;
   g_xDlOn=In_xDlOn;
   g_xDlA=In_xDlA;
   g_xWhTag="";
   g_dLbl=false;
   g_dSig=false;
   g_dSigN=0.0;
   g_dRemN=0.0;
   g_dInt=false;
   g_dInn=false;
}
string CheckInputs()
{
   if (In_iPct<1.0 || In_iPct>99.0) return("Leg line (% of the leg): 1 to 99");
   if (In_iZCap<1.0 || In_iZCap>50.0) return("Zones kept per timeframe and side: 1 to 50");
   if (In_iNear<0.0 || In_iNear>50.0) return("'just before the line' (% of the leg): 0 to 50");
   if (In_vwN<1.0 || In_vwN>50.0) return("the bounce was within the last N candles: 1 to 50");
   if (In_iASw<0.0 || In_iASw>100.0) return("A: swing 'just beyond the POI' (% of the leg): 0 to 100");
   if (In_tpTh<1.0 || In_tpTh>50.0) return("thin prints: most volume at the extreme (%): 1 to 50");
   if (In_iBfV<0.0) return("Stop buffer: 0 or more");
   if (In_iPip<0.0) return("Pip size (0 = auto): 0 or more");
   if (In_iRR<0.1) return("R value: 0.1 or more");
   if (In_iMinR<0.0) return("Minimum R (0 = off): 0 or more");
   if (In_iBeR<0.1) return("at R: 0.1 or more");
   if (In_iPcP<1.0 || In_iPcP>99.0) return("close %: 1 to 99");
   if (In_iPcR<0.1) return("at R: 0.1 or more");
   if (In_kzShift<-1.0 || In_kzShift>1.0) return("hour shift (+ / - 1): -1 to 1");
   if (In_xRkA<0.01) return("amount: 0.01 or more");
   if (In_xRkP<0.01 || In_xRkP>100.0) return("% of equity: 0.01 to 100");
   if (In_xStep<1e-08) return("Lot step: 1e-08 or more");
   if (In_xLev<0.0) return("Max leverage (0 = no limit): 0 or more");
   if (In_xFlMost<0.0) return("most to lose: 0 or more");
   if (In_xFlLock<0.0 || In_xFlLock>100.0) return("lock % of the best profit: 0 to 100");
   if (In_xFlPct<0.1 || In_xFlPct>100.0) return("risk at most % of the cushion: 0.1 to 100");
   if (In_xPsN<1.0 || In_xPsN>50.0) return("losses in a row: 1 to 50");
   if (In_xPsD<1.0 || In_xPsD>60.0) return("pause days: 1 to 60");
   if (In_xDlA<1.0) return("amount: 1 or more");
   return("");
}

void ResetAll()
{
   g_iLegTf="";
   g_iChkC=false;
   g_iChkB=false;
   g_iPct=0.0;
   g_altMode=false;
   g_pbR1=false;
   g_pbR2=false;
   g_pbR3=false;
   g_dStudy=false;
   g_iWeak=false;
   g_iLtN=0.0;
   g_iCbN=0.0;
   g_iRtS=false;
   g_iRtN=false;
   g_iFvg=false;
   g_iOb=false;
   g_iZCap=0.0;
   g_iLine=false;
   g_iNear=0.0;
   g_iLqA=false;
   g_iSwB=false;
   g_iBig=false;
   g_iStk=false;
   g_iLnF=false;
   g_iSg1=false;
   g_iSg2=false;
   g_iMulti=false;
   g_vwOn=false;
   g_vwN=0.0;
   g_iEnd=false;
   g_iEA=false;
   g_iEB=false;
   g_iEC=false;
   g_iED=false;
   g_iEE=false;
   g_iEF=false;
   g_iEG0=false;
   g_iEG1=false;
   g_iEG2=false;
   g_iASw=0.0;
   g_tpOn=false;
   g_tpTh=0.0;
   g_orOn=false;
   g_iBfU="";
   g_iBfV=0.0;
   g_iPip=0.0;
   g_iTgL="";
   g_iTgM="";
   g_iRR=0.0;
   g_iMinR=0.0;
   g_iBeOn=false;
   g_iBeR=0.0;
   g_iPcOn=false;
   g_iPcP=0.0;
   g_iPcR=0.0;
   g_iTrOn=false;
   g_xRev=false;
   g_xFcOn=false;
   g_xFcT="";
   g_xFriOn=false;
   g_xFriT="";
   g_kzOn=false;
   g_kzAs=false;
   g_kzLo=false;
   g_kzNw=false;
   g_kzLc=false;
   g_kzNy=false;
   g_kzShift=0.0;
   g_kzEnd=false;
   g_xRkM="";
   g_xRkA=0.0;
   g_xRkP=0.0;
   g_xCs=0.0;
   g_xStep=0.0;
   g_xLev=0.0;
   g_xFlOn=false;
   g_xFlMost=0.0;
   g_xFlLock=0.0;
   g_xFlPct=0.0;
   g_xPsOn=false;
   g_xPsN=0.0;
   g_xPsD=0.0;
   g_xDlOn=false;
   g_xDlA=0.0;
   g_xWhTag="";
   g_dLbl=false;
   g_dSig=false;
   g_dSigN=0.0;
   g_dRemN=0.0;
   g_dInt=false;
   g_dInn=false;
   g_gA="";
   g_gB="";
   g_gC="";
   g_gD="";
   g_gE="";
   g_gF="";
   g_gG="";
   g_gH="";
   g_gI="";
   g_gJ="";
   g_gK="";
   g_gL="";
   g_NY="";
   g_IST="";
   g_TFN=NULL;
   g_ALN=NULL;
   g_TYN=NULL;
   g_LVT=NULL;
   g_ENT=NULL;
   g_csec=0.0;
   g_kC=0.0;
   g_iMode=false;
   g_tapOn=false;
   g_kG=0.0;
   g_kB=0.0;
   g_nL=0.0;
   g_PB1=false;
   g_tkU="";
   g_PIP=0.0;
   g_TGL=0.0;
   g_TGM=0.0;
   g_nReq=0.0;
   g_tfL="";
   g_uO=NULL;
   g_uH=NULL;
   g_uL=NULL;
   g_uC=NULL;
   g_uE=NULL;
   g_uV=NULL;
   g_lenB=0.0;
   g_lenM=0.0;
   g_rat=0.0;
   g_ck0=0.0;
   g_ck1=0.0;
   g_goB=0.0;
   g_full=false;
   g_EN=NULL;
   g_AG=NULL;
   g_ZT=NULL;
   g_LG=NULL;
   g_RC=NULL;
   g_EV=NULL;
   g_MQ=NULL;
   g_zAll=false;
   g_UID=NULL;
   g_SPR=NULL;
   g_OF=NULL;
   g_TQ=NULL;
   g_TQp=NULL;
   g_cbT=NULL;
   g_cbH=NULL;
   g_cbL=NULL;
   g_xEq=0.0;
   g_xEqHi=0.0;
   g_xRisk=0.0;
   g_xFlBlk=false;
   g_xNcQ=0.0;
   g_xNc=0.0;
   g_xRun=0.0;
   g_xPause=0.0;
   g_xPauseToday=false;
   g_xPsDay=false;
   g_xDay0=0.0;
   g_xDkL=0.0;
   g_xDlBlk=false;
   g_xFcM=0.0;
   g_xPc=0.0;
   g_xFc=false;
   g_xFrM=0.0;
   g_xFri=false;
   g_xPsBlk=false;
   g_kzM=false;
   g_kzL=false;
   g_xKz=false;
   g_xBlk=false;
   g_xTagB="";
   g_pC1=0.0;
   g_pT1=0.0;
   g_pS1=false;
   g_dA0=0.0;
   g_nP=0.0;
   g_nS=0.0;
   g_cS=0.0;
   g_run=false;
   g_WO=NULL;
   g_TRS=NULL;
   g_nOp=0.0;
   g_LIVE=false;
   g_CV=NULL;
   g_WK=NULL;
   g_xNcF=0.0;
   g_xSer=0.0;
   g_xFills=0.0;
   g_vwB=false;
   g_vwS=false;
   g_gPend=false;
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
