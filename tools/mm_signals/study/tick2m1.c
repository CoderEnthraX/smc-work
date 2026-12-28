// stdin: "YYYY.MM.DD HH:MM:SS.mmm,bid,ask,bv,av" -> stdout: binary records per minute
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct {int64_t t; double o,h,l,c,ao,ah,al,ac,sp; int32_t n,pad;} R;
static int64_t days(int y,int m,int d){y-=m<=2;int64_t era=(y>=0?y:y-399)/400;unsigned yoe=y-era*400;unsigned doy=(153*(m+(m>2?-3:9))+2)/5+d-1;unsigned doe=yoe*365+yoe/4-yoe/100+doy;return era*146097+(int64_t)doe-719468;}
int main(){char*b=NULL;size_t cap=0;ssize_t n;R r;memset(&r,0,sizeof r);int64_t cur=-1;long bad=0,back=0,tot=0;double ssp=0;
 static char ob[1<<20];setvbuf(stdout,ob,_IOFBF,sizeof ob);
 while((n=getline(&b,&cap,stdin))>0){tot++;
  if(n<30||b[4]!='.'||b[13]!=':'){bad++;continue;}
  #define D(i) (b[i]-'0')
  int y=D(0)*1000+D(1)*100+D(2)*10+D(3),mo=D(5)*10+D(6),d=D(8)*10+D(9),H=D(11)*10+D(12),M=D(14)*10+D(15);
  int64_t t=days(y,mo,d)*86400+H*3600+M*60;
  char*e;char*p=strchr(b,',');if(!p){bad++;continue;}double bid=strtod(p+1,&e);if(*e!=','){bad++;continue;}double ask=strtod(e+1,&e);
  if(!(bid>0&&ask>0)){bad++;continue;}
  if(t<cur){back++;continue;}
  if(t!=cur){if(cur>=0){r.sp=ssp/r.n;fwrite(&r,sizeof r,1,stdout);}cur=t;r.t=t;r.o=r.h=r.l=r.c=bid;r.ao=r.ah=r.al=r.ac=ask;r.n=0;ssp=0;}
  if(bid>r.h)r.h=bid;if(bid<r.l)r.l=bid;r.c=bid;if(ask>r.ah)r.ah=ask;if(ask<r.al)r.al=ask;r.ac=ask;ssp+=ask-bid;r.n++;}
 if(cur>=0){r.sp=ssp/r.n;fwrite(&r,sizeof r,1,stdout);}
 fprintf(stderr,"ticks %ld bad %ld back %ld\n",tot,bad,back);return 0;}
