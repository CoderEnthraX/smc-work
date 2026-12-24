#include "shim.h"
#include <map>
#include <array>
#include <fstream>
#include <sstream>
FILE *g_lf=nullptr;
double lr(double x);
void LogE(string id,double d,double q,double lim); void LogX(string id,string fr,double sl,double tp); void LogQ(string id,string cm); void LogC(string id);
#ifndef COREINC
#define COREINC "core.inc"
#endif
#include COREINC
void LogE(string id,double d,double q,double lim) { if (g_lf) fprintf(g_lf,"%d E %s %d %.8g %.10g\n",(int)b_index,id.c_str(),(int)d,q,lim); }
void LogX(string id,string fr,double sl,double tp) { if (g_lf) fprintf(g_lf,"%d X %s %s %.10g %.10g\n",(int)b_index,id.c_str(),fr.c_str(),sl,tp); }
void LogQ(string id,string cm) { if (g_lf) fprintf(g_lf,"%d Q %s %s\n",(int)b_index,id.c_str(),cm.c_str()); }
void LogC(string id) { if (g_lf) fprintf(g_lf,"%d C %s\n",(int)b_index,id.c_str()); }
std::vector<double> LT_[6]; std::vector<int> LN;
int g_bar=0; long g_lp=0;
std::map<std::string,std::vector<std::array<double,4>>> PRE;
void FeedPre(string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c)
{
   ArrD **p[4]={&o,&h,&l,&c};
   for (int k=0;k<4;k++) { *p[k]=NewArrD(0.0,0.0); for (auto &x:PRE[tf]) (*p[k])->push(x[k]); }
}
void FeedLtf(string sy,string tf,ArrD *&o,ArrD *&h,ArrD *&l,ArrD *&c,ArrD *&e,ArrD *&v)
{
   ArrD **p[6]={&o,&h,&l,&c,&e,&v};
   int n=LN[g_bar];
   for (int k=0;k<6;k++) { *p[k]=NewArrD(0.0,0.0); for (int i=0;i<n;i++) (*p[k])->push(LT_[k][g_lp+i]); }
   g_lp+=n;
}
int main(int argc,char **argv)
{  // data.bin settings.txt out.txt
   NA=MathArcsin(2.0);
   FILE *f=fopen(argv[1],"rb"); long hd[4]; if (fread(hd,8,4,f)!=4) return 1;   // n, csec, nltf, reps
   long n=hd[0]; std::vector<double> B[7]; for (auto &b:B) { b.resize(n); if (fread(b.data(),8,n,f)!=(size_t)n) return 1; }
   LN.resize(n); if (fread(LN.data(),4,n,f)!=(size_t)n) return 1;
   for (auto &b:LT_) { b.resize(hd[2]); if (fread(b.data(),8,hd[2],f)!=(size_t)hd[2]) return 1; } fclose(f);
   b_csec=hd[1]; b_per=hd[1]==60?"1":hd[1]==300?"5":hd[1]==900?"15":hd[1]==3600?"60":hd[1]==14400?"240":hd[1]==86400?"D":"W"; b_last=(double)(n-1);
   DefaultInputs();
   { std::ifstream pf(std::string(argv[1])+".pre"); std::string t; long m; while (pf>>t>>m) for (long i=0;i<m;i++) { std::array<double,4> x; for (auto &y:x) pf>>y; PRE[t].push_back(x); } }
   FILE *s=fopen(argv[2],"r"); char k[100],v[200];
   while (fscanf(s,"%99s %199[^\n]",k,v)==2) if (!SetInput(k,v)) fprintf(stderr,"unknown input %s\n",k);
   fclose(s);
   g_lf=fopen(argv[3],"w"); bk.count=true; bk.comm=0.13; bk.pyr=PYR;
   long gm=0;
   for (long i=0;i<n;i++)
   {
      g_bar=(int)i; b_index=(double)i; g_prevT=i?B[0][i-1]:0;
      b_time=B[0][i]; b_tclose=B[1][i]; b_open=B[2][i]; b_high=B[3][i]; b_low=B[4][i]; b_close=B[5][i]; b_vol=B[6][i];
      if (i) bk.Bar(b_open,b_high,b_low,b_close);
      StrategyBar(); PushHist();
      if (g_rtErr) { fprintf(stderr,"bar %ld ERROR %s\n",i,g_rtMsg.c_str()); break; }
      if (g_gcN>g_gcLim) { GcRoots(); GcSweep(false); g_gcLim=g_gcN*2>20000?g_gcN*2:20000; gm++; }
   }
   for (int i=0;i<bk.nD;i++) fprintf(g_lf,"T %s %d %.8g %.10g %ld %s %.10g %ld %.8g\n",bk.cd[i].id.c_str(),bk.cd[i].d,bk.cd[i].q,bk.cd[i].px,bk.cd[i].bar,bk.cd[i].xid.c_str(),bk.cd[i].xpx,bk.cd[i].xbar,bk.cd[i].pnl);
   for (int i=0;i<bk.nO;i++) fprintf(g_lf,"O %s %d %.8g %.10g %ld\n",bk.op[i].id.c_str(),bk.op[i].d,bk.op[i].q,bk.op[i].px,bk.op[i].bar);
   fclose(g_lf); fprintf(stderr,"bars %ld trades %d open %d net %.2f objects %d gc %ld\n",n,bk.nD,bk.nO,bk.net,g_gcN,gm);
   GcSweep(true); return g_rtErr?2:0;
}
