"""the star with its own pause counter (not only an upgraded dot): more stars, same accuracy?"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from whole import *
print([n for n in('star','dot','t_','d','q50','f8','C','y') if n in globals()])
tr=(q50*d)>=.4-1e-9;yy=(M['t'][-1]-u('2005-06-20'))/31557600
def go_(tag,m,cool=16):
    Z=walk_(nm,edges(m&(d>0),m&(d<0),cool),('low',100,0.));print('%-64s %4.0f a year %s'%(tag,len(Z['i'])/yy,txt(Z)),flush=True);return Z
print('delivered star (upgraded dot)                                    %4.0f a year %s'%(s.sum()/yy,txt(T,s)))
A=go_('star with its own counter: star state + timing',star&tr)
for c in(4,8,32,96): go_('  the same, pause %d candles'%c,star&tr,c)
go_('star state alone, without the timing (first candle of the state)',star)
