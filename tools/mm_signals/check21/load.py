import pandas as pd,numpy as np
U='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/'
a=pd.read_csv(U+'ff062c2b-EURUSD_M1_202610010000_202612291553.csv',sep='\t')
a.index=pd.to_datetime(a['<DATE>']+' '+a['<TIME>'],format='%Y.%m.%d %H:%M:%S').dt.tz_localize('UTC')-pd.Timedelta(hours=2)
