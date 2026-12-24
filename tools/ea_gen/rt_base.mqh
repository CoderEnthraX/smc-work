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
// "YYYY.MM.DD HH:MM" (UTC) -> milliseconds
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
void GcAdd(GcObj *o) { o->nx=g_gc; g_gc=o; g_gcN++; }
void GcSweep(bool all)
{
   GcObj *k=NULL,*o=g_gc;
   int    n=0;
   while (o!=NULL)
   {
      GcObj *x=o->nx;
      if (o->mk && !all) { o->mk=false; o->nx=k; k=o; n++; }
      else delete o;
      o=x;
   }
   g_gc=k;
   g_gcN=n;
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
   //@LOG LogE(id,d,q,lim);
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
   //@LOG LogX(id,fr,sl,tp);
}
void Book::Close(string id,string cm)
{
   int k=nC++;
   if (ArraySize(cl)<nC) ArrayResize(cl,nC+16);
   cl[k].id=id; cl[k].cm=cm;
   //@LOG LogQ(id,cm);
}
void Book::Cancel(string id)
{
   int k=FindE(id);
   if (k>=0) DelE(k);
   k=FindX(id);
   if (k>=0) DelX(k);
   //@LOG LogC(id);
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
// one candle: the orders made at the close of the candle before, along open -> nearer of high / low -> the other -> close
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
