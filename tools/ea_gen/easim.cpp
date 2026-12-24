// the whole EA in a fake MT5. usage: easim bars.bin settings.txt out.txt key=value ...
#include EAFILE
#include <random>
#include <fstream>
std::map<string,string> A; long al(const char*k,long d){return A.count(k)?atol(A[k].c_str()):d;} double ad(const char*k,double d){return A.count(k)?atof(A[k].c_str()):d;}
string idOf(ulong tk) { return ""; }
int main(int argc,char **argv)
{
   for (int i=4;i<argc;i++) { string s=argv[i]; size_t p=s.find('='); A[s.substr(0,p)]=s.substr(p+1); }
   long cs=al("cs",900),i0=al("from",0),i1=al("to",1L<<40); bool ref=al("ref",0),path=al("path",0); g_draw=true;
   sim::chartSec=cs; _Period=cs==60?PERIOD_M1:cs==300?PERIOD_M5:cs==900?PERIOD_M15:cs==3600?PERIOD_H1:cs==14400?PERIOD_H4:cs==86400?PERIOD_D1:PERIOD_W1;
   FILE *f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long nb=ftell(f)/48; fseek(f,0,SEEK_SET); if (i1>nb) i1=nb;
   fseek(f,i0*48,SEEK_SET);
   for (long i=i0;i<i1;i++) { long t; double p[5]; if (fread(&t,8,1,f)!=1||fread(p,8,5,f)!=5) break; SimBar b; b.t=(datetime)(t+sim::EuOff(t)); b.o=p[0];b.h=p[1];b.l=p[2];b.c=p[3];b.v=(long)p[4]; sim::m1.push_back(b); }
   fclose(f);
   std::ifstream sf(argv[2]); string ln; while (std::getline(sf,ln)) { size_t p=ln.find(' '); if (p==string::npos) continue; if (!SetIn(ln.substr(0,p),ln.substr(p+1))) fprintf(stderr,"setting %s not in the EA\n",ln.c_str()); }
   InWarm=(int)al("warm",InWarm); InMagic=al("magic",InMagic); sim::commPerLot=ad("comm",0.13)*100; sim::spread=ad("spread",0); sim::balance=ad("eq0",10000); sim::verbose=al("verbose",0); sim::tester=al("tester",1);
   if (al("draw",0)==0) { InTbl=false; InLin=false; } else sim::tester=0;
   FILE *of=fopen(argv[3],"w");
   long start=al("start",20000);            // the first minute with ticks
   std::vector<SimBar> &C=BarsOf(_Period);
   auto cb=[&](datetime t){ return (long)(std::upper_bound(C.begin(),C.end(),t,[](datetime x,const SimBar&b){return x<b.t;})-C.begin())-1; };
   sim::curBar=start; sim::now=sim::m1[start].t; sim::bid=sim::m1[start].o; sim::ask=sim::bid+sim::spread;
   if (ref)
   {  // the strategy alone with the simple order book, from the same first candle
      sim::now=sim::m1.back().t+60; sim::curBar=sim::m1.size()-1; if (OnInit()!=INIT_SUCCEEDED) return 1; ResetAll(); g_rtErr=false; bk.Reset(); bk.pyr=PYR; bk.count=false; bk.comm=0.13; b_index=-1; g_draw=false;
      MqlArr<MqlRates> r; CopyRates(g_sym,g_tf,0,1<<28,r); long c0=cb(sim::m1[start].t); long w0=std::max(0L,c0-InWarm);
      for (long i=w0;i<(long)C.size();i++) { LoadBar(r[i]); if (i==c0+1) bk.count=true; if (i>w0) bk.Bar(b_open,b_high,b_low,b_close); int na=0; (void)na; Step(); if (i==c0) for (int k=bk.nO-1;k>=0;k--) bk.CloseT(k,b_close,"old",0.0); if (g_rtErr) { fprintf(stderr,"ERR %s\n",g_rtMsg.c_str()); return 1; } }
      auto pr=[&](PTrd &t,bool cl){ long b=t.bar+w0; if (b<=c0) return; fprintf(of,"%ld %d %.2f %.4f %s ",(long)C[b].t,t.d,t.px,t.q,t.id.c_str()); if (cl) fprintf(of,"%ld %.2f %.4f\n",(long)C[t.xbar+w0].t,t.xpx,t.pnl); else fprintf(of,"open\n"); };
      for (int i=0;i<bk.nD;i++) pr(bk.cd[i],true);
      for (int i=0;i<bk.nO;i++) pr(bk.op[i],false);
      fclose(of); fprintf(stderr,"ref trades %d\n",bk.nD); return 0;
   }
   if (OnInit()!=INIT_SUCCEEDED) { fprintf(stderr,"init failed\n"); return 1; }
   std::mt19937 rng(al("seed",1)); long rsE=al("restart",0),slE=al("sleep",0),slN=al("sleepn",5),nRs=0,nSl=0; bool slr=al("sleeprs",0);
   auto nx=[&](long e){ return e>0?1+(long)(rng()%(2*e)):-1; };
   long nr=nx(rsE),ns=nx(slE),wake=0,steps=0; long both=0,late=0,maxp=0;
   auto deals=[&](bool hear){ if (hear) for (size_t i=0;i<sim::pendingTx.size();i++) { MqlTradeTransaction tr; tr.type=TRADE_TRANSACTION_DEAL_ADD; tr.deal=sim::pendingTx[i]; MqlTradeRequest a; MqlTradeResult b; OnTradeTransaction(tr,a,b);} sim::pendingTx.clear(); };
   auto tick=[&](double p,datetime t,bool first){
      sim::now=t; sim::bid=p; sim::ask=p+sim::spread; sim::firstTickOfBar=first; if (first) { sim::curHi=p; sim::curLo=p; } else { sim::curHi=std::max(sim::curHi,p); sim::curLo=std::min(sim::curLo,p); }
      BrokerTick(); steps++;
      if (wake>0) { if (--wake>0) { deals(false); sim::prevPx=p; return; } if (slr) { OnDeinit(REASON_CLOSE); OnInit(); } }
      else if (ns>0 && --ns==0) { wake=1+(long)(rng()%(2*slN)); nSl++; ns=nx(slE); deals(false); sim::prevPx=p; return; }
      deals(true);
      if (nr>0 && --nr==0) { OnDeinit(REASON_CLOSE); OnInit(); nRs++; nr=nx(rsE); }
      long before=sim::deals.size(); (void)before;
      OnTick(); if (steps%7==0) OnTimer();
      deals(true);
      int a=0,b=0; for (auto &q:sim::pos) (q.dir==1?a:b)++; if (a&&b) both++; maxp=std::max<long>(maxp,a+b);
      sim::prevPx=p; };
   if (path) for (long i=start;i<(long)sim::m1.size();i++)
   {  // the 1-minute path
      SimBar b=sim::m1[i]; sim::curBar=i; bool hf=(b.h-b.o)<(b.o-b.l); double q[4]={b.o,hf?b.h:b.l,hf?b.l:b.h,b.c}; for (int j=0;j<4;j++) if (j==0||q[j]!=q[j-1]) tick(q[j],b.t+j*18,j==0);
   }
   else for (long c=cb(sim::m1[start].t)+1;c<(long)C.size();c++)
   {  // the chart candle's path, like TradingView
      SimBar b=C[c]; auto it=std::lower_bound(sim::m1.begin(),sim::m1.end(),b.t,[](const SimBar&x,datetime t){return x.t<t;}); datetime t0=it->t; sim::curBar=it-sim::m1.begin();
      bool hf=(b.h-b.o)<(b.o-b.l); double q[4]={b.o,hf?b.h:b.l,hf?b.l:b.h,b.c}; long s=c+1<(long)C.size()?std::min<long>(cs,C[c+1].t-b.t):cs; for (int j=0;j<4;j++) tick(q[j],j==0?t0:std::min<datetime>(t0+j,b.t+s-1),j==0);
   }
   std::map<ulong,std::vector<SimDeal>> P; for (auto &d:sim::deals) P[d.pid].push_back(d); double net=0; long n=0;
   std::vector<string> L;
   for (auto &kv:P) { SimDeal in=kv.second[0]; double pnl=0; for (auto &d:kv.second) pnl+=d.profit+d.comm; char z[300]; int k=snprintf(z,300,"%ld %d %.2f %.4f %s ",(long)C[cb(in.time)].t,in.type==DEAL_TYPE_BUY?1:-1,in.price,in.vol*100,in.cmt.c_str());
      if (kv.second.size()>1) { SimDeal o=kv.second.back(); snprintf(z+k,300-k,"%ld %.2f %.4f\n",(long)C[cb(o.time)].t,o.price,pnl); net+=pnl; n++; } else snprintf(z+k,300-k,"open\n"); fputs(z,of); }
   fclose(of); fprintf(stderr,"trades %ld net %.2f open %zu pend %zu restarts %ld sleeps %ld both %ld maxpos %ld err=%s objects %zu\n",n,net,sim::pos.size(),sim::ords.size(),nRs,nSl,both,maxp,g_rtMsg.c_str(),sim::objs.size());
   OnDeinit(REASON_REMOVE); if (sim::objs.size()||sim::ords.size()) fprintf(stderr,"LEFT objects %zu orders %zu\n",sim::objs.size(),sim::ords.size());
   return g_rtMsg!="";
}
