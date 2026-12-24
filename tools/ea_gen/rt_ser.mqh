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
