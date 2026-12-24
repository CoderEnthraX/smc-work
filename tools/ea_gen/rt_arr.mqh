class @A@ : public GcObj
{
public:
   @T@v[];
   int    n;      // elements in use
   int    h;      // index of the first one
   int    cap;
   @A@() { n=0; h=0; cap=0; }
   void   room();
   @T@at(int i) { return(v[h+i]); }
   int    ok(double i,string w);
   double size() { return((double)n); }
   @T@get(double i) { int k=ok(i,"get"); if (k<0) return(@NA@); return(v[h+k]); }
   void   set(double i,@T@x) { int k=ok(i,"set"); if (k>=0) v[h+k]=x; }
   void   push(@T@x) { if (h+n>=cap) room(); v[h+n]=x; n++; }
   void   unshift(@T@x);
   @T@pop() { int k=ok((double)(n-1),"pop"); if (k<0) return(@NA@); n--; return(v[h+n]); }
   @T@shift() { int k=ok(0.0,"shift"); if (k<0) return(@NA@); h++; n--; return(v[h-1]); }
   @T@remove(double i);
   @T@first() { return(get(0.0)); }
   @T@last() { return(get((double)(n-1))); }
   void   clear() { n=0; h=0; }
   bool   same(@T@a,@T@b);
   bool   includes(@T@x) { return(indexof(x)>=0.0); }
   double indexof(@T@x);
   double lastindexof(@T@x);
   @A@ *slice(double a,double b);
   @A@ *copy() { return(slice(0.0,(double)n)); }
   @A@ *concat(@A@ *o);
//@num
   double vmax();
   double vmin();
   double sum();
   double avg() { if (n<1) return(NA); return(sum()/n); }
   ArrD  *sort_indices(double ord);
   void   sort(double ord=1.0);
//@end
   virtual void Mark();
};
//==BODY==
void @A@::room()
{
   if (h>0 && h>=n) { for (int i=0; i<n; i++) v[i]=v[h+i]; h=0; }
   if (h+n>=cap) { cap=cap*2+8; ArrayResize(v,cap); }
}
int @A@::ok(double i,string w)
{
   if (!MathIsValidNumber(i) || i<0.0 || i>=(double)n) { RtErr("array."+w+": index "+TS(i)+" of "+IntegerToString(n)); return(-1); }
   return((int)i);
}
void @A@::unshift(@T@x)
{
   if (h>0) { h--; n++; v[h]=x; return; }
   push(x);
   for (int i=n-1; i>0; i--) v[h+i]=v[h+i-1];
   v[h]=x;
}
@T@@A@::remove(double i)
{
   int k=ok(i,"remove");
   if (k<0) return(@NA@);
   @T@x=v[h+k];
   for (int j=k; j<n-1; j++) v[h+j]=v[h+j+1];
   n--;
   return(x);
}
bool @A@::same(@T@a,@T@b)
{
//@num
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b)) return(false);
//@end
   return(a==b);
}
double @A@::indexof(@T@x)
{
   for (int i=0; i<n; i++) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
double @A@::lastindexof(@T@x)
{
   for (int i=n-1; i>=0; i--) if (same(v[h+i],x)) return((double)i);
   return(-1.0);
}
@A@ *@A@::slice(double a,double b)
{
   @A@ *r=New@A@(0.0,@NA@);
   if (!MathIsValidNumber(a) || !MathIsValidNumber(b) || a<0.0 || b>(double)n || a>b) { RtErr("array.slice: "+TS(a)+" to "+TS(b)+" of "+IntegerToString(n)); return(r); }
   int i0=(int)a, m=(int)b-i0;
   if (m>0) { r->cap=m+4; ArrayResize(r->v,r->cap); for (int i=0; i<m; i++) r->v[i]=v[h+i0+i]; r->n=m; }
   return(r);
}
@A@ *@A@::concat(@A@ *o)
{
   int m=o->n;
   for (int i=0; i<m; i++) push(o->at(i));
   return(GetPointer(this));
}
//@num
double @A@::vmax()
{
   double r=NA;
   bool   f=false;
   for (int i=0; i<n; i++) { double x=v[h+i]; if (MathIsValidNumber(x) && (!f || x>r)) { r=x; f=true; } }
   return(r);
}
double @A@::vmin()
{
   double r=NA;
   bool   f=false;
   for (int i=0; i<n; i++) { double x=v[h+i]; if (MathIsValidNumber(x) && (!f || x<r)) { r=x; f=true; } }
   return(r);
}
double @A@::sum()
{
   double r=0.0;
   for (int i=0; i<n; i++) { double x=v[h+i]; if (MathIsValidNumber(x)) r+=x; }
   return(r);
}
void @A@::sort(double ord)
{
   for (int i=1; i<n; i++)
   {
      double x=v[h+i];
      int    j=i-1;
      while (j>=0 && (v[h+j]-x)*ord>0.0) { v[h+j+1]=v[h+j]; j--; }
      v[h+j+1]=x;
   }
}
ArrD *@A@::sort_indices(double ord)
{
   ArrD *r=NewArrD((double)n,0.0);
   for (int i=0; i<n; i++)
   {
      int j=i;
      while (j>0 && (ord>0.0 ? v[h+(int)r->v[j-1]]>v[h+i] : v[h+(int)r->v[j-1]]<v[h+i])) { r->v[j]=r->v[j-1]; j--; }
      r->v[j]=(double)i;
   }
   return(r);
}
//@end
void @A@::Mark()
{
   mk=true;
//@obj
   for (int i=0; i<n; i++) { GcObj *o=v[h+i]; if (o!=NULL && !o->mk) o->Mark(); }
//@end
}
@A@ *New@A@(double m,@T@x)
{
   @A@ *r=new @A@;
   GcAdd(r);
   int k=(int)m;
   if (k>0) { r->cap=k+4; ArrayResize(r->v,r->cap); for (int i=0; i<k; i++) r->v[i]=x; r->n=k; }
   return(r);
}
//@str
ArrS *SSplit(string s,string sep)
{
   ArrS *r=NewArrS(0.0,"");
   int   p=0,m=StringLen(sep);
   while (true)
   {
      int k=StringFind(s,sep,p);
      if (k<0) { r->push(StringSubstr(s,p)); return(r); }
      r->push(k>p ? StringSubstr(s,p,k-p) : "");
      p=k+m;
   }
   return(r);
}
//@end
