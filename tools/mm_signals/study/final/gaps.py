import os;os.environ['EXAM2']='1'
from lib import *
import numpy as np
X=data('XK:2004-06:2025-09');m=X['t'].astype('datetime64[s]').astype('datetime64[M]');k,n=np.unique(m,return_counts=True)
print('months with few 15m candles (a full month has about 1,900):');print([(str(a),int(b)) for a,b in zip(k,n) if b<1500])
allm=np.arange(k[0],k[-1]+1);print('missing months',[str(q) for q in allm if q not in set(k)])
g=np.diff(X['t']);j=np.flatnonzero(g>4*86400);print('gaps over 4 days',[(str(np.datetime64(int(X['t'][q]),'s')),round(g[q]/86400,1)) for q in j])
A=data('NEW');g=np.diff(A['t']);j=np.flatnonzero(g>4*86400);print('FxPro gaps over 4 days',[(str(np.datetime64(int(A['t'][q]),'s')),round(g[q]/86400,1)) for q in j]);print(np.datetime64(int(A['t'][0]),'s'),np.datetime64(int(A['t'][-1]),'s'))
