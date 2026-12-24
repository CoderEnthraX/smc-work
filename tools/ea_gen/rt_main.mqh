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
