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
      o->push(r[i].open);
      h->push(r[i].high);
      l->push(r[i].low);
      c->push(r[i].close);
      e->push((double)SrvToUtc(r[i].time+s)*1000.0);
      v->push(VolOf(r[i]));
   }
   if (g_ltf0==0 && o->n>0) g_ltf0=(long)g_barSrv;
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
      o->push(r[i].open);
      h->push(r[i].high);
      l->push(r[i].low);
      c->push(r[i].close);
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
