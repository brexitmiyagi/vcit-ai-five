# What the market charges for Meta's off-balance-sheet Hyperion structure: the Beignet Investor LLC bond vs Meta's own bonds,
# all from fund marks at 30 Sep 2026 (N-PORT), spreads over the Treasury curve that day. Beignet treated as a bullet.
import os, numpy as np, pandas as pd
from scipy.optimize import brentq
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
T=pd.read_csv(os.path.join(D,'treasury_cmt.csv'),parse_dates=['observation_date']).set_index('observation_date').apply(pd.to_numeric,errors='coerce')
c=T.loc['2026-09-30'].dropna(); ten=np.array([float(k.replace('DGS','')) for k in c.index]); y=c.values
def ytm(px,cpn,yrs):
    n=int(np.ceil(yrs*2)); t=np.arange(1,n+1)/2-(n/2-yrs)
    return brentq(lambda r: cpn/2*np.sum((1+r/2)**(-2*t))+100*(1+r/2)**(-2*t[-1])-px,-0.05,0.5)*100
M=pd.read_csv(os.path.join(D,'beignet_meta_marks_2026-09-30.csv')).groupby(['cusip','mat']).agg(cpn=('cpn','first'),px=('px','median')).reset_index()
M['yrs']=(pd.to_datetime(M.mat)-pd.Timestamp('2026-09-30')).dt.days/365.25
M['ytm']=[ytm(p,cp,yr) for p,cp,yr in zip(M.px,M.cpn,M.yrs)]; M['spread']=(M.ytm-np.interp(M.yrs,ten,y))*100
print(M.sort_values('yrs')[['cusip','mat','cpn','px','ytm','spread']].round(2).to_string(index=False))
b=M[M.cusip=='076912AA2'].iloc[0]; m=M[(M.cusip!='076912AA2')&(M.yrs>15)].sort_values('yrs')
interp=np.interp(b.yrs,m.yrs,m.spread); print(f'Beignet {b.spread:.0f}bp vs Meta curve at same maturity ~{interp:.0f}bp: premium {b.spread-interp:.0f}bp')
