"""my New York clock against the real time zone database, every half hour 2004 - 2026"""
import numpy as np, datetime as dt
from zoneinfo import ZoneInfo
from lib import ny_off
Z=ZoneInfo('America/New_York');t=np.arange(int(np.datetime64('2004-01-01','s').astype(int)),int(np.datetime64('2027-01-01','s').astype(int)),1800)
mine=np.asarray(ny_off(t)) if not np.isscalar(ny_off(t[:2])) else np.array([ny_off(np.array([x]))[0] for x in t])
real=np.array([dt.datetime.fromtimestamp(int(x),dt.timezone.utc).astimezone(Z).utcoffset().total_seconds() for x in t])
print('my values',np.unique(mine)[:5],'real',np.unique(real));m=mine if abs(mine).max()>1000 else mine*(3600 if abs(mine).max()<24 else 60)
m=np.where(np.sign(m[0])==np.sign(real[0]),m,-m);bad=np.flatnonzero(m!=real);print('half hours',len(t),'different',len(bad));[print(np.datetime64(int(t[i]),'s'),m[i],real[i]) for i in bad[:10]]
