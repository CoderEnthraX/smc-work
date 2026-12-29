"""is the fact 'upper 40% of the last 20 days' needed when the 8 ranges are at 87%?"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'red']
from fin import *
d_,dot,star,t_=rule();s2=rule(p20=-9.)[2];T=tr_(d_,dot,t_);a=star[T['i']];b=s2[T['i']];print('%-12s candles with star %d, without the 20-day fact %d; star signals %d -> %d'%(lb,star.sum(),s2.sum(),a.sum(),b.sum()));show_('STAR without the 20-day fact',T,b)
