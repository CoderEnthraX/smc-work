//+------------------------------------------------------------------+
//| SMC OB + FVG EA - v1.0 (Dec 2026)                                 |
//| The TradingView strategy 'SMC Order Block + FVG Strategy v1.0'    |
//| for MetaTrader 5: the same rules and settings.                    |
//+------------------------------------------------------------------+

#property copyright "Punit"
#property version   "1.00"
#property description "SMC OB + FVG EA v1.0 - the rules of the TradingView strategy 'SMC Order Block + FVG Strategy v1.0' in MetaTrader 5."
#property description "Charts: M1 to W1. Hedging account. Test it on a demo account first."

#include <Trade\Trade.mqh>
#define NAME "SMC OB+FVG EA v1.0"
#define PYR 100

//---- choices
enum E_msSwTf
{
   E_msSwTf_0, // Auto - next timeframe up
   E_msSwTf_1, // 5 minutes
   E_msSwTf_2, // 15 minutes
   E_msSwTf_3, // 1 hour
   E_msSwTf_4, // 4 hours
   E_msSwTf_5 // 1 day
};
string Tx(E_msSwTf v)
{
   if (v==E_msSwTf_0) return("Auto - next timeframe up");
   if (v==E_msSwTf_1) return("5 minutes");
   if (v==E_msSwTf_2) return("15 minutes");
   if (v==E_msSwTf_3) return("1 hour");
   if (v==E_msSwTf_4) return("4 hours");
   return("1 day");
}
enum E_obEnt
{
   E_obEnt_0, // OB near edge
   E_obEnt_1, // FVG near edge
   E_obEnt_2 // FVG 50%
};
string Tx(E_obEnt v)
{
   if (v==E_obEnt_0) return("OB near edge");
   if (v==E_obEnt_1) return("FVG near edge");
   return("FVG 50%");
}
enum E_obStp
{
   E_obStp_0, // OB far edge
   E_obStp_1 // FVG far edge
};
string Tx(E_obStp v)
{
   if (v==E_obStp_0) return("OB far edge");
   return("FVG far edge");
}
enum E_obUnit
{
   E_obUnit_0, // Price
   E_obUnit_1, // Pips
   E_obUnit_2 // % of price
};
string Tx(E_obUnit v)
{
   if (v==E_obUnit_0) return("Price");
   if (v==E_obUnit_1) return("Pips");
   return("% of price");
}
enum E_tpFin
{
   E_tpFin_0, // TP1
   E_tpFin_1, // TP2
   E_tpFin_2, // TP3
   E_tpFin_3 // TP4
};
string Tx(E_tpFin v)
{
   if (v==E_tpFin_0) return("TP1");
   if (v==E_tpFin_1) return("TP2");
   if (v==E_tpFin_2) return("TP3");
   return("TP4");
}
enum E_tpBe
{
   E_tpBe_0, // Off
   E_tpBe_1, // After TP1
   E_tpBe_2, // After TP2
   E_tpBe_3 // After TP3
};
string Tx(E_tpBe v)
{
   if (v==E_tpBe_0) return("Off");
   if (v==E_tpBe_1) return("After TP1");
   if (v==E_tpBe_2) return("After TP2");
   return("After TP3");
}
enum E_rkMode
{
   E_rkMode_0, // Fixed amount
   E_rkMode_1 // % of equity
};
string Tx(E_rkMode v)
{
   if (v==E_rkMode_0) return("Fixed amount");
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
input group "1. Order block (OB) rules"
input bool In_obSwing=true; // OB candle must be a swing
input bool In_obEq=true; // Equal lows / highs still count
input double In_obMinF=0.0; // Minimum FVG size (0 = off)
input int In_obExp=0; // An untouched OB expires after N candles (0 = never)
input group "2. Market structure"
input bool In_msMain=true; // Main BOS / CHOCH
input bool In_msInt=false; // Internal iBOS / iCHOCH
input bool In_msInn=false; // Inner nBOS / nCHOCH
input bool In_msNone=false; // Trade every OB WITHOUT market structure
input bool In_msAft=true; // Also OBs formed after the BOS / CHOCH candle (same leg)
input bool In_msDisc=false; // Only OBs at or beyond this retracement of the leg (%)
input double In_msPct=50.0; // - retracement (%)
input bool In_msOld=false; // Only the oldest OB of the leg
input bool In_msStr=false; // Only STRONG BOS / CHOCH (liquidity / IDM taken first)
input bool In_msSwp=true; // Ignore a BOS / CHOCH that is only a sweep on the higher timeframe
input E_msSwTf In_msSwTf=E_msSwTf_0; // - higher timeframe
input group "3. Entry, stop and targets"
input E_obEnt In_obEnt=E_obEnt_0; // Entry (limit order)
input E_obStp In_obStp=E_obStp_0; // Stop
input E_obUnit In_obUnit=E_obUnit_0; // Unit of the stop buffer and the minimum FVG size
input double In_obPip=0.0; // - pip size (0 = auto)
input double In_obBuf=0.0; // Stop buffer beyond the edge
input double In_tpR1=0.5; // TP1 (in R)
input double In_tpR2=1.0; // TP2 (in R)
input double In_tpR3=1.5; // TP3 (in R)
input double In_tpR4=2.0; // TP4 (in R)
input E_tpFin In_tpFin=E_tpFin_3; // Final target - the rest of the trade closes here
input double In_tpP1=0.0; // Close % at TP1
input double In_tpP2=0.0; // Close % at TP2
input double In_tpP3=0.0; // Close % at TP3
input E_tpBe In_tpBe=E_tpBe_0; // Move the stop to break-even
input group "4. Risk and trades"
input E_rkMode In_rkMode=E_rkMode_0; // Risk per trade
input double In_rkAmt=50.0; // - amount
input double In_rkPct=0.5; // - % of equity
input double In_rkStep=0.01; // Lot step
input int In_rkMax=1; // Max open trades
input group "5. Kill zones - entries only inside the ticked ones"
input bool In_kzTA=false; // Asia
input bool In_kzTL=false; // London
input bool In_kzTN=false; // New York
input bool In_kzTC=false; // London Close
input group "6. Structure engine"
input int In_inPivK=1; // Internal pivot strength - candles before the swing
input bool In_altMode=false; // Alternate rule: a BOS is valid only after its IDM
input bool In_pbBodyOn=false; // Pullback rule 1 - body bigger than the longest wick
input bool In_pbBodyRef=false; // Pullback rule 2 - close beyond the previous candle's body
input bool In_pbSwp2=false; // Pullback rule 3 - two candles after a sweep of the opposite level
input group "7. Kill zone times"
input string In_vpTz="America/New_York"; // Time zone of these times
input string In_aSes="2000-0000"; // Asia (HHMM-HHMM)
input string In_lSes="0200-0500"; // London (HHMM-HHMM)
input string In_nSes="0700-1000"; // New York (HHMM-HHMM)
input string In_cSes="1000-1200"; // London Close (HHMM-HHMM)
input string In_kaTz=""; // - own time zone of Asia (blank = the one above)
input string In_klTz=""; // - own time zone of London
input string In_knTz=""; // - own time zone of New York
input string In_kcTz=""; // - own time zone of London Close
input int In_kzShift=0; // Hour shift of all kill zones (+ / -)
input group "MT5. Broker, orders, chart"
input long InMagic=2512101; // Magic number (another one for each chart)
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
class SLine;
class SwingTracker;
class LG;
class OB;
class Arr_LG;
class Arr_OB;
class SLine : public GcObj
{
public:
   double x1;
   double price;
   double sid;
   double born;
   bool done;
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
      done=false;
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
class LG : public GcObj
{
public:
   double d;
   double s;
   double k;
   double t;
   double o;
   double p;
   double x;
   double l;
   LG()
   {
      d=0.0;
      s=0.0;
      k=0.0;
      t=0.0;
      o=-1.0;
      p=0.0;
      x=0.0;
      l=0.0;
   }
   virtual void Mark();
};
class OB : public GcObj
{
public:
   double uid;
   double d;
   double b1;
   double top;
   double bot;
   double ent;
   double sl;
   bool ok;
   bool cand;
   bool sel;
   bool plc;
   bool small;
   double qa;
   double qb;
   double qc;
   double qf;
   double fb;
   bool live;
   bool be;
   double vMax;
   bool vEnd;
   OB()
   {
      uid=NA;
      d=NA;
      b1=NA;
      top=NA;
      bot=NA;
      ent=NA;
      sl=NA;
      ok=false;
      cand=false;
      sel=false;
      plc=false;
      small=false;
      qa=0.0;
      qb=0.0;
      qc=0.0;
      qf=0.0;
      fb=-1.0;
      live=false;
      be=false;
      vMax=0.0;
      vEnd=false;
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

class Arr_LG : public GcObj
{
public:
   LG *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_LG() { n=0; h=0; cap=0; }
   void   room();
   LG *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   LG *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,LG *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(LG *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(LG *x);
   LG *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   LG *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   LG *remove(double i);
   LG *first() { return(get(0.0)); }
   LG *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(LG *a,LG *b);
   bool   includes(LG *x) { return(indexof(x)>=0.0); }
   double indexof(LG *x);
   double lastindexof(LG *x);
   Arr_LG *slice(double a,double b);
   Arr_LG *copy() { return(slice(0.0,(double)n)); }
   Arr_LG *concat(Arr_LG *o);
   virtual void Mark();
};

class Arr_OB : public GcObj
{
public:
   OB *v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   Arr_OB() { n=0; h=0; cap=0; }
   void   room();
   OB *at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   OB *get(double i) { int k=ok(i,"get"); if (k<0) return(NULL); return(v[h+k]); }
   void   set(double i,OB *x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(OB *x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(OB *x);
   OB *pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(NULL); n--; return(v[h+n]); }
   OB *shift() { int k=ok(0.0,"shift"); if (k<0) return(NULL); h++; n--; return(v[h-1]); }
   OB *remove(double i);
   OB *first() { return(get(0.0)); }
   OB *last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(OB *a,OB *b);
   bool   includes(OB *x) { return(indexof(x)>=0.0); }
   double indexof(OB *x);
   double lastindexof(OB *x);
   Arr_OB *slice(double a,double b);
   Arr_OB *copy() { return(slice(0.0,(double)n)); }
   Arr_OB *concat(Arr_OB *o);
   virtual void Mark();
};

ArrD *NewArrD(double m,double x);
ArrB *NewArrB(double m,bool x);
ArrS *NewArrS(double m,string x);
Arr_LG *NewArr_LG(double m,LG *x);
Arr_OB *NewArr_OB(double m,OB *x);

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


void Arr_LG::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_LG::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_LG::unshift(LG *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
LG *Arr_LG::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   LG *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_LG::same(LG *a,LG *b)
{
   return(a==b);
}
double Arr_LG::indexof(LG *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_LG::lastindexof(LG *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_LG *Arr_LG::slice(double a,double b)
{
   Arr_LG *r=NewArr_LG(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_LG *Arr_LG::concat(Arr_LG *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_LG::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_LG *NewArr_LG(double m,LG *x)
{
   Arr_LG *r=new Arr_LG;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r.cap=k+4; ArrayResize(r.v,r.cap); for (int i=0; i<k; i++) r.v[i]=x; r.n=k; }
   return(r);
}


void Arr_OB::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int Arr_OB::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void Arr_OB::unshift(OB *x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
OB *Arr_OB::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(NULL);
   OB *x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool Arr_OB::same(OB *a,OB *b)
{
   return(a==b);
}
double Arr_OB::indexof(OB *x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double Arr_OB::lastindexof(OB *x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
Arr_OB *Arr_OB::slice(double a,double b)
{
   Arr_OB *r=NewArr_OB(0.0,NULL);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r.cap=m+4; ArrayResize(r.v,r.cap); for (int i=0; i<m; i++) r.v[i]=v[h+i0+i]; r.n=m; }
   return(r);
}
Arr_OB *Arr_OB::concat(Arr_OB *o)
{
   int m=o.n;
   for (int i=0; i<m; i++) push(o.at(i));
   return(GetPointer(this));
}
void Arr_OB::Mark()
{
   mk=true;
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o.mk) o.Mark(); }
}
Arr_OB *NewArr_OB(double m,OB *x)
{
   Arr_OB *r=new Arr_OB;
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
bool g_obSwing=false;
bool g_obEq=false;
double g_obMinF=0.0;
double g_obExp=0.0;
bool g_msMain=false;
bool g_msInt=false;
bool g_msInn=false;
bool g_msNone=false;
bool g_msAft=false;
bool g_msDisc=false;
double g_msPct=0.0;
bool g_msOld=false;
bool g_msStr=false;
bool g_msSwp=false;
string g_msSwTf="";
string g_obEnt="";
string g_obStp="";
string g_obUnit="";
double g_obPip=0.0;
double g_obBuf=0.0;
double g_tpR1=0.0;
double g_tpR2=0.0;
double g_tpR3=0.0;
double g_tpR4=0.0;
string g_tpFin="";
double g_tpP1=0.0;
double g_tpP2=0.0;
double g_tpP3=0.0;
string g_tpBe="";
string g_rkMode="";
double g_rkAmt=0.0;
double g_rkPct=0.0;
double g_rkCs=0.0;
double g_rkStep=0.0;
double g_rkMax=0.0;
bool g_kzTA=false;
bool g_kzTL=false;
bool g_kzTN=false;
bool g_kzTC=false;
string g_vpTz="";
double g_inPivK=0.0;
bool g_altMode=false;
string g_aSes="";
string g_lSes="";
string g_nSes="";
string g_cSes="";
string g_kaTz="";
string g_klTz="";
string g_knTz="";
string g_kcTz="";
double g_kzShift=0.0;
bool g_pbBodyOn=false;
bool g_pbBodyRef=false;
bool g_pbSwp2=false;
string g_gO1="";
string g_gO2="";
string g_gO3="";
string g_gO4="";
string g_gO5="";
string g_gO6="";
string g_gO7="";
string g_gStr="";
string g_gTog="";
string g_gVP="";
string g_gInt="";
string g_gMS="";
string g_grpE="";
string g_g1="";
string g_g2="";
string g_g3="";
string g_g4="";
string g_g5="";
string g_g6="";
string g_gPA="";
string g_gPL="";
string g_gPN="";
string g_gPC="";
string g_gKA="";
string g_gKL="";
string g_gKN="";
string g_gKC="";
double g__xBack=0.0;
ArrD *g_mainCnt=NULL;
ArrD *g_bufHi=NULL;
ArrD *g_bufLo=NULL;
ArrD *g_bufDir=NULL;
ArrD *g_msLoB=NULL;
ArrD *g_msLoP=NULL;
ArrD *g_msHiB=NULL;
ArrD *g_msHiP=NULL;
ArrD *g_mnHiP=NULL;
ArrD *g_mnHiB=NULL;
ArrD *g_mnLoP=NULL;
ArrD *g_mnLoB=NULL;
ArrD *g_intCnt=NULL;
SwingTracker *g_hiT=NULL;
SwingTracker *g_loT=NULL;
SwingTracker *g_aHiT=NULL;
SwingTracker *g_aLoT=NULL;
bool g_huntHi=false;
bool g_huntLo=false;
double g_lastAHiP=0.0;
double g_lastALoP=0.0;
double g_trendDir=0.0;
SLine *g_ceilS=NULL;
SLine *g_florS=NULL;
double g_allHi=0.0;
double g_allLo=0.0;
bool g_evBosUp=false;
bool g_evBosDn=false;
bool g_evChoUp=false;
bool g_evChoDn=false;
bool g_evSwpHi=false;
bool g_evSwpLo=false;
bool g_evIBosUp=false;
bool g_evIBosDn=false;
bool g_evIChoUp=false;
bool g_evIChoDn=false;
double g_mRunHi=0.0;
double g_mRunLo=0.0;
double g_iRunHi=0.0;
double g_iRunLo=0.0;
double g_nRunHi=0.0;
double g_nRunLo=0.0;
double g_iTrend=0.0;
ArrD *g_pvHiP=NULL;
ArrD *g_pvHiB=NULL;
ArrD *g_pvLoP=NULL;
ArrD *g_pvLoB=NULL;
double g_iAncB=0.0;
double g_iCeilP=0.0;
double g_iCeilB=0.0;
double g_iCeilBorn=0.0;
double g_iCeilSwp=0.0;
double g_iCeilSwpB=0.0;
bool g_iCeilSwpT=false;
double g_iCeilRef=0.0;
double g_iCeilIdmP=0.0;
bool g_iCeilIdmHit=false;
double g_iFlorP=0.0;
double g_iFlorB=0.0;
double g_iFlorBorn=0.0;
double g_iFlorSwp=0.0;
double g_iFlorSwpB=0.0;
bool g_iFlorSwpT=false;
double g_iFlorRef=0.0;
double g_iFlorIdmP=0.0;
bool g_iFlorIdmHit=false;
double g_nTrend=0.0;
double g_nAncB=0.0;
double g_nCeilP=0.0;
double g_nCeilB=0.0;
double g_nCeilBorn=0.0;
double g_nCeilSwp=0.0;
double g_nCeilSwpB=0.0;
bool g_nCeilSwpT=false;
double g_nCeilRef=0.0;
double g_nCeilIdmP=0.0;
bool g_nCeilIdmHit=false;
double g_nFlorP=0.0;
double g_nFlorB=0.0;
double g_nFlorBorn=0.0;
double g_nFlorSwp=0.0;
double g_nFlorSwpB=0.0;
bool g_nFlorSwpT=false;
double g_nFlorRef=0.0;
double g_nFlorIdmP=0.0;
bool g_nFlorIdmHit=false;
bool g_evNBosUp=false;
bool g_evNBosDn=false;
bool g_evNChoUp=false;
bool g_evNChoDn=false;
double g_rqUpP=0.0;
double g_rqUpB=0.0;
bool g_rqUpCho=false;
double g_rqDnP=0.0;
double g_rqDnB=0.0;
bool g_rqDnCho=false;
double g_rqStrUp=0.0;
double g_rqStrDn=0.0;
bool g_rqClear=false;
bool g__intClrReq=false;
Arr_LG *g_lgC=NULL;
Arr_LG *g_lgN=NULL;
double g__csec=0.0;
string g__swTf="";
bool g__swOn=false;
double g__swEnd=0.0;
string g__tzA="";
string g__tzL="";
string g__tzN="";
string g__tzC="";
string g__sesA="";
string g__sesL="";
string g__sesN="";
string g__sesC="";
Arr_OB *g_obA=NULL;
Arr_OB *g_obT=NULL;
ArrD *g_obG=NULL;
ArrD *g_taR=NULL;
ArrD *g_taF=NULL;
double g_obFin=0.0;
double g_obBeK=0.0;
double g_obU=0.0;
bool g_kzAny=false;
double g_obLen=0.0;
string g__obTk="";
double g_obPipSz=0.0;
double g__pc1=0.0;
bool g__ob3in=false;
double g__obGap=0.0;
bool g__obUp=false;
bool g__obDn=false;
double g__ob1h=0.0;
double g__ob1l=0.0;
Hist h_low;
Hist h_high;
Hist h_close;
Hist h_open;
void SLine::Mark()
{
   mk=true;
}
void SwingTracker::Mark()
{
   mk=true;
}
void LG::Mark()
{
   mk=true;
}
void OB::Mark()
{
   mk=true;
}
ArrD *Pick_ArrD(bool c, ArrD *a, ArrD *b) { if (c) return(a); return(b); }
Arr_LG *Pick_Arr_LG(bool c, Arr_LG *a, Arr_LG *b) { if (c) return(a); return(b); }
SLine *New_SLine_1(double p_x1, double p_price, double p_sid, double p_born, bool p_done, double p_swpP, double p_swpB, double p_refP, double p_idmP, double p_idmB, bool p_idmHit, bool p_swpT)
{
   SLine *o_=new SLine;
   GcAdd(o_);
   o_.x1=p_x1;
   o_.price=p_price;
   o_.sid=p_sid;
   o_.born=p_born;
   o_.done=p_done;
   o_.swpP=p_swpP;
   o_.swpB=p_swpB;
   o_.refP=p_refP;
   o_.idmP=p_idmP;
   o_.idmB=p_idmB;
   o_.idmHit=p_idmHit;
   o_.swpT=p_swpT;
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
LG *New_LG_1()
{
   LG *o_=new LG;
   GcAdd(o_);
   return(o_);
}
LG *New_LG_2(double p_d, double p_s, double p_k, double p_t, double p_o, double p_p, double p_x, double p_l)
{
   LG *o_=new LG;
   GcAdd(o_);
   o_.d=p_d;
   o_.s=p_s;
   o_.k=p_k;
   o_.t=p_t;
   o_.o=p_o;
   o_.p=p_p;
   o_.x=p_x;
   o_.l=p_l;
   return(o_);
}
OB *New_OB_1(double p_uid, double p_d, double p_b1, double p_top, double p_bot, double p_ent, double p_sl)
{
   OB *o_=new OB;
   GcAdd(o_);
   o_.uid=p_uid;
   o_.d=p_d;
   o_.b1=p_b1;
   o_.top=p_top;
   o_.bot=p_bot;
   o_.ent=p_ent;
   o_.sl=p_sl;
   return(o_);
}
void GcRoots()
{
   if (g_mainCnt!=NULL && !g_mainCnt.mk) g_mainCnt.Mark();
   if (g_bufHi!=NULL && !g_bufHi.mk) g_bufHi.Mark();
   if (g_bufLo!=NULL && !g_bufLo.mk) g_bufLo.Mark();
   if (g_bufDir!=NULL && !g_bufDir.mk) g_bufDir.Mark();
   if (g_msLoB!=NULL && !g_msLoB.mk) g_msLoB.Mark();
   if (g_msLoP!=NULL && !g_msLoP.mk) g_msLoP.Mark();
   if (g_msHiB!=NULL && !g_msHiB.mk) g_msHiB.Mark();
   if (g_msHiP!=NULL && !g_msHiP.mk) g_msHiP.Mark();
   if (g_mnHiP!=NULL && !g_mnHiP.mk) g_mnHiP.Mark();
   if (g_mnHiB!=NULL && !g_mnHiB.mk) g_mnHiB.Mark();
   if (g_mnLoP!=NULL && !g_mnLoP.mk) g_mnLoP.Mark();
   if (g_mnLoB!=NULL && !g_mnLoB.mk) g_mnLoB.Mark();
   if (g_intCnt!=NULL && !g_intCnt.mk) g_intCnt.Mark();
   if (g_hiT!=NULL && !g_hiT.mk) g_hiT.Mark();
   if (g_loT!=NULL && !g_loT.mk) g_loT.Mark();
   if (g_aHiT!=NULL && !g_aHiT.mk) g_aHiT.Mark();
   if (g_aLoT!=NULL && !g_aLoT.mk) g_aLoT.Mark();
   if (g_ceilS!=NULL && !g_ceilS.mk) g_ceilS.Mark();
   if (g_florS!=NULL && !g_florS.mk) g_florS.Mark();
   if (g_pvHiP!=NULL && !g_pvHiP.mk) g_pvHiP.Mark();
   if (g_pvHiB!=NULL && !g_pvHiB.mk) g_pvHiB.Mark();
   if (g_pvLoP!=NULL && !g_pvLoP.mk) g_pvLoP.Mark();
   if (g_pvLoB!=NULL && !g_pvLoB.mk) g_pvLoB.Mark();
   if (g_lgC!=NULL && !g_lgC.mk) g_lgC.Mark();
   if (g_lgN!=NULL && !g_lgN.mk) g_lgN.Mark();
   if (g_obA!=NULL && !g_obA.mk) g_obA.Mark();
   if (g_obT!=NULL && !g_obT.mk) g_obT.Mark();
   if (g_obG!=NULL && !g_obG.mk) g_obG.Mark();
   if (g_taR!=NULL && !g_taR.mk) g_taR.Mark();
   if (g_taF!=NULL && !g_taF.mk) g_taF.Mark();
}

//+------------------------------------------------------------------+
//| MT5: hooks                                                       |
//+------------------------------------------------------------------+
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
   double a=g_taR.get(k),n=a+g_taF.get(k);
   return(n>0.0 ? DoubleToString(100.0*a/n,0)+"%" : "-");
}
void StratRows()
{
   LG *m=g_lgC.get(0.0);
   LG *w=g_lgN.get(0.0);
   string t="main structure: ";
   if (g_trendDir>0.0) t+="up";
   if (g_trendDir<0.0) t+="down";
   if (g_trendDir==0.0) t+="none yet";
   if (m.d!=0.0) t+=", leg "+TSf(m.p,"mintick")+" -> "+TSf(m.x,"mintick");
   Row(t);
   if (w.d!=0.0) Row("a new break waits for the close of its higher candle");
   Row("order blocks waiting: "+IntegerToString(g_obA.n));
   Row("TP1 / 2 / 3 / 4 reached: "+Pct(0.0)+" / "+Pct(1.0)+" / "+Pct(2.0)+" / "+Pct(3.0)+" of "+TS(g_obG.get(1.0))+" trades (history + now)");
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
string f_hhmm(double h, double m)
{
   return((((LT(h,10.0) ? "0" : "") + TSf(h,"0")) + (LT(m,10.0) ? "0" : "")) + TSf(m,"0"));
}
string f_sesShift(string ses, double hrs)
{
   string out=ses;
   if (NQ(hrs,0.0)) {
      double dash=SPos(ses, "-");
      if ((!IsNa(dash) && GE(dash,4.0)) && GE(SLen(ses),dash + 5.0)) {
         double ahf=SNum(SSub(ses, dash - 4.0, dash - 2.0));
         double amf=SNum(SSub(ses, dash - 2.0, dash));
         double bhf=SNum(SSub(ses, dash + 1.0, dash + 3.0));
         double bmf=SNum(SSub(ses, dash + 3.0, dash + 5.0));
         if (((!IsNa(ahf) && !IsNa(amf)) && !IsNa(bhf)) && !IsNa(bmf)) {
            double ah=Mod(TrI(ahf) + hrs,24.0);
            double bh=Mod(TrI(bhf) + hrs,24.0);
            if (LT(ah,0.0)) {
               ah+=24.0;
            }
            if (LT(bh,0.0)) {
               bh+=24.0;
            }
            string h_1=ses;
            string tail=GT(SLen(ses),dash + 5.0) ? SSub(h_1,dash + 5.0,SLen(h_1)) : "";
            out=((f_hhmm(ah, TrI(amf)) + "-") + f_hhmm(bh, TrI(bmf))) + tail;
         }
      }
   }
   return(out);
}
bool m_SLine_freeze(SLine *s)
{
   s.done=true;
   return(s.done);
}
SLine *mkSLine(double p, double b, double sid, bool draw)
{
   return(New_SLine_1(b, p, sid, b_index, false, NA, NA, NA, NA, NA, false, false));
}
void m_SwingTracker_update(SwingTracker *t, double swpLvl, double &r0_, double &r1_)
{
   double confP=NA;
   double confB=NA;
   bool bearC=b_close < b_open;
   bool bullC=b_close > b_open;
   double _pbBd=MathAbs(b_close - b_open);
   double _pbWk=MathMax(b_high - MathMax(b_open,b_close),MathMin(b_open,b_close) - b_low);
   bool _pbQ=!(g_pbBodyOn || g_pbBodyRef) || (_pbBd > _pbWk);
   bool pb=(t.isHigh ? bearC : bullC) && _pbQ;
   double _pbRf=g_pbBodyRef ? (t.isHigh ? MathMin(b_open,b_close) : MathMax(b_open,b_close)) : (t.isHigh ? b_low : b_high);
   bool newExt=IsNa(t.potential) || (t.isHigh ? GE(b_high,t.potential) : LE(b_low,t.potential));
   if (newExt) {
      t.potential=t.isHigh ? b_high : b_low;
      t.potentialBar=b_index;
      t.count=pb ? 1.0 : 0.0;
      t.refLevel=pb ? _pbRf : NA;
      t.swept=false;
   } else {
      if (!IsNa(swpLvl) && (t.isHigh ? LT(b_low,swpLvl) : GT(b_high,swpLvl))) {
         t.swept=true;
      }
      if (pb) {
         if (EQ(t.count,0.0)) {
            t.count=1.0;
            t.refLevel=_pbRf;
         } else if ((EQ(t.count,1.0) && (t.isHigh ? LT(b_close,t.refLevel) : GT(b_close,t.refLevel))) && t.swept) {
            confP=t.potential;
            confB=t.potentialBar;
            t.potential=t.isHigh ? b_high : b_low;
            t.potentialBar=b_index;
            t.count=1.0;
            t.refLevel=_pbRf;
            t.swept=false;
         } else if (EQ(t.count,1.0) && (t.isHigh ? LT(b_close,t.refLevel) : GT(b_close,t.refLevel))) {
            t.count=2.0;
            t.refLevel=_pbRf;
         } else if (EQ(t.count,2.0) && (t.isHigh ? LT(b_close,t.refLevel) : GT(b_close,t.refLevel))) {
            confP=t.potential;
            confB=t.potentialBar;
            t.potential=t.isHigh ? b_high : b_low;
            t.potentialBar=b_index;
            t.count=1.0;
            t.refLevel=_pbRf;
            t.swept=false;
         }
      }
   }
   r0_=confP;
   r1_=confB;
   return;
}
void f_retExtreme(double fromBar, bool findHigh, double &r0_, double &r1_)
{
   double sz=g_bufLo.size();
   double jEnd=sz - 1.0;
   double p=NA;
   double b=NA;
   if (jEnd > 0.0) {
      double j0=Mx(0.0,Mn((fromBar - b_index) + sz,jEnd - 1.0));
      ArrD *src=Pick_ArrD(findHigh,g_bufHi,g_bufLo);
      double base=(b_index - sz) + 1.0;
      double w_4=j0, e_2=jEnd - 1.0, q_3=(w_4<=e_2 ? 1.0 : -1.0);
      for (double j=w_4; q_3>0.0 ? j<=e_2 : j>=e_2; j+=q_3) {
         double v=src.get(j);
         if (IsNa(p) || (findHigh ? GE(v,p) : LE(v,p))) {
            p=v;
            b=base + j;
         }
      }
   }
   r0_=p;
   r1_=b;
   return;
}
void f_retExtInc(double fromBar, bool findHigh, double &r0_, double &r1_)
{
   double sz=g_bufLo.size();
   double jEnd=sz - 1.0;
   double p=NA;
   double b=NA;
   if (jEnd >= 0.0) {
      double j0=Mx(0.0,Mn((fromBar - b_index) + sz,jEnd));
      ArrD *src=Pick_ArrD(findHigh,g_bufHi,g_bufLo);
      double base=(b_index - sz) + 1.0;
      double w_7=j0, e_5=jEnd, q_6=(w_7<=e_5 ? 1.0 : -1.0);
      for (double j=w_7; q_6>0.0 ? j<=e_5 : j>=e_5; j+=q_6) {
         double v=src.get(j);
         if (IsNa(p) || (findHigh ? GE(v,p) : LE(v,p))) {
            p=v;
            b=base + j;
         }
      }
   }
   r0_=p;
   r1_=b;
   return;
}
bool m_SwingTracker_rearm(SwingTracker *t, double p, double b)
{
   t.potential=p;
   t.potentialBar=b;
   double sz=g_bufHi.size();
   double idx=((b - b_index) + sz) - 1.0;
   bool ok=(!IsNa(b) && GE(idx,0.0)) && LE(idx,sz - 1.0);
   double dir=ok ? g_bufDir.get(idx) : 0.0;
   bool pb=t.isHigh ? EQ(dir,-1.0) : EQ(dir,1.0);
   t.count=pb ? 1.0 : 0.0;
   t.refLevel=pb ? (t.isHigh ? g_bufLo.get(idx) : g_bufHi.get(idx)) : NA;
   t.swept=false;
   return(t.swept);
}
bool m_SwingTracker_armHere(SwingTracker *t)
{
   t.potential=t.isHigh ? b_high : b_low;
   t.potentialBar=b_index;
   bool pb=t.isHigh ? (b_close < b_open) : (b_close > b_open);
   t.count=pb ? 1.0 : 0.0;
   t.refLevel=pb ? (t.isHigh ? b_low : b_high) : NA;
   t.swept=false;
   return(t.swept);
}
bool f_isSwing(double pb, bool isHigh, double k)
{
   double sz=g_bufHi.size();
   double idx=((pb - b_index) + sz) - 1.0;
   bool ok=(!IsNa(pb) && GE(idx - k,0.0)) && LE(idx,sz - 1.0);
   if (ok) {
      double p=isHigh ? g_bufHi.get(idx) : g_bufLo.get(idx);
      double w_10=1.0, e_8=k, q_9=(w_10<=e_8 ? 1.0 : -1.0);
      for (double j=w_10; q_9>0.0 ? j<=e_8 : j>=e_8; j+=q_9) {
         double v=isHigh ? g_bufHi.get(idx - j) : g_bufLo.get(idx - j);
         if (isHigh ? GT(v,p) : LT(v,p)) {
            ok=false;
         }
      }
   }
   return(ok);
}
bool f_swpConf(ArrD *arrB, double swpB)
{
   bool ok=false;
   double n=arrB.size();
   if (!IsNa(swpB) && (n > 0.0)) {
      double w_16=n - 1.0, e_14=0.0, q_15=(w_16<=e_14 ? 1.0 : -1.0);
      for (double i=w_16; q_15>0.0 ? i<=e_14 : i>=e_14; i+=q_15) {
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
void f_lastMinor(bool wantLow, double beforeBar, double &r0_, double &r1_)
{
   ArrD *arrB=Pick_ArrD(wantLow,g_msLoB,g_msHiB);
   ArrD *arrP=Pick_ArrD(wantLow,g_msLoP,g_msHiP);
   double p=NA;
   double b=NA;
   double n=arrB.size();
   if (n > 0.0) {
      double w_19=n - 1.0, e_17=0.0, q_18=(w_19<=e_17 ? 1.0 : -1.0);
      for (double i=w_19; q_18>0.0 ? i<=e_17 : i>=e_17; i+=q_18) {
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
bool f_idmMark(SLine *s)
{
   return(true);
}
bool m_SLine_armIdm(SLine *s)
{
   if (!(s==NULL)) {
      bool isCeil=EQ(s.sid,0.0) || EQ(s.sid,2.0);
      double ip=NA;
      double ib=NA;
      f_lastMinor(isCeil, s.x1, ip, ib);
      s.idmP=ip;
      s.idmB=ib;
      s.idmHit=false;
      if (!IsNa(ip)) {
         double xp=NA;
         double xb=NA;
         f_retExtreme(s.x1, !isCeil, xp, xb);
         bool takenPast=!IsNa(xp) && (isCeil ? LT(xp,ip) : GT(xp,ip));
         bool takenNow=isCeil ? LT(b_low,ip) : GT(b_high,ip);
         if (takenPast || takenNow) {
            s.idmHit=true;
            return(f_idmMark(s));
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
void f_intArmIdm(double pivB, bool isCeil, double &r0_, bool &r1_)
{
   double ip=NA;
   double ib=NA;
   f_lastMinor(isCeil, pivB, ip, ib);
   bool hit=false;
   if (!IsNa(ip)) {
      double xp=NA;
      double xb=NA;
      f_retExtreme(pivB, !isCeil, xp, xb);
      bool takenPast=!IsNa(xp) && (isCeil ? LT(xp,ip) : GT(xp,ip));
      bool takenNow=isCeil ? LT(b_low,ip) : GT(b_high,ip);
      hit=takenPast || takenNow;
   }
   r0_=ip;
   r1_=hit;
   return;
}
bool f_lgSet(double k, double d, double sb, double sp, double lvl, bool strong)
{
   if ((!IsNa(sb) && !IsNa(sp)) && (strong || !g_msStr)) {
      double xp=NA;
      double xb=NA;
      f_retExtInc(sb - 1.0, EQ(d,1.0), xp, xb);
      Pick_Arr_LG(g__swOn,g_lgN,g_lgC).set(k, New_LG_2(d, sb, b_index, g__swEnd, -1.0, sp, Nz(xp,EQ(d,1.0) ? b_high : b_low), lvl));
   }
   return(true);
}
double f_obDist(double v, double ref)
{
   return((g_obUnit == "Pips") ? (v * g_obPipSz) : ((g_obUnit == "% of price") ? ((ref * v) / 100.0) : v));
}
double f_obR(double k)
{
   return(EQ(k,1.0) ? g_tpR1 : (EQ(k,2.0) ? g_tpR2 : (EQ(k,3.0) ? g_tpR3 : g_tpR4)));
}
double f_obTp(OB *o, double k)
{
   return(RTick(o.ent + ((o.d * MathAbs(o.ent - o.sl)) * f_obR(k))));
}
string f_obId(OB *o)
{
   return((EQ(o.d,1.0) ? "L" : "S") + TS(o.uid));
}
bool f_lgStep()
{
   for (double k=0.0; k<=2.0; k++) {
      LG *g=g_lgN.get(k);
      if (NQ(g.d,0.0)) {
         g.x=EQ(g.d,1.0) ? Mx(g.x,b_high) : Mn(g.x,b_low);
         bool past=GE(b_time,g.t);
         if ((IsNa(g.t) || past) || GE(b_tclose,g.t)) {
            if (IsNa(g.t) || GT(g.d * ((past ? g__pc1 : b_close) - g.l),0.0)) {
               g_lgC.set(k, g);
            }
            g_lgN.set(k, New_LG_1());
         }
      }
      LG *c=g_lgC.get(k);
      if (NQ(c.d,0.0)) {
         c.x=EQ(c.d,1.0) ? Mx(c.x,b_high) : Mn(c.x,b_low);
      }
   }
   return(true);
}
bool f_obIn(OB *o, double k)
{
   LG *g=g_lgC.get(k);
   return((EQ(g.d,o.d) && GE(o.b1,g.s)) && (g_msAft || LE(o.b1,g.k)));
}
bool f_obSup(OB *o)
{
   bool ok=g_msNone && !(o.small);
   if (!g_msNone && !(o.small)) {
      for (double k=0.0; k<=2.0; k++) {
         LG *g=g_lgC.get(k);
         LG *n=g_lgN.get(k);
         if ((((((k == 0.0) ? g_msMain : ((k == 1.0) ? g_msInt : g_msInn)) && EQ(n.d,0.0)) && f_obIn(o, k)) && (!g_msDisc || GE(o.d * ((g.x - (((g.x - g.p) * g_msPct) / 100.0)) - o.ent),0.0))) && (!g_msOld || EQ(g.o,o.uid))) {
            ok=true;
            break;
         }
      }
   }
   return(ok);
}
bool f_obPart(OB *o, string pc, double q, double k)
{
   if (GT(q,0.0)) {
      string id=f_obId(o) + pc;
      double tp=f_obTp(o, k);
      bk.Entry(id,EQ(o.d,1.0) ? 1.0 : -1.0,q,o.ent,NA);
      bk.Exit(id + "x",id,o.sl,tp);
   }
   return(true);
}
bool f_obPlace(OB *o)
{
   double rk=(g_rkMode == "Fixed amount") ? g_rkAmt : ((bk.Equity() * g_rkPct) / 100.0);
   double q=MathFloor(Div(Div(rk,MathAbs(o.ent - o.sl) * b_fx),g_obU) + 1e-09) * g_obU;
   if (GE(q,g_obU)) {
      double qa=(g_obFin > 1.0) ? (MathFloor(Div((q * g_tpP1) / 100.0,g_obU) + 1e-09) * g_obU) : 0.0;
      qa=GE(q - qa,g_obU) ? qa : 0.0;
      double qb=(g_obFin > 2.0) ? (MathFloor(Div((q * g_tpP2) / 100.0,g_obU) + 1e-09) * g_obU) : 0.0;
      qb=GE((q - qa) - qb,g_obU) ? qb : 0.0;
      double qc=(g_obFin > 3.0) ? (MathFloor(Div((q * g_tpP3) / 100.0,g_obU) + 1e-09) * g_obU) : 0.0;
      qc=GE(((q - qa) - qb) - qc,g_obU) ? qc : 0.0;
      o.qa=qa;
      o.qb=qb;
      o.qc=qc;
      o.qf=Rnd(Div(((q - qa) - qb) - qc,g_obU)) * g_obU;
      f_obPart(o, "a", qa, 1.0);
      f_obPart(o, "b", qb, 2.0);
      f_obPart(o, "c", qc, 3.0);
      f_obPart(o, "f", o.qf, g_obFin);
      o.plc=true;
   } else {
      o.small=true;
      g_obG.set(2.0, g_obG.get(2.0) + 1.0);
   }
   return(true);
}
bool f_obCancel(OB *o)
{
   if (o.plc) {
      string b=f_obId(o);
      if (GT(o.qa,0.0)) {
         bk.Cancel(b + "a");
         bk.Cancel(b + "ax");
      }
      if (GT(o.qb,0.0)) {
         bk.Cancel(b + "b");
         bk.Cancel(b + "bx");
      }
      if (GT(o.qc,0.0)) {
         bk.Cancel(b + "c");
         bk.Cancel(b + "cx");
      }
      bk.Cancel(b + "f");
      bk.Cancel(b + "fx");
      o.plc=false;
   }
   return(true);
}
double f_obOpenN(OB *o)
{
   string b=f_obId(o);
   double n=0.0;
   double m=bk.NOpen();
   if (m > 0.0) {
      double w_37=0.0, e_35=m - 1.0, q_36=(w_37<=e_35 ? 1.0 : -1.0);
      for (double i=w_37; q_36>0.0 ? i<=e_35 : i>=e_35; i+=q_36) {
         string id=bk.O_entry_id(i);
         if (EQ(SLen(id),SLen(b) + 1.0) && SStart(id, b)) {
            n+=1.0;
         }
      }
   }
   return(n);
}
bool f_obFilled(OB *o)
{
   bool f=GT(f_obOpenN(o),0.0);
   double m=bk.NClosed();
   if (!f && (m > 0.0)) {
      string b=f_obId(o);
      double w_40=m - 1.0, e_38=MathMax(0.0,m - 20.0), q_39=(w_40<=e_38 ? 1.0 : -1.0);
      for (double i=w_40; q_39>0.0 ? i<=e_38 : i>=e_38; i+=q_39) {
         string id=bk.C_entry_id(i);
         if (EQ(SLen(id),SLen(b) + 1.0) && SStart(id, b)) {
            f=true;
            break;
         }
      }
   }
   return(f);
}
bool f_vStep(OB *o, bool fb)
{
   double d=o.d;
   bool hf=(b_high - b_open) < (b_open - b_low);
   double p0=d * b_open;
   double p1=d * (hf ? b_high : b_low);
   double p2=d * (hf ? b_low : b_high);
   double p3=d * b_close;
   double e=d * o.ent;
   double s=d * o.sl;
   bool inT=!fb;
   bool stop=false;
   double mx=o.vMax;
   if (inT) {
      stop=LE(p0,s);
      mx=Mx(mx,p0);
   } else if (LE(p0,e)) {
      inT=true;
      stop=LE(p0,s);
   }
   if (!stop) {
      for (double i=0.0; i<=2.0; i++) {
         double a=(i == 0.0) ? p0 : ((i == 1.0) ? p1 : p2);
         double b=(i == 0.0) ? p1 : ((i == 1.0) ? p2 : p3);
         if (!inT) {
            if (LE(b,e)) {
               inT=true;
               stop=LE(b,s);
            }
         } else if (LT(b,a)) {
            stop=LE(b,s);
         } else {
            mx=Mx(mx,b);
         }
         if (stop) {
            break;
         }
      }
   }
   o.vMax=mx;
   if (stop || GE(mx,Mx(Mx(Mx(d * f_obTp(o, 1.0),d * f_obTp(o, 2.0)),d * f_obTp(o, 3.0)),d * f_obTp(o, 4.0)))) {
      o.vEnd=true;
      for (double k=1.0; k<=4.0; k++) {
         if (GE(mx,d * f_obTp(o, k))) {
            g_taR.set(k - 1.0, g_taR.get(k - 1.0) + 1.0);
         } else {
            g_taF.set(k - 1.0, g_taF.get(k - 1.0) + 1.0);
         }
      }
   }
   return(true);
}
bool f_obNew(double d, double t1, double l1, double c3)
{
   double near=EQ(d,1.0) ? t1 : l1;
   double far=EQ(d,1.0) ? l1 : t1;
   double ent=RTick((g_obEnt == "OB near edge") ? near : ((g_obEnt == "FVG near edge") ? c3 : ((near + c3) / 2.0)));
   double sb=(g_obStp == "OB far edge") ? far : near;
   double sl=RTick(sb - (d * f_obDist(g_obBuf, sb)));
   if (GT(d * (ent - sl),0.0)) {
      double u=g_obG.get(0.0);
      g_obG.set(0.0, u + 1.0);
      OB *o=New_OB_1(u, d, b_index - 2.0, t1, l1, ent, sl);
      g_obA.push(o);
   }
   return(true);
}
bool f_obScan()
{
   double n=g_obA.size();
   if (n > 0.0) {
      double w_43=n - 1.0, e_41=0.0, q_42=(w_43<=e_41 ? 1.0 : -1.0);
      for (double i=w_43; q_42>0.0 ? i<=e_41 : i>=e_41; i+=q_42) {
         OB *o=g_obA.get(i);
         bool tch=EQ(o.d,1.0) ? LE(b_low,o.ent) : GE(b_high,o.ent);
         bool gone=tch || (GT(g_obExp,0.0) && GT(b_index - o.b1,g_obExp));
         if ((tch && o.plc) && f_obFilled(o)) {
            o.plc=false;
            o.fb=b_index;
            o.live=true;
            o.vMax=o.d * o.ent;
            g_obT.push(o);
            g_obG.set(1.0, g_obG.get(1.0) + 1.0);
            f_vStep(o, true);
         } else if (gone) {
            f_obCancel(o);
         }
         if (gone) {
            g_obA.remove(i);
         }
      }
   }
   while (g_obA.size() > 150.0) {
      OB *x=g_obA.shift();
      f_obCancel(x);
   }
   return(true);
}
bool f_obPick()
{
   if (g_msOld) {
      for (double k=0.0; k<=2.0; k++) {
         LG *g=g_lgC.get(k);
         if (NQ(g.d,0.0) && EQ(g.o,-1.0)) {
            double bb=NA;
            for (int j_44=0; j_44<g_obA.n; j_44++) {
               OB *o=g_obA.at(j_44);
               if (f_obIn(o, k) && (IsNa(bb) || LT(o.b1,bb))) {
                  bb=o.b1;
                  g.o=o.uid;
               }
            }
         }
      }
   }
   return(true);
}
bool f_obBe(OB *o)
{
   string b=f_obId(o);
   double m=bk.NOpen();
   if (m > 0.0) {
      double w_47=0.0, e_45=m - 1.0, q_46=(w_47<=e_45 ? 1.0 : -1.0);
      for (double i=w_47; q_46>0.0 ? i<=e_45 : i>=e_45; i+=q_46) {
         string id=bk.O_entry_id(i);
         if (EQ(SLen(id),SLen(b) + 1.0) && SStart(id, b)) {
            string h_48=id;
            string pc=SSub(h_48,SLen(b),SLen(h_48));
            bk.Exit(id + "x",id,o.ent,f_obTp(o, (pc == "a") ? 1.0 : ((pc == "b") ? 2.0 : ((pc == "c") ? 3.0 : g_obFin))));
         }
      }
   }
   return(true);
}
bool f_obTrades()
{
   double n=g_obT.size();
   if (n > 0.0) {
      double w_51=n - 1.0, e_49=0.0, q_50=(w_51<=e_49 ? 1.0 : -1.0);
      for (double i=w_51; q_50>0.0 ? i<=e_49 : i>=e_49; i+=q_50) {
         OB *o=g_obT.get(i);
         if (NQ(o.fb,b_index) && !(o.vEnd)) {
            f_vStep(o, false);
         }
         if (o.live) {
            if (EQ(f_obOpenN(o),0.0)) {
               o.live=false;
            } else if ((((g_obBeK > 0.0) && (g_obBeK < g_obFin)) && !(o.be)) && GE(o.vMax,o.d * f_obTp(o, g_obBeK))) {
               o.be=true;
               f_obBe(o);
            }
         }
         if (!(o.live) && o.vEnd) {
            g_obT.remove(i);
         }
      }
   }
   while (g_obT.size() > 300.0) {
      g_obT.shift();
   }
   return(true);
}
bool f_kzHit(string ses, string tz, double t)
{
   bool hit=false;
   if (GE(SLen(ses),9.0)) {
      double sh=SNum(SSub(ses, 0.0, 2.0));
      double sm=SNum(SSub(ses, 2.0, 4.0));
      double eh=SNum(SSub(ses, 5.0, 7.0));
      double em=SNum(SSub(ses, 7.0, 9.0));
      if (!(((IsNa(sh) || IsNa(sm)) || IsNa(eh)) || IsNa(em))) {
         double s0=TrI((sh * 60.0) + sm);
         double e0=TrI((eh * 60.0) + em);
         e0+=LE(e0,s0) ? 1440.0 : 0.0;
         double m0=(Cal_hour(t,tz) * 60.0) + Cal_minute(t,tz);
         hit=((GE(g_obLen,1440.0) || (LT(m0,e0) && GT(m0 + g_obLen,s0))) || (LT(m0 + 1440.0,e0) && GT((m0 + 1440.0) + g_obLen,s0))) || (LT(m0 - 1440.0,e0) && GT((m0 - 1440.0) + g_obLen,s0));
      }
   }
   return(hit);
}
bool f_kzNext()
{
   double t=b_tclose;
   return((((g_kzTA && f_kzHit(g__sesA, g__tzA, t)) || (g_kzTL && f_kzHit(g__sesL, g__tzL, t))) || (g_kzTN && f_kzHit(g__sesN, g__tzN, t))) || (g_kzTC && f_kzHit(g__sesC, g__tzC, t)));
}
double f_obOwn()
{
   double n=0.0;
   double m=bk.NOpen();
   if (m > 0.0) {
      double w_54=0.0, e_52=m - 1.0, q_53=(w_54<=e_52 ? 1.0 : -1.0);
      for (double i=w_54; q_53>0.0 ? i<=e_52 : i>=e_52; i+=q_53) {
         if (SStart(bk.O_entry_id(i), "R")) {
            n+=1.0;
         }
      }
   }
   return(n);
}
bool f_obOrders()
{
   double nOpen=0.0;
   for (int j_55=0; j_55<g_obT.n; j_55++) {
      OB *o=g_obT.at(j_55);
      nOpen+=o.live ? 1.0 : 0.0;
   }
   double slots=(g_rkMax - nOpen) - f_obOwn();
   double side=(bk.Pos() > 0.0) ? 1.0 : ((bk.Pos() < 0.0) ? -1.0 : 0.0);
   bool flat=EQ(side,0.0);
   bool go=GT(slots,0.0) && (!g_kzAny || f_kzNext());
   double bd=NA;
   for (int j_56=0; j_56<g_obA.n; j_56++) {
      OB *o_=g_obA.at(j_56);
      o_.cand=f_obSup(o_);
      o_.sel=false;
      if (o_.cand && !(o_.ok)) {
         o_.ok=true;
      }
      if ((o_.cand && flat) && (IsNa(bd) || LT(MathAbs(b_close - o_.ent),bd))) {
         bd=MathAbs(b_close - o_.ent);
         side=o_.d;
      }
   }
   double got=0.0;
   while (go && LT(got,slots)) {
      double bi=-1.0;
      double bdd=NA;
      for (int j_57=0; j_57<g_obA.n; j_57++) {
         double i=j_57;
         OB *o_2=g_obA.at(j_57);
         if (((o_2.cand && !(o_2.sel)) && EQ(o_2.d,side)) && (IsNa(bdd) || LT(MathAbs(b_close - o_2.ent),bdd))) {
            bdd=MathAbs(b_close - o_2.ent);
            bi=i;
         }
      }
      if (bi < 0.0) {
         break;
      }
      OB *s=g_obA.get(bi);
      s.sel=true;
      got+=1.0;
   }
   for (int j_58=0; j_58<g_obA.n; j_58++) {
      OB *o_3=g_obA.at(j_58);
      if (o_3.sel && !(o_3.plc)) {
         f_obPlace(o_3);
      } else if (!(o_3.sel) && o_3.plc) {
         f_obCancel(o_3);
      }
   }
   return(true);
}
void Part1()
{
   g_gO1="STRATEGY 1. Order block (OB) rules";
   g_gO2="STRATEGY 2. Market structure";
   g_gO3="STRATEGY 3. Entry, stop and targets";
   g_gO4="STRATEGY 4. Risk and trades";
   g_gO5="STRATEGY 5. Kill zones - entries only inside the ticked ones";
   g_gO6="STRATEGY 6. Alerts - TheConnector";
   g_gO7="STRATEGY 7. Display";
   g_gStr="Structure colour";
   g_gTog="0. Master Visibility Toggles";
   g_gVP="Sessions - timezone & retention";
   g_gInt="0. Internal + Inner structure - iBOS / iCHOCH - nBOS / nCHOCH";
   g_gMS="Market structure - mode & inducement (IDM)";
   g_grpE="Engine";
   g_g1="(1) Bullish BOS";
   g_g2="(2) Bearish BOS";
   g_g3="(3) Bullish CHOCH";
   g_g4="(4) Bearish CHOCH";
   g_g5="(5) Possible BOS (active extended line)";
   g_g6="(6) Possible CHOCH (active extended line)";
   g_gPA="[A] Asia killzone - session window";
   g_gPL="[L] London killzone - session window";
   g_gPN="[N] New York killzone - session window";
   g_gPC="[C] London Close killzone - session window";
   g_gKA="Killzone box - Asia";
   g_gKL="Killzone box - London";
   g_gKN="Killzone box - New York";
   g_gKC="Killzone box - London Close";
   g__xBack=1500.0;
   if (b_index==0) {
      g_mainCnt=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_bufHi=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_bufLo=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_bufDir=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_msLoB=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_msLoP=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_msHiB=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_msHiP=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_mnHiP=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_mnHiB=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_mnLoP=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_mnLoB=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_intCnt=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_hiT=New_SwingTracker_1(true, NA, NA, 0.0, NA, false);
   }
}
void Part2()
{
   if (b_index==0) {
      g_loT=New_SwingTracker_1(false, NA, NA, 0.0, NA, false);
   }
   if (b_index==0) {
      g_aHiT=New_SwingTracker_1(true, NA, NA, 0.0, NA, false);
   }
   if (b_index==0) {
      g_aLoT=New_SwingTracker_1(false, NA, NA, 0.0, NA, false);
   }
   if (b_index==0) {
      g_huntHi=true;
   }
   if (b_index==0) {
      g_huntLo=true;
   }
   if (b_index==0) {
      g_lastAHiP=NA;
   }
   if (b_index==0) {
      g_lastALoP=NA;
   }
   if (b_index==0) {
      g_trendDir=0.0;
   }
   if (b_index==0) {
      g_ceilS=NULL;
   }
   if (b_index==0) {
      g_florS=NULL;
   }
   if (b_index==0) {
      g_allHi=NA;
   }
   if (b_index==0) {
      g_allLo=NA;
   }
   g_evBosUp=false;
   g_evBosDn=false;
   g_evChoUp=false;
   g_evChoDn=false;
   g_evSwpHi=false;
   g_evSwpLo=false;
   g_evIBosUp=false;
   g_evIBosDn=false;
   g_evIChoUp=false;
   g_evIChoDn=false;
   if (b_index==0) {
      g_mRunHi=NA;
   }
   if (b_index==0) {
      g_mRunLo=NA;
   }
   if (b_index==0) {
      g_iRunHi=NA;
   }
   if (b_index==0) {
      g_iRunLo=NA;
   }
   if (b_index==0) {
      g_nRunHi=NA;
   }
   if (b_index==0) {
      g_nRunLo=NA;
   }
   if (b_index==0) {
      g_iTrend=0.0;
   }
   if (b_index==0) {
      g_pvHiP=NewArrD(0,NA);
   }
}
void Part3()
{
   if (b_index==0) {
      g_pvHiB=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_pvLoP=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_pvLoB=NewArrD(0,NA);
   }
   if (b_index==0) {
      g_iAncB=NA;
   }
   if (b_index==0) {
      g_iCeilP=NA;
   }
   if (b_index==0) {
      g_iCeilB=NA;
   }
   if (b_index==0) {
      g_iCeilBorn=NA;
   }
   if (b_index==0) {
      g_iCeilSwp=NA;
   }
   if (b_index==0) {
      g_iCeilSwpB=NA;
   }
   if (b_index==0) {
      g_iCeilSwpT=false;
   }
   if (b_index==0) {
      g_iCeilRef=NA;
   }
   if (b_index==0) {
      g_iCeilIdmP=NA;
   }
   if (b_index==0) {
      g_iCeilIdmHit=false;
   }
   if (b_index==0) {
      g_iFlorP=NA;
   }
   if (b_index==0) {
      g_iFlorB=NA;
   }
   if (b_index==0) {
      g_iFlorBorn=NA;
   }
   if (b_index==0) {
      g_iFlorSwp=NA;
   }
   if (b_index==0) {
      g_iFlorSwpB=NA;
   }
   if (b_index==0) {
      g_iFlorSwpT=false;
   }
   if (b_index==0) {
      g_iFlorRef=NA;
   }
   if (b_index==0) {
      g_iFlorIdmP=NA;
   }
   if (b_index==0) {
      g_iFlorIdmHit=false;
   }
   if (b_index==0) {
      g_nTrend=0.0;
   }
   if (b_index==0) {
      g_nAncB=NA;
   }
}
void Part4()
{
   if (b_index==0) {
      g_nCeilP=NA;
   }
   if (b_index==0) {
      g_nCeilB=NA;
   }
   if (b_index==0) {
      g_nCeilBorn=NA;
   }
   if (b_index==0) {
      g_nCeilSwp=NA;
   }
   if (b_index==0) {
      g_nCeilSwpB=NA;
   }
   if (b_index==0) {
      g_nCeilSwpT=false;
   }
   if (b_index==0) {
      g_nCeilRef=NA;
   }
   if (b_index==0) {
      g_nCeilIdmP=NA;
   }
   if (b_index==0) {
      g_nCeilIdmHit=false;
   }
   if (b_index==0) {
      g_nFlorP=NA;
   }
   if (b_index==0) {
      g_nFlorB=NA;
   }
   if (b_index==0) {
      g_nFlorBorn=NA;
   }
   if (b_index==0) {
      g_nFlorSwp=NA;
   }
   if (b_index==0) {
      g_nFlorSwpB=NA;
   }
   if (b_index==0) {
      g_nFlorSwpT=false;
   }
   if (b_index==0) {
      g_nFlorRef=NA;
   }
   if (b_index==0) {
      g_nFlorIdmP=NA;
   }
   if (b_index==0) {
      g_nFlorIdmHit=false;
   }
   g_evNBosUp=false;
   g_evNBosDn=false;
   g_evNChoUp=false;
   g_evNChoDn=false;
   g_rqUpP=NA;
   g_rqUpB=NA;
   g_rqUpCho=false;
   g_rqDnP=NA;
   g_rqDnB=NA;
   g_rqDnCho=false;
   g_rqStrUp=NA;
   g_rqStrDn=NA;
   g_rqClear=false;
   g__intClrReq=false;
   if (b_index==0) {
      Arr_LG *h_20=NewArr_LG(0,NULL);
      h_20.push(New_LG_1());
      h_20.push(New_LG_1());
      h_20.push(New_LG_1());
      g_lgC=h_20;
   }
}
void Part5()
{
   if (b_index==0) {
      Arr_LG *h_21=NewArr_LG(0,NULL);
      h_21.push(New_LG_1());
      h_21.push(New_LG_1());
      h_21.push(New_LG_1());
      g_lgN=h_21;
   }
   g__csec=TfSecs(b_per);
   g__swTf=(g_msSwTf == "5 minutes") ? "5" : ((g_msSwTf == "15 minutes") ? "15" : ((g_msSwTf == "1 hour") ? "60" : ((g_msSwTf == "4 hours") ? "240" : ((g_msSwTf == "1 day") ? "D" : (LT(g__csec,300.0) ? "5" : (LT(g__csec,900.0) ? "15" : (LT(g__csec,3600.0) ? "60" : (LT(g__csec,14400.0) ? "240" : (LT(g__csec,86400.0) ? "D" : (LT(g__csec,604800.0) ? "W" : "M"))))))))));
   g__swOn=g_msSwp && GT(TfSecs(g__swTf),g__csec);
   g__swEnd=TfClose((g__swOn ? g__swTf : b_per));
   {
      g_bufHi.push(b_high);
      g_bufLo.push(b_low);
      g_bufDir.push((b_close > b_open) ? 1.0 : ((b_close < b_open) ? -1.0 : 0.0));
      double _bufSz=g_bufHi.size();
      if (_bufSz > 5150.0) {
         g_bufHi=g_bufHi.slice(_bufSz - 4900.0, _bufSz).copy();
         g_bufLo=g_bufLo.slice(_bufSz - 4900.0, _bufSz).copy();
         g_bufDir=g_bufDir.slice(_bufSz - 4900.0, _bufSz).copy();
      }
      g_allHi=IsNa(g_allHi) ? b_high : Mx(g_allHi,b_high);
      g_allLo=IsNa(g_allLo) ? b_low : Mn(g_allLo,b_low);
      bool drawOk=false;
      if (b_index >= 2.0) {
         if (LT(HAt(h_low,b_low,1.0),HAt(h_low,b_low,2.0)) && LT(HAt(h_low,b_low,1.0),b_low)) {
            g_msLoB.push(b_index - 1.0);
            g_msLoP.push(HAt(h_low,b_low,1.0));
            if (g_msLoB.size() > 200.0) {
               g_msLoB.shift();
               g_msLoP.shift();
            }
         }
         if (GT(HAt(h_high,b_high,1.0),HAt(h_high,b_high,2.0)) && GT(HAt(h_high,b_high,1.0),b_high)) {
            g_msHiB.push(b_index - 1.0);
            g_msHiP.push(HAt(h_high,b_high,1.0));
            if (g_msHiB.size() > 200.0) {
               g_msHiB.shift();
               g_msHiP.shift();
            }
         }
      }
      double _swpH=(g_pbSwp2 && !(g_florS==NULL)) ? g_florS.price : NA;
      double _swpL=(g_pbSwp2 && !(g_ceilS==NULL)) ? g_ceilS.price : NA;
      double phP=NA;
      double phB=NA;
      m_SwingTracker_update(g_hiT, _swpH, phP, phB);
      double plP=NA;
      double plB=NA;
      m_SwingTracker_update(g_loT, _swpL, plP, plB);
      if (!IsNa(phP)) {
         g_mnHiP.push(phP);
         g_mnHiB.push(phB);
         if (g_mnHiB.size() > 300.0) {
            g_mnHiP.shift();
            g_mnHiB.shift();
         }
      }
      if (!IsNa(plP)) {
         g_mnLoP.push(plP);
         g_mnLoB.push(plB);
         if (g_mnLoB.size() > 300.0) {
            g_mnLoP.shift();
            g_mnLoB.shift();
         }
      }
      double aPhP=NA;
      double aPhB=NA;
      double aPlP=NA;
      double aPlB=NA;
      if (g_huntHi) {
         double _ph=NA;
         double _phb=NA;
         m_SwingTracker_update(g_aHiT, g_pbSwp2 ? g_iFlorP : NA, _ph, _phb);
         aPhP=_ph;
         aPhB=_phb;
      }
      if (g_huntLo) {
         double _pl=NA;
         double _plb=NA;
         m_SwingTracker_update(g_aLoT, g_pbSwp2 ? g_iCeilP : NA, _pl, _plb);
         aPlP=_pl;
         aPlB=_plb;
      }
      if (!IsNa(aPhP)) {
         g_huntHi=false;
         g_huntLo=true;
         g_lastAHiP=aPhP;
         double _rlp=NA;
         double _rlb=NA;
         f_retExtreme(aPhB, false, _rlp, _rlb);
         bool _useNow=IsNa(_rlp) || LE(b_low,_rlp);
         m_SwingTracker_rearm(g_aLoT, _useNow ? b_low : _rlp, _useNow ? b_index : _rlb);
      }
      if (!IsNa(aPlP)) {
         g_huntLo=false;
         g_huntHi=true;
         g_lastALoP=aPlP;
         double _rhp=NA;
         double _rhb=NA;
         f_retExtreme(aPlB, true, _rhp, _rhb);
         bool _useNowH=IsNa(_rhp) || GE(b_high,_rhp);
         m_SwingTracker_rearm(g_aHiT, _useNowH ? b_high : _rhp, _useNowH ? b_index : _rhb);
      }
      if ((!g_huntHi && !IsNa(g_lastAHiP)) && GE(b_high,g_lastAHiP)) {
         g_huntHi=true;
         g_huntLo=false;
         m_SwingTracker_armHere(g_aHiT);
      } else if ((!g_huntLo && !IsNa(g_lastALoP)) && LE(b_low,g_lastALoP)) {
         g_huntLo=true;
         g_huntHi=false;
         m_SwingTracker_armHere(g_aLoT);
      }
      if (!IsNa(aPhP)) {
         g_pvHiP.push(aPhP);
         g_pvHiB.push(aPhB);
         if (g_pvHiB.size() > 300.0) {
            g_pvHiP.shift();
            g_pvHiB.shift();
         }
      }
      if (!IsNa(aPlP)) {
         g_pvLoP.push(aPlP);
         g_pvLoB.push(aPlB);
         if (g_pvLoB.size() > 300.0) {
            g_pvLoP.shift();
            g_pvLoB.shift();
         }
      }
      if (!IsNa(phP)) {
         bool _cSwept=false;
         bool _cEq=false;
         if (!(g_ceilS==NULL)) {
            _cSwept=!IsNa(g_ceilS.swpP);
            _cEq=EQ(phP,g_ceilS.price);
         }
         bool adoptC=(g_trendDir == 0.0) ? ((GE(phP,g_allHi) && !_cSwept) && !_cEq) : (g_ceilS==NULL);
         if (adoptC) {
            g_ceilS=mkSLine(phP, phB, (g_trendDir == -1.0) ? 2.0 : 0.0, drawOk);
            m_SLine_armIdm(g_ceilS);
         }
      }
      if (!IsNa(plP)) {
         bool _fSwept=false;
         bool _fEq=false;
         if (!(g_florS==NULL)) {
            _fSwept=!IsNa(g_florS.swpP);
            _fEq=EQ(plP,g_florS.price);
         }
         bool adoptF=(g_trendDir == 0.0) ? ((LE(plP,g_allLo) && !_fSwept) && !_fEq) : (g_florS==NULL);
         if (adoptF) {
            g_florS=mkSLine(plP, plB, (g_trendDir == 1.0) ? 3.0 : 1.0, drawOk);
            m_SLine_armIdm(g_florS);
         }
      }
      if (((!(g_ceilS==NULL) && !(g_ceilS.idmHit)) && !IsNa(g_ceilS.idmP)) && LT(b_low,g_ceilS.idmP)) {
         g_ceilS.idmHit=true;
      }
      if (((!(g_florS==NULL) && !(g_florS.idmHit)) && !IsNa(g_florS.idmP)) && GT(b_high,g_florS.idmP)) {
         g_florS.idmHit=true;
      }
      if (!(g_ceilS==NULL) && GT(b_index,g_ceilS.born)) {
         if (GT(b_close,g_ceilS.price) && ((((g_trendDir == -1.0) || !g_altMode) || g_ceilS.idmHit) || IsNa(g_ceilS.idmP))) {
            bool isCho=g_trendDir == -1.0;
            g_evChoUp=isCho;
            g_evBosUp=!isCho;
            double srcC=g_ceilS.x1;
            m_SLine_freeze(g_ceilS);
            double rpC=NA;
            double rbC=NA;
            f_retExtInc(srcC, false, rpC, rbC);
            f_lgSet(0.0, 1.0, rbC, rpC, g_ceilS.price, g_ceilS.idmHit);
            if (!IsNa(rpC)) {
               g_florS=mkSLine(rpC, rbC, 3.0, drawOk);
               m_SLine_armIdm(g_florS);
            }
            g_trendDir=1.0;
            g_ceilS=NULL;
         } else {
            if (GT(b_high,g_ceilS.price)) {
               g_evSwpHi=true;
               if (IsNa(g_ceilS.swpP) || GT(b_high,g_ceilS.swpP)) {
                  g_ceilS.swpP=b_high;
                  g_ceilS.swpB=b_index;
                  g_ceilS.swpT=false;
               }
               if ((((g_altMode && !(g_ceilS.idmHit)) && !IsNa(g_ceilS.idmP)) && GT(b_close,g_ceilS.price)) && !IsNa(g_ceilS.swpP)) {
                  double mpC=g_ceilS.swpP;
                  double mbC=g_ceilS.swpB;
                  double mdC=g_ceilS.sid;
                  g_ceilS=mkSLine(mpC, mbC, mdC, drawOk);
                  m_SLine_armIdm(g_ceilS);
               }
            }
            if (!IsNa(g_ceilS.swpP) && IsNa(g_ceilS.refP)) {
               double refPc=NA;
               double refBc=NA;
               f_retExtreme(g_ceilS.x1, false, refPc, refBc);
               g_ceilS.refP=refPc;
            }
            if ((((!IsNa(g_ceilS.swpB) && EQ(g_ceilS.swpB,b_index)) && (g_trendDir == 1.0)) && !IsNa(g_ceilS.refP)) && LT(b_low,g_ceilS.refP)) {
               g_ceilS.swpT=true;
            }
            if (((((g_trendDir == 1.0) && !IsNa(g_ceilS.swpP)) && !IsNa(g_ceilS.refP)) && LT(b_low,g_ceilS.refP)) && (!(g_ceilS.swpT) || f_swpConf(g_mnHiB, g_ceilS.swpB))) {
               double spC=g_ceilS.swpP;
               double sbC=g_ceilS.x1;
               if (!IsNa(spC)) {
                  double sdC=g_ceilS.sid;
                  g_ceilS=mkSLine(spC, sbC, sdC, drawOk);
                  m_SLine_armIdm(g_ceilS);
               }
            }
         }
      }
      if (!(g_florS==NULL) && GT(b_index,g_florS.born)) {
         if (LT(b_close,g_florS.price) && ((((g_trendDir == 1.0) || !g_altMode) || g_florS.idmHit) || IsNa(g_florS.idmP))) {
            bool isCho_=g_trendDir == 1.0;
            g_evChoDn=isCho_;
            g_evBosDn=!isCho_;
            double srcF=g_florS.x1;
            m_SLine_freeze(g_florS);
            double rpF=NA;
            double rbF=NA;
            f_retExtInc(srcF, true, rpF, rbF);
            f_lgSet(0.0, -1.0, rbF, rpF, g_florS.price, g_florS.idmHit);
            if (!IsNa(rpF)) {
               g_ceilS=mkSLine(rpF, rbF, 2.0, drawOk);
               m_SLine_armIdm(g_ceilS);
            }
            g_trendDir=-1.0;
            g_florS=NULL;
         } else {
            if (LT(b_low,g_florS.price)) {
               g_evSwpLo=true;
               if (IsNa(g_florS.swpP) || LT(b_low,g_florS.swpP)) {
                  g_florS.swpP=b_low;
                  g_florS.swpB=b_index;
                  g_florS.swpT=false;
               }
               if ((((g_altMode && !(g_florS.idmHit)) && !IsNa(g_florS.idmP)) && LT(b_close,g_florS.price)) && !IsNa(g_florS.swpP)) {
                  double mpF=g_florS.swpP;
                  double mbF=g_florS.swpB;
                  double mdF=g_florS.sid;
                  g_florS=mkSLine(mpF, mbF, mdF, drawOk);
                  m_SLine_armIdm(g_florS);
               }
            }
            if (!IsNa(g_florS.swpP) && IsNa(g_florS.refP)) {
               double refPf=NA;
               double refBf=NA;
               f_retExtreme(g_florS.x1, true, refPf, refBf);
               g_florS.refP=refPf;
            }
            if ((((!IsNa(g_florS.swpB) && EQ(g_florS.swpB,b_index)) && (g_trendDir == -1.0)) && !IsNa(g_florS.refP)) && GT(b_high,g_florS.refP)) {
               g_florS.swpT=true;
            }
            if (((((g_trendDir == -1.0) && !IsNa(g_florS.swpP)) && !IsNa(g_florS.refP)) && GT(b_high,g_florS.refP)) && (!(g_florS.swpT) || f_swpConf(g_mnLoB, g_florS.swpB))) {
               double spF=g_florS.swpP;
               double sbF=g_florS.x1;
               if (!IsNa(spF)) {
                  double sdF=g_florS.sid;
                  g_florS=mkSLine(spF, sbF, sdF, drawOk);
                  m_SLine_armIdm(g_florS);
               }
            }
         }
      }
      bool mainEvt=((g_evBosUp || g_evBosDn) || g_evChoUp) || g_evChoDn;
      if (mainEvt) {
         g_mRunHi=b_high;
         g_mRunLo=b_low;
      } else {
         g_mRunHi=IsNa(g_mRunHi) ? b_high : Mx(g_mRunHi,b_high);
         g_mRunLo=IsNa(g_mRunLo) ? b_low : Mn(g_mRunLo,b_low);
      }
      double iAnchor=NA;
      if (g_trendDir == 1.0) {
         if (!(g_ceilS==NULL)) {
            iAnchor=g_ceilS.x1;
         }
      } else if (g_trendDir == -1.0) {
         if (!(g_florS==NULL)) {
            iAnchor=g_florS.x1;
         }
      }
      if (mainEvt) {
         g_iTrend=0.0;
         g_iAncB=NA;
         g_iCeilP=NA;
         g_iCeilB=NA;
         g_iCeilBorn=NA;
         g_iCeilSwp=NA;
         g_iCeilSwpB=NA;
         g_iCeilRef=NA;
         g_iCeilIdmP=NA;
         g_iCeilIdmHit=false;
         g_iFlorP=NA;
         g_iFlorB=NA;
         g_iFlorBorn=NA;
         g_iFlorSwp=NA;
         g_iFlorSwpB=NA;
         g_iFlorRef=NA;
         g_iFlorIdmP=NA;
         g_iFlorIdmHit=false;
         g__intClrReq=true;
      }
      if (IsNa(g_iAncB) && !IsNa(iAnchor)) {
         g_iAncB=iAnchor;
         if (IsNa(g_iCeilP) && (g_pvHiB.size() > 0.0)) {
            double w_24=0.0, e_22=g_pvHiB.size() - 1.0, q_23=(w_24<=e_22 ? 1.0 : -1.0);
            for (double _s=w_24; q_23>0.0 ? _s<=e_22 : _s>=e_22; _s+=q_23) {
               double _sb=g_pvHiB.get(_s);
               if ((GT(_sb,g_iAncB) && LT(b_close,g_pvHiP.get(_s))) && (LE(g_inPivK,1.0) || f_isSwing(_sb, true, g_inPivK))) {
                  g_iCeilP=g_pvHiP.get(_s);
                  g_iCeilB=_sb;
                  g_iCeilBorn=b_index;
                  double _sip=NA;
                  bool _sih=false;
                  f_intArmIdm(_sb, true, _sip, _sih);
                  g_iCeilIdmP=_sip;
                  g_iCeilIdmHit=_sih;
                  break;
               }
            }
         }
         if (IsNa(g_iFlorP) && (g_pvLoB.size() > 0.0)) {
            double w_27=0.0, e_25=g_pvLoB.size() - 1.0, q_26=(w_27<=e_25 ? 1.0 : -1.0);
            for (double _s_=w_27; q_26>0.0 ? _s_<=e_25 : _s_>=e_25; _s_+=q_26) {
               double _sb_=g_pvLoB.get(_s_);
               if ((GT(_sb_,g_iAncB) && GT(b_close,g_pvLoP.get(_s_))) && (LE(g_inPivK,1.0) || f_isSwing(_sb_, false, g_inPivK))) {
                  g_iFlorP=g_pvLoP.get(_s_);
                  g_iFlorB=_sb_;
                  g_iFlorBorn=b_index;
                  double _sjp=NA;
                  bool _sjh=false;
                  f_intArmIdm(_sb_, false, _sjp, _sjh);
                  g_iFlorIdmP=_sjp;
                  g_iFlorIdmHit=_sjh;
                  break;
               }
            }
         }
      }
      if (!mainEvt && !IsNa(g_iAncB)) {
         if (((!IsNa(aPhP) && GT(aPhB,g_iAncB)) && LT(b_close,aPhP)) && (LE(g_inPivK,1.0) || f_isSwing(aPhB, true, g_inPivK))) {
            if (IsNa(g_iCeilP)) {
               g_iCeilP=aPhP;
               g_iCeilB=aPhB;
               g_iCeilBorn=b_index;
               g_iCeilSwp=NA;
               g_iCeilSwpB=NA;
               g_iCeilRef=NA;
               double ipCa=NA;
               bool ihCa=false;
               f_intArmIdm(aPhB, true, ipCa, ihCa);
               g_iCeilIdmP=ipCa;
               g_iCeilIdmHit=ihCa;
            }
         }
         if (((!IsNa(aPlP) && GT(aPlB,g_iAncB)) && GT(b_close,aPlP)) && (LE(g_inPivK,1.0) || f_isSwing(aPlB, false, g_inPivK))) {
            if (IsNa(g_iFlorP)) {
               g_iFlorP=aPlP;
               g_iFlorB=aPlB;
               g_iFlorBorn=b_index;
               g_iFlorSwp=NA;
               g_iFlorSwpB=NA;
               g_iFlorRef=NA;
               double ipFa=NA;
               bool ihFa=false;
               f_intArmIdm(aPlB, false, ipFa, ihFa);
               g_iFlorIdmP=ipFa;
               g_iFlorIdmHit=ihFa;
            }
         }
         if (((!IsNa(g_iCeilP) && !g_iCeilIdmHit) && !IsNa(g_iCeilIdmP)) && LT(b_low,g_iCeilIdmP)) {
            g_iCeilIdmHit=true;
         }
         if (((!IsNa(g_iFlorP) && !g_iFlorIdmHit) && !IsNa(g_iFlorIdmP)) && GT(b_high,g_iFlorIdmP)) {
            g_iFlorIdmHit=true;
         }
         if ((!IsNa(g_iCeilP) && !IsNa(g_iCeilBorn)) && GT(b_index,g_iCeilBorn)) {
            if (GT(b_close,g_iCeilP) && ((((g_iTrend != 1.0) || !g_altMode) || g_iCeilIdmHit) || IsNa(g_iCeilIdmP))) {
               bool isChoU=g_iTrend != 1.0;
               if (isChoU) {
                  g_evIChoUp=true;
               } else {
                  g_evIBosUp=true;
               }
               double iRpU=NA;
               double iRbU=NA;
               f_retExtInc(g_iCeilB, false, iRpU, iRbU);
               f_lgSet(1.0, 1.0, iRbU, iRpU, g_iCeilP, g_iCeilIdmHit);
               if (!IsNa(iRpU)) {
                  g_iFlorP=iRpU;
                  g_iFlorB=iRbU;
                  g_iFlorBorn=b_index;
                  g_iFlorSwp=NA;
                  g_iFlorSwpB=NA;
                  g_iFlorRef=NA;
                  double ipFr=NA;
                  bool ihFr=false;
                  f_intArmIdm(iRbU, false, ipFr, ihFr);
                  g_iFlorIdmP=ipFr;
                  g_iFlorIdmHit=ihFr;
               }
               if ((!isChoU && g_iCeilIdmHit) && !IsNa(iRbU)) {
               }
               g_iTrend=1.0;
               g_iCeilP=NA;
               g_iCeilB=NA;
               g_iCeilBorn=NA;
               g_iCeilSwp=NA;
               g_iCeilSwpB=NA;
               g_iCeilRef=NA;
               g_iCeilIdmP=NA;
               g_iCeilIdmHit=false;
            } else {
               if (GT(b_high,g_iCeilP)) {
                  if (IsNa(g_iCeilRef)) {
                     double iRefPu=NA;
                     double iRefBu=NA;
                     f_retExtreme(g_iCeilB, false, iRefPu, iRefBu);
                     g_iCeilRef=iRefPu;
                  }
                  if (IsNa(g_iCeilSwp) || GT(b_high,g_iCeilSwp)) {
                     g_iCeilSwp=b_high;
                     g_iCeilSwpB=b_index;
                     g_iCeilSwpT=false;
                  }
                  if ((((g_altMode && !g_iCeilIdmHit) && !IsNa(g_iCeilIdmP)) && GT(b_close,g_iCeilP)) && !IsNa(g_iCeilSwp)) {
                     double _amICp=g_iCeilSwp;
                     double _amICb=g_iCeilSwpB;
                     g_iCeilP=_amICp;
                     g_iCeilB=_amICb;
                     g_iCeilBorn=b_index;
                     g_iCeilSwp=NA;
                     g_iCeilSwpB=NA;
                     g_iCeilSwpT=false;
                     g_iCeilRef=NA;
                     double _amICi=NA;
                     bool _amICh=false;
                     f_intArmIdm(_amICb, true, _amICi, _amICh);
                     g_iCeilIdmP=_amICi;
                     g_iCeilIdmHit=_amICh;
                  }
               }
               if ((((!IsNa(g_iCeilSwpB) && EQ(g_iCeilSwpB,b_index)) && (g_iTrend == 1.0)) && !IsNa(g_iCeilRef)) && LT(b_low,g_iCeilRef)) {
                  g_iCeilSwpT=true;
               }
               if (((((g_iTrend == 1.0) && !IsNa(g_iCeilSwp)) && !IsNa(g_iCeilRef)) && LT(b_low,g_iCeilRef)) && (!g_iCeilSwpT || f_swpConf(g_pvHiB, g_iCeilSwpB))) {
                  double _ipC=g_iCeilSwp;
                  double _ibC=g_iCeilB;
                  if (!IsNa(_ipC)) {
                     g_iCeilP=_ipC;
                     g_iCeilB=_ibC;
                     g_iCeilBorn=b_index;
                     g_iCeilSwp=NA;
                     g_iCeilSwpB=NA;
                     g_iCeilRef=NA;
                     double ipCp=NA;
                     bool ihCp=false;
                     f_intArmIdm(_ibC, true, ipCp, ihCp);
                     g_iCeilIdmP=ipCp;
                     g_iCeilIdmHit=ihCp;
                  }
               }
            }
         }
         if ((!IsNa(g_iFlorP) && !IsNa(g_iFlorBorn)) && GT(b_index,g_iFlorBorn)) {
            if (LT(b_close,g_iFlorP) && ((((g_iTrend != -1.0) || !g_altMode) || g_iFlorIdmHit) || IsNa(g_iFlorIdmP))) {
               bool isChoD=g_iTrend != -1.0;
               if (isChoD) {
                  g_evIChoDn=true;
               } else {
                  g_evIBosDn=true;
               }
               double iRpD=NA;
               double iRbD=NA;
               f_retExtInc(g_iFlorB, true, iRpD, iRbD);
               f_lgSet(1.0, -1.0, iRbD, iRpD, g_iFlorP, g_iFlorIdmHit);
               if (!IsNa(iRpD)) {
                  g_iCeilP=iRpD;
                  g_iCeilB=iRbD;
                  g_iCeilBorn=b_index;
                  g_iCeilSwp=NA;
                  g_iCeilSwpB=NA;
                  g_iCeilRef=NA;
                  double ipCr=NA;
                  bool ihCr=false;
                  f_intArmIdm(iRbD, true, ipCr, ihCr);
                  g_iCeilIdmP=ipCr;
                  g_iCeilIdmHit=ihCr;
               }
               if ((!isChoD && g_iFlorIdmHit) && !IsNa(iRbD)) {
               }
               g_iTrend=-1.0;
               g_iFlorP=NA;
               g_iFlorB=NA;
               g_iFlorBorn=NA;
               g_iFlorSwp=NA;
               g_iFlorSwpB=NA;
               g_iFlorRef=NA;
               g_iFlorIdmP=NA;
               g_iFlorIdmHit=false;
            } else {
               if (LT(b_low,g_iFlorP)) {
                  if (IsNa(g_iFlorRef)) {
                     double iRefPd=NA;
                     double iRefBd=NA;
                     f_retExtreme(g_iFlorB, true, iRefPd, iRefBd);
                     g_iFlorRef=iRefPd;
                  }
                  if (IsNa(g_iFlorSwp) || LT(b_low,g_iFlorSwp)) {
                     g_iFlorSwp=b_low;
                     g_iFlorSwpB=b_index;
                     g_iFlorSwpT=false;
                  }
                  if ((((g_altMode && !g_iFlorIdmHit) && !IsNa(g_iFlorIdmP)) && LT(b_close,g_iFlorP)) && !IsNa(g_iFlorSwp)) {
                     double _amIFp=g_iFlorSwp;
                     double _amIFb=g_iFlorSwpB;
                     g_iFlorP=_amIFp;
                     g_iFlorB=_amIFb;
                     g_iFlorBorn=b_index;
                     g_iFlorSwp=NA;
                     g_iFlorSwpB=NA;
                     g_iFlorSwpT=false;
                     g_iFlorRef=NA;
                     double _amIFi=NA;
                     bool _amIFh=false;
                     f_intArmIdm(_amIFb, false, _amIFi, _amIFh);
                     g_iFlorIdmP=_amIFi;
                     g_iFlorIdmHit=_amIFh;
                  }
               }
               if ((((!IsNa(g_iFlorSwpB) && EQ(g_iFlorSwpB,b_index)) && (g_iTrend == -1.0)) && !IsNa(g_iFlorRef)) && GT(b_high,g_iFlorRef)) {
                  g_iFlorSwpT=true;
               }
               if (((((g_iTrend == -1.0) && !IsNa(g_iFlorSwp)) && !IsNa(g_iFlorRef)) && GT(b_high,g_iFlorRef)) && (!g_iFlorSwpT || f_swpConf(g_pvLoB, g_iFlorSwpB))) {
                  double _ipF=g_iFlorSwp;
                  double _ibF=g_iFlorB;
                  if (!IsNa(_ipF)) {
                     g_iFlorP=_ipF;
                     g_iFlorB=_ibF;
                     g_iFlorBorn=b_index;
                     g_iFlorSwp=NA;
                     g_iFlorSwpB=NA;
                     g_iFlorRef=NA;
                     double ipFp=NA;
                     bool ihFp=false;
                     f_intArmIdm(_ibF, false, ipFp, ihFp);
                     g_iFlorIdmP=ipFp;
                     g_iFlorIdmHit=ihFp;
                  }
               }
            }
         }
      }
      bool intEvt=((g_evIBosUp || g_evIBosDn) || g_evIChoUp) || g_evIChoDn;
      if (mainEvt || intEvt) {
         g_iRunHi=b_high;
         g_iRunLo=b_low;
      } else {
         g_iRunHi=IsNa(g_iRunHi) ? b_high : Mx(g_iRunHi,b_high);
         g_iRunLo=IsNa(g_iRunLo) ? b_low : Mn(g_iRunLo,b_low);
      }
      double nAnchor=NA;
      if (g_iTrend == 1.0) {
         if (!IsNa(g_iCeilB)) {
            nAnchor=g_iCeilB;
         }
      } else if (g_iTrend == -1.0) {
         if (!IsNa(g_iFlorB)) {
            nAnchor=g_iFlorB;
         }
      }
      if (mainEvt || intEvt) {
         g_nTrend=0.0;
         g_nAncB=NA;
         g_nCeilP=NA;
         g_nCeilB=NA;
         g_nCeilBorn=NA;
         g_nCeilSwp=NA;
         g_nCeilSwpB=NA;
         g_nCeilRef=NA;
         g_nCeilIdmP=NA;
         g_nCeilIdmHit=false;
         g_nFlorP=NA;
         g_nFlorB=NA;
         g_nFlorBorn=NA;
         g_nFlorSwp=NA;
         g_nFlorSwpB=NA;
         g_nFlorRef=NA;
         g_nFlorIdmP=NA;
         g_nFlorIdmHit=false;
         g_rqClear=true;
      }
      if (IsNa(g_nAncB) && !IsNa(nAnchor)) {
         g_nAncB=nAnchor;
         if (IsNa(g_nCeilP) && (g_pvHiB.size() > 0.0)) {
            double w_30=0.0, e_28=g_pvHiB.size() - 1.0, q_29=(w_30<=e_28 ? 1.0 : -1.0);
            for (double _n=w_30; q_29>0.0 ? _n<=e_28 : _n>=e_28; _n+=q_29) {
               double _nb=g_pvHiB.get(_n);
               if ((GT(_nb,g_nAncB) && LT(b_close,g_pvHiP.get(_n))) && (LE(g_inPivK,1.0) || f_isSwing(_nb, true, g_inPivK))) {
                  g_nCeilP=g_pvHiP.get(_n);
                  g_nCeilB=_nb;
                  g_nCeilBorn=b_index;
                  double _nip=NA;
                  bool _nih=false;
                  f_intArmIdm(_nb, true, _nip, _nih);
                  g_nCeilIdmP=_nip;
                  g_nCeilIdmHit=_nih;
                  break;
               }
            }
         }
         if (IsNa(g_nFlorP) && (g_pvLoB.size() > 0.0)) {
            double w_33=0.0, e_31=g_pvLoB.size() - 1.0, q_32=(w_33<=e_31 ? 1.0 : -1.0);
            for (double _n_=w_33; q_32>0.0 ? _n_<=e_31 : _n_>=e_31; _n_+=q_32) {
               double _nb_=g_pvLoB.get(_n_);
               if ((GT(_nb_,g_nAncB) && GT(b_close,g_pvLoP.get(_n_))) && (LE(g_inPivK,1.0) || f_isSwing(_nb_, false, g_inPivK))) {
                  g_nFlorP=g_pvLoP.get(_n_);
                  g_nFlorB=_nb_;
                  g_nFlorBorn=b_index;
                  double _njp=NA;
                  bool _njh=false;
                  f_intArmIdm(_nb_, false, _njp, _njh);
                  g_nFlorIdmP=_njp;
                  g_nFlorIdmHit=_njh;
                  break;
               }
            }
         }
      }
      if ((!mainEvt && !intEvt) && !IsNa(g_nAncB)) {
         if (((!IsNa(aPhP) && GT(aPhB,g_nAncB)) && LT(b_close,aPhP)) && (LE(g_inPivK,1.0) || f_isSwing(aPhB, true, g_inPivK))) {
            if (IsNa(g_nCeilP)) {
               g_nCeilP=aPhP;
               g_nCeilB=aPhB;
               g_nCeilBorn=b_index;
               g_nCeilSwp=NA;
               g_nCeilSwpB=NA;
               g_nCeilRef=NA;
               double npCa=NA;
               bool nhCa=false;
               f_intArmIdm(aPhB, true, npCa, nhCa);
               g_nCeilIdmP=npCa;
               g_nCeilIdmHit=nhCa;
            }
         }
         if (((!IsNa(aPlP) && GT(aPlB,g_nAncB)) && GT(b_close,aPlP)) && (LE(g_inPivK,1.0) || f_isSwing(aPlB, false, g_inPivK))) {
            if (IsNa(g_nFlorP)) {
               g_nFlorP=aPlP;
               g_nFlorB=aPlB;
               g_nFlorBorn=b_index;
               g_nFlorSwp=NA;
               g_nFlorSwpB=NA;
               g_nFlorRef=NA;
               double npFa=NA;
               bool nhFa=false;
               f_intArmIdm(aPlB, false, npFa, nhFa);
               g_nFlorIdmP=npFa;
               g_nFlorIdmHit=nhFa;
            }
         }
         if (((!IsNa(g_nCeilP) && !g_nCeilIdmHit) && !IsNa(g_nCeilIdmP)) && LT(b_low,g_nCeilIdmP)) {
            g_nCeilIdmHit=true;
         }
         if (((!IsNa(g_nFlorP) && !g_nFlorIdmHit) && !IsNa(g_nFlorIdmP)) && GT(b_high,g_nFlorIdmP)) {
            g_nFlorIdmHit=true;
         }
         if ((!IsNa(g_nCeilP) && !IsNa(g_nCeilBorn)) && GT(b_index,g_nCeilBorn)) {
            if (GT(b_close,g_nCeilP) && ((((g_nTrend != 1.0) || !g_altMode) || g_nCeilIdmHit) || IsNa(g_nCeilIdmP))) {
               bool isNChoU=g_nTrend != 1.0;
               if (isNChoU) {
                  g_evNChoUp=true;
               } else {
                  g_evNBosUp=true;
               }
               g_rqUpP=g_nCeilP;
               g_rqUpB=g_nCeilB;
               g_rqUpCho=isNChoU;
               double nRpU=NA;
               double nRbU=NA;
               f_retExtInc(g_nCeilB, false, nRpU, nRbU);
               f_lgSet(2.0, 1.0, nRbU, nRpU, g_nCeilP, g_nCeilIdmHit);
               if (!IsNa(nRpU)) {
                  g_nFlorP=nRpU;
                  g_nFlorB=nRbU;
                  g_nFlorBorn=b_index;
                  g_nFlorSwp=NA;
                  g_nFlorSwpB=NA;
                  g_nFlorRef=NA;
                  double npFr=NA;
                  bool nhFr=false;
                  f_intArmIdm(nRbU, false, npFr, nhFr);
                  g_nFlorIdmP=npFr;
                  g_nFlorIdmHit=nhFr;
               }
               if ((!isNChoU && g_nCeilIdmHit) && !IsNa(nRbU)) {
                  g_rqStrUp=nRbU;
               }
               g_nTrend=1.0;
               g_nCeilP=NA;
               g_nCeilB=NA;
               g_nCeilBorn=NA;
               g_nCeilSwp=NA;
               g_nCeilSwpB=NA;
               g_nCeilRef=NA;
               g_nCeilIdmP=NA;
               g_nCeilIdmHit=false;
            } else {
               if (GT(b_high,g_nCeilP)) {
                  if (IsNa(g_nCeilRef)) {
                     double nRefPu=NA;
                     double nRefBu=NA;
                     f_retExtreme(g_nCeilB, false, nRefPu, nRefBu);
                     g_nCeilRef=nRefPu;
                  }
                  if (IsNa(g_nCeilSwp) || GT(b_high,g_nCeilSwp)) {
                     g_nCeilSwp=b_high;
                     g_nCeilSwpB=b_index;
                     g_nCeilSwpT=false;
                  }
                  if ((((g_altMode && !g_nCeilIdmHit) && !IsNa(g_nCeilIdmP)) && GT(b_close,g_nCeilP)) && !IsNa(g_nCeilSwp)) {
                     double _amNCp=g_nCeilSwp;
                     double _amNCb=g_nCeilSwpB;
                     g_nCeilP=_amNCp;
                     g_nCeilB=_amNCb;
                     g_nCeilBorn=b_index;
                     g_nCeilSwp=NA;
                     g_nCeilSwpB=NA;
                     g_nCeilSwpT=false;
                     g_nCeilRef=NA;
                     double _amNCi=NA;
                     bool _amNCh=false;
                     f_intArmIdm(_amNCb, true, _amNCi, _amNCh);
                     g_nCeilIdmP=_amNCi;
                     g_nCeilIdmHit=_amNCh;
                  }
               }
               if ((((!IsNa(g_nCeilSwpB) && EQ(g_nCeilSwpB,b_index)) && (g_nTrend == 1.0)) && !IsNa(g_nCeilRef)) && LT(b_low,g_nCeilRef)) {
                  g_nCeilSwpT=true;
               }
               if (((((g_nTrend == 1.0) && !IsNa(g_nCeilSwp)) && !IsNa(g_nCeilRef)) && LT(b_low,g_nCeilRef)) && (!g_nCeilSwpT || f_swpConf(g_pvHiB, g_nCeilSwpB))) {
                  double _npC=g_nCeilSwp;
                  double _nbC=g_nCeilB;
                  if (!IsNa(_npC)) {
                     g_nCeilP=_npC;
                     g_nCeilB=_nbC;
                     g_nCeilBorn=b_index;
                     g_nCeilSwp=NA;
                     g_nCeilSwpB=NA;
                     g_nCeilRef=NA;
                     double npCp=NA;
                     bool nhCp=false;
                     f_intArmIdm(_nbC, true, npCp, nhCp);
                     g_nCeilIdmP=npCp;
                     g_nCeilIdmHit=nhCp;
                  }
               }
            }
         }
         if ((!IsNa(g_nFlorP) && !IsNa(g_nFlorBorn)) && GT(b_index,g_nFlorBorn)) {
            if (LT(b_close,g_nFlorP) && ((((g_nTrend != -1.0) || !g_altMode) || g_nFlorIdmHit) || IsNa(g_nFlorIdmP))) {
               bool isNChoD=g_nTrend != -1.0;
               if (isNChoD) {
                  g_evNChoDn=true;
               } else {
                  g_evNBosDn=true;
               }
               g_rqDnP=g_nFlorP;
               g_rqDnB=g_nFlorB;
               g_rqDnCho=isNChoD;
               double nRpD=NA;
               double nRbD=NA;
               f_retExtInc(g_nFlorB, true, nRpD, nRbD);
               f_lgSet(2.0, -1.0, nRbD, nRpD, g_nFlorP, g_nFlorIdmHit);
               if (!IsNa(nRpD)) {
                  g_nCeilP=nRpD;
                  g_nCeilB=nRbD;
                  g_nCeilBorn=b_index;
                  g_nCeilSwp=NA;
                  g_nCeilSwpB=NA;
                  g_nCeilRef=NA;
                  double npCr=NA;
                  bool nhCr=false;
                  f_intArmIdm(nRbD, true, npCr, nhCr);
                  g_nCeilIdmP=npCr;
                  g_nCeilIdmHit=nhCr;
               }
               if ((!isNChoD && g_nFlorIdmHit) && !IsNa(nRbD)) {
                  g_rqStrDn=nRbD;
               }
               g_nTrend=-1.0;
               g_nFlorP=NA;
               g_nFlorB=NA;
               g_nFlorBorn=NA;
               g_nFlorSwp=NA;
               g_nFlorSwpB=NA;
               g_nFlorRef=NA;
               g_nFlorIdmP=NA;
               g_nFlorIdmHit=false;
            } else {
               if (LT(b_low,g_nFlorP)) {
                  if (IsNa(g_nFlorRef)) {
                     double nRefPd=NA;
                     double nRefBd=NA;
                     f_retExtreme(g_nFlorB, true, nRefPd, nRefBd);
                     g_nFlorRef=nRefPd;
                  }
                  if (IsNa(g_nFlorSwp) || LT(b_low,g_nFlorSwp)) {
                     g_nFlorSwp=b_low;
                     g_nFlorSwpB=b_index;
                     g_nFlorSwpT=false;
                  }
                  if ((((g_altMode && !g_nFlorIdmHit) && !IsNa(g_nFlorIdmP)) && LT(b_close,g_nFlorP)) && !IsNa(g_nFlorSwp)) {
                     double _amNFp=g_nFlorSwp;
                     double _amNFb=g_nFlorSwpB;
                     g_nFlorP=_amNFp;
                     g_nFlorB=_amNFb;
                     g_nFlorBorn=b_index;
                     g_nFlorSwp=NA;
                     g_nFlorSwpB=NA;
                     g_nFlorSwpT=false;
                     g_nFlorRef=NA;
                     double _amNFi=NA;
                     bool _amNFh=false;
                     f_intArmIdm(_amNFb, false, _amNFi, _amNFh);
                     g_nFlorIdmP=_amNFi;
                     g_nFlorIdmHit=_amNFh;
                  }
               }
               if ((((!IsNa(g_nFlorSwpB) && EQ(g_nFlorSwpB,b_index)) && (g_nTrend == -1.0)) && !IsNa(g_nFlorRef)) && GT(b_high,g_nFlorRef)) {
                  g_nFlorSwpT=true;
               }
               if (((((g_nTrend == -1.0) && !IsNa(g_nFlorSwp)) && !IsNa(g_nFlorRef)) && GT(b_high,g_nFlorRef)) && (!g_nFlorSwpT || f_swpConf(g_pvLoB, g_nFlorSwpB))) {
                  double _npF=g_nFlorSwp;
                  double _nbF=g_nFlorB;
                  if (!IsNa(_npF)) {
                     g_nFlorP=_npF;
                     g_nFlorB=_nbF;
                     g_nFlorBorn=b_index;
                     g_nFlorSwp=NA;
                     g_nFlorSwpB=NA;
                     g_nFlorRef=NA;
                     double npFp=NA;
                     bool nhFp=false;
                     f_intArmIdm(_nbF, false, npFp, nhFp);
                     g_nFlorIdmP=npFp;
                     g_nFlorIdmHit=nhFp;
                  }
               }
            }
         }
      }
      if (((((mainEvt || intEvt) || g_evNBosUp) || g_evNBosDn) || g_evNChoUp) || g_evNChoDn) {
         g_nRunHi=b_high;
         g_nRunLo=b_low;
      } else {
         g_nRunHi=IsNa(g_nRunHi) ? b_high : Mx(g_nRunHi,b_high);
         g_nRunLo=IsNa(g_nRunLo) ? b_low : Mn(g_nRunLo,b_low);
      }
   }
}
void Part6()
{
   g__tzA=(g_kaTz != "") ? g_kaTz : g_vpTz;
   g__tzL=(g_klTz != "") ? g_klTz : g_vpTz;
   g__tzN=(g_knTz != "") ? g_knTz : g_vpTz;
   g__tzC=(g_kcTz != "") ? g_kcTz : g_vpTz;
   g__sesA=f_sesShift(g_aSes, g_kzShift);
   g__sesL=f_sesShift(g_lSes, g_kzShift);
   g__sesN=f_sesShift(g_nSes, g_kzShift);
   g__sesC=f_sesShift(g_cSes, g_kzShift);
   if (b_index==0) {
      g_obA=NewArr_OB(0,NULL);
   }
   if (b_index==0) {
      g_obT=NewArr_OB(0,NULL);
   }
   if (b_index==0) {
      ArrD *h_34=NewArrD(0,NA);
      h_34.push(0.0);
      h_34.push(0.0);
      h_34.push(0.0);
      g_obG=h_34;
   }
   if (b_index==0) {
      g_taR=NewArrD(4.0,0.0);
   }
   if (b_index==0) {
      g_taF=NewArrD(4.0,0.0);
   }
   if (b_index==0) {
      g_obFin=(g_tpFin == "TP1") ? 1.0 : ((g_tpFin == "TP2") ? 2.0 : ((g_tpFin == "TP3") ? 3.0 : 4.0));
   }
   if (b_index==0) {
      g_obBeK=(g_tpBe == "After TP1") ? 1.0 : ((g_tpBe == "After TP2") ? 2.0 : ((g_tpBe == "After TP3") ? 3.0 : 0.0));
   }
   if (b_index==0) {
      g_obU=g_rkStep * g_rkCs;
   }
   if (b_index==0) {
      g_kzAny=((g_kzTA || g_kzTL) || g_kzTN) || g_kzTC;
   }
   if (b_index==0) {
      g_obLen=TrI(Mx(1.0,TfSecs(b_per) / 60.0));
   }
   if (b_index==0) {
      g__obTk=b_sym;
   }
   if (b_index==0) {
      g_obPipSz=GT(g_obPip,0.0) ? g_obPip : ((SHas(g__obTk, "XAU") || SHas(g__obTk, "GOLD")) ? 0.1 : ((SHas(g__obTk, "XAG") || SHas(g__obTk, "SILVER")) ? 0.01 : ((b_symtype == "forex") ? ((b_cur == "JPY") ? 0.01 : 0.0001) : (10.0 * b_tick))));
   }
   g__pc1=Nz(HAt(h_close,b_close,1.0),b_close);
   g__ob3in=LE(b_high,HAt(h_high,b_high,1.0)) && GE(b_low,HAt(h_low,b_low,1.0));
   g__obGap=f_obDist(g_obMinF, b_close);
   g__obUp=((((LT(HAt(h_close,b_close,2.0),HAt(h_open,b_open,2.0)) && GT(b_low,HAt(h_high,b_high,2.0))) && !g__ob3in) && (g_obEq ? GE(HAt(h_low,b_low,1.0),HAt(h_low,b_low,2.0)) : GT(HAt(h_low,b_low,1.0),HAt(h_low,b_low,2.0)))) && (!g_obSwing || (g_obEq ? GE(HAt(h_low,b_low,3.0),HAt(h_low,b_low,2.0)) : GT(HAt(h_low,b_low,3.0),HAt(h_low,b_low,2.0))))) && GE(b_low - HAt(h_high,b_high,2.0),g__obGap);
   g__obDn=((((GT(HAt(h_close,b_close,2.0),HAt(h_open,b_open,2.0)) && LT(b_high,HAt(h_low,b_low,2.0))) && !g__ob3in) && (g_obEq ? LE(HAt(h_high,b_high,1.0),HAt(h_high,b_high,2.0)) : LT(HAt(h_high,b_high,1.0),HAt(h_high,b_high,2.0)))) && (!g_obSwing || (g_obEq ? LE(HAt(h_high,b_high,3.0),HAt(h_high,b_high,2.0)) : LT(HAt(h_high,b_high,3.0),HAt(h_high,b_high,2.0))))) && GE(HAt(h_low,b_low,2.0) - b_high,g__obGap);
   g__ob1h=HAt(h_high,b_high,2.0);
   g__ob1l=HAt(h_low,b_low,2.0);
   f_lgStep();
   f_obScan();
   if (g__obUp || g__obDn) {
      f_obNew(g__obUp ? 1.0 : -1.0, g__ob1h, g__ob1l, g__obUp ? b_low : b_high);
   }
   f_obPick();
   f_obTrades();
   f_obOrders();
}
void PushHist()
{
   h_low.Push(b_low);
   h_high.Push(b_high);
   h_close.Push(b_close);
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
}

//+------------------------------------------------------------------+
//| MT5: settings                                                    |
//+------------------------------------------------------------------+
void LoadInputs()
{
   g_obSwing=In_obSwing;
   g_obEq=In_obEq;
   g_obMinF=In_obMinF;
   g_obExp=(double)In_obExp;
   g_msMain=In_msMain;
   g_msInt=In_msInt;
   g_msInn=In_msInn;
   g_msNone=In_msNone;
   g_msAft=In_msAft;
   g_msDisc=In_msDisc;
   g_msPct=In_msPct;
   g_msOld=In_msOld;
   g_msStr=In_msStr;
   g_msSwp=In_msSwp;
   g_msSwTf=Tx(In_msSwTf);
   g_obEnt=Tx(In_obEnt);
   g_obStp=Tx(In_obStp);
   g_obUnit=Tx(In_obUnit);
   g_obPip=In_obPip;
   g_obBuf=In_obBuf;
   g_tpR1=In_tpR1;
   g_tpR2=In_tpR2;
   g_tpR3=In_tpR3;
   g_tpR4=In_tpR4;
   g_tpFin=Tx(In_tpFin);
   g_tpP1=In_tpP1;
   g_tpP2=In_tpP2;
   g_tpP3=In_tpP3;
   g_tpBe=Tx(In_tpBe);
   g_rkMode=Tx(In_rkMode);
   g_rkAmt=In_rkAmt;
   g_rkPct=In_rkPct;
   g_rkCs=g_contract;
   g_rkStep=MathMax(In_rkStep,g_volStep);
   g_rkMax=(double)In_rkMax;
   g_kzTA=In_kzTA;
   g_kzTL=In_kzTL;
   g_kzTN=In_kzTN;
   g_kzTC=In_kzTC;
   g_inPivK=(double)In_inPivK;
   g_altMode=In_altMode;
   g_pbBodyOn=In_pbBodyOn;
   g_pbBodyRef=In_pbBodyRef;
   g_pbSwp2=In_pbSwp2;
   g_vpTz=In_vpTz;
   g_aSes=In_aSes;
   g_lSes=In_lSes;
   g_nSes=In_nSes;
   g_cSes=In_cSes;
   g_kaTz=In_kaTz;
   g_klTz=In_klTz;
   g_knTz=In_knTz;
   g_kcTz=In_kcTz;
   g_kzShift=(double)In_kzShift;
}
string CheckInputs()
{
   if (In_obMinF<0.0) return("Minimum FVG size (0 = off): 0 or more");
   if (In_obExp<0.0) return("An untouched OB expires after N candles (0 = never): 0 or more");
   if (In_msPct<0.0 || In_msPct>100.0) return("retracement (%): 0 to 100");
   if (In_obPip<0.0) return("pip size (0 = auto): 0 or more");
   if (In_obBuf<0.0) return("Stop buffer beyond the edge: 0 or more");
   if (In_tpR1<0.05) return("TP1 (in R): 0.05 or more");
   if (In_tpR2<0.05) return("TP2 (in R): 0.05 or more");
   if (In_tpR3<0.05) return("TP3 (in R): 0.05 or more");
   if (In_tpR4<0.05) return("TP4 (in R): 0.05 or more");
   if (In_tpP1<0.0 || In_tpP1>100.0) return("Close % at TP1: 0 to 100");
   if (In_tpP2<0.0 || In_tpP2>100.0) return("Close % at TP2: 0 to 100");
   if (In_tpP3<0.0 || In_tpP3>100.0) return("Close % at TP3: 0 to 100");
   if (In_rkAmt<0.01) return("amount: 0.01 or more");
   if (In_rkPct<0.01 || In_rkPct>100.0) return("% of equity: 0.01 to 100");
   if (In_rkStep<1e-08) return("Lot step: 1e-08 or more");
   if (In_rkMax<1.0 || In_rkMax>20.0) return("Max open trades: 1 to 20");
   if (In_inPivK<1.0 || In_inPivK>5.0) return("Internal pivot strength - candles before the swing: 1 to 5");
   if (In_kzShift<-23.0 || In_kzShift>23.0) return("Hour shift of all kill zones (+ / -): -23 to 23");
   return("");
}

void ResetAll()
{
   g_obSwing=false;
   g_obEq=false;
   g_obMinF=0.0;
   g_obExp=0.0;
   g_msMain=false;
   g_msInt=false;
   g_msInn=false;
   g_msNone=false;
   g_msAft=false;
   g_msDisc=false;
   g_msPct=0.0;
   g_msOld=false;
   g_msStr=false;
   g_msSwp=false;
   g_msSwTf="";
   g_obEnt="";
   g_obStp="";
   g_obUnit="";
   g_obPip=0.0;
   g_obBuf=0.0;
   g_tpR1=0.0;
   g_tpR2=0.0;
   g_tpR3=0.0;
   g_tpR4=0.0;
   g_tpFin="";
   g_tpP1=0.0;
   g_tpP2=0.0;
   g_tpP3=0.0;
   g_tpBe="";
   g_rkMode="";
   g_rkAmt=0.0;
   g_rkPct=0.0;
   g_rkCs=0.0;
   g_rkStep=0.0;
   g_rkMax=0.0;
   g_kzTA=false;
   g_kzTL=false;
   g_kzTN=false;
   g_kzTC=false;
   g_vpTz="";
   g_inPivK=0.0;
   g_altMode=false;
   g_aSes="";
   g_lSes="";
   g_nSes="";
   g_cSes="";
   g_kaTz="";
   g_klTz="";
   g_knTz="";
   g_kcTz="";
   g_kzShift=0.0;
   g_pbBodyOn=false;
   g_pbBodyRef=false;
   g_pbSwp2=false;
   g_gO1="";
   g_gO2="";
   g_gO3="";
   g_gO4="";
   g_gO5="";
   g_gO6="";
   g_gO7="";
   g_gStr="";
   g_gTog="";
   g_gVP="";
   g_gInt="";
   g_gMS="";
   g_grpE="";
   g_g1="";
   g_g2="";
   g_g3="";
   g_g4="";
   g_g5="";
   g_g6="";
   g_gPA="";
   g_gPL="";
   g_gPN="";
   g_gPC="";
   g_gKA="";
   g_gKL="";
   g_gKN="";
   g_gKC="";
   g__xBack=0.0;
   g_mainCnt=NULL;
   g_bufHi=NULL;
   g_bufLo=NULL;
   g_bufDir=NULL;
   g_msLoB=NULL;
   g_msLoP=NULL;
   g_msHiB=NULL;
   g_msHiP=NULL;
   g_mnHiP=NULL;
   g_mnHiB=NULL;
   g_mnLoP=NULL;
   g_mnLoB=NULL;
   g_intCnt=NULL;
   g_hiT=NULL;
   g_loT=NULL;
   g_aHiT=NULL;
   g_aLoT=NULL;
   g_huntHi=false;
   g_huntLo=false;
   g_lastAHiP=0.0;
   g_lastALoP=0.0;
   g_trendDir=0.0;
   g_ceilS=NULL;
   g_florS=NULL;
   g_allHi=0.0;
   g_allLo=0.0;
   g_evBosUp=false;
   g_evBosDn=false;
   g_evChoUp=false;
   g_evChoDn=false;
   g_evSwpHi=false;
   g_evSwpLo=false;
   g_evIBosUp=false;
   g_evIBosDn=false;
   g_evIChoUp=false;
   g_evIChoDn=false;
   g_mRunHi=0.0;
   g_mRunLo=0.0;
   g_iRunHi=0.0;
   g_iRunLo=0.0;
   g_nRunHi=0.0;
   g_nRunLo=0.0;
   g_iTrend=0.0;
   g_pvHiP=NULL;
   g_pvHiB=NULL;
   g_pvLoP=NULL;
   g_pvLoB=NULL;
   g_iAncB=0.0;
   g_iCeilP=0.0;
   g_iCeilB=0.0;
   g_iCeilBorn=0.0;
   g_iCeilSwp=0.0;
   g_iCeilSwpB=0.0;
   g_iCeilSwpT=false;
   g_iCeilRef=0.0;
   g_iCeilIdmP=0.0;
   g_iCeilIdmHit=false;
   g_iFlorP=0.0;
   g_iFlorB=0.0;
   g_iFlorBorn=0.0;
   g_iFlorSwp=0.0;
   g_iFlorSwpB=0.0;
   g_iFlorSwpT=false;
   g_iFlorRef=0.0;
   g_iFlorIdmP=0.0;
   g_iFlorIdmHit=false;
   g_nTrend=0.0;
   g_nAncB=0.0;
   g_nCeilP=0.0;
   g_nCeilB=0.0;
   g_nCeilBorn=0.0;
   g_nCeilSwp=0.0;
   g_nCeilSwpB=0.0;
   g_nCeilSwpT=false;
   g_nCeilRef=0.0;
   g_nCeilIdmP=0.0;
   g_nCeilIdmHit=false;
   g_nFlorP=0.0;
   g_nFlorB=0.0;
   g_nFlorBorn=0.0;
   g_nFlorSwp=0.0;
   g_nFlorSwpB=0.0;
   g_nFlorSwpT=false;
   g_nFlorRef=0.0;
   g_nFlorIdmP=0.0;
   g_nFlorIdmHit=false;
   g_evNBosUp=false;
   g_evNBosDn=false;
   g_evNChoUp=false;
   g_evNChoDn=false;
   g_rqUpP=0.0;
   g_rqUpB=0.0;
   g_rqUpCho=false;
   g_rqDnP=0.0;
   g_rqDnB=0.0;
   g_rqDnCho=false;
   g_rqStrUp=0.0;
   g_rqStrDn=0.0;
   g_rqClear=false;
   g__intClrReq=false;
   g_lgC=NULL;
   g_lgN=NULL;
   g__csec=0.0;
   g__swTf="";
   g__swOn=false;
   g__swEnd=0.0;
   g__tzA="";
   g__tzL="";
   g__tzN="";
   g__tzC="";
   g__sesA="";
   g__sesL="";
   g__sesN="";
   g__sesC="";
   g_obA=NULL;
   g_obT=NULL;
   g_obG=NULL;
   g_taR=NULL;
   g_taF=NULL;
   g_obFin=0.0;
   g_obBeK=0.0;
   g_obU=0.0;
   g_kzAny=false;
   g_obLen=0.0;
   g__obTk="";
   g_obPipSz=0.0;
   g__pc1=0.0;
   g__ob3in=false;
   g__obGap=0.0;
   g__obUp=false;
   g__obDn=false;
   g__ob1h=0.0;
   g__ob1l=0.0;
   h_low.Reset();
   h_high.Reset();
   h_close.Reset();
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
