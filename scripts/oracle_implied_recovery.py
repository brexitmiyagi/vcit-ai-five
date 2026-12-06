# What recovery is the market assuming for Oracle? Fit a simple reduced-form credit model to all of Oracle's bonds held by
# Vanguard's three corporate ETFs on 31 Oct 2026: price = PV of coupons and principal if Oracle survives + recovery x par
# if it defaults, discounted off the Treasury curve, with a piecewise-constant default intensity (0-5y, 5-15y, 15y+).
# Bonds with the same maturity but different prices pin down the recovery: a bond at 52 and a bond at 84 both get
# the same recovery of par in default, so their relative prices tell you what that recovery is.
import os, numpy as np, pandas as pd
from scipy.optimize import minimize
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); R_=os.path.join(HERE,'..','results')
T=pd.read_csv(os.path.join(D,'treasury_cmt.csv'),parse_dates=['observation_date']).set_index('observation_date').apply(pd.to_numeric,errors='coerce')
cur=T.loc['2026-10-30']; ten=np.array([1,2,3,5,7,10,20,30.]); par=cur.values.astype(float)/100
X=pd.read_csv(os.path.join(D,'vanguard_corp_etfs_2026-10-31.csv')); X=X[X.name.str.upper().str.contains('ORACLE')&(X.face>0)].drop_duplicates('cusip')
X['px']=X.mv/X.face*100; X['yrs']=(pd.to_datetime(X.mat)-pd.Timestamp('2026-10-30')).dt.days/365.25; X=X[X.yrs>0.5].reset_index(drop=True)
zr=lambda t: np.interp(t,ten,par)          # par yields as a zero-rate approximation
def price(cpn,yrs,lam,R):
    n=max(1,int(np.ceil(yrs*2))); t=yrs-np.arange(n)[::-1]/2; t=t[t>0]
    l=np.where(t<=5,lam[0],np.where(t<=15,lam[1],lam[2]))
    dt=np.diff(np.concatenate([[0],t])); H=np.cumsum(l*dt); S=np.exp(-H); Sp=np.concatenate([[1],S[:-1]])
    Dd=np.exp(-zr(t)*t); cf=np.full(len(t),cpn/2); cf[-1]+=100
    return np.sum(cf*Dd*S)+R*100*np.sum((Sp-S)*Dd)
def sse(lam,R,d): return np.sum([(price(c,y,lam,R)-p)**2 for c,y,p in zip(d.cpn,d.yrs,d.px)])
def fit(d,R):
    r=minimize(lambda l: sse(np.abs(l),R,d),[0.04,0.05,0.05],method='Nelder-Mead',options={'xatol':1e-6,'fatol':1e-6,'maxiter':4000})
    return r.fun,np.abs(r.x)
grid=np.round(np.arange(0,0.81,0.02),2); prof=[(R,)+fit(X,R) for R in grid]
P=pd.DataFrame([(R,s,*l) for R,s,l in prof],columns=['recovery','sse','lam_0_5','lam_5_15','lam_15plus']); P.to_csv(os.path.join(R_,'oracle_implied_recovery_profile.csv'),index=False)
best=P.loc[P.sse.idxmin()]; print(f'{len(X)} Oracle bonds, prices {X.px.min():.1f} to {X.px.max():.1f}')
print(f'best-fit recovery {best.recovery:.0%}; intensities 0-5y {best.lam_0_5:.1%}, 5-15y {best.lam_5_15:.1%}, 15y+ {best.lam_15plus:.1%}; RMSE {np.sqrt(best.sse/len(X)):.2f} pts')
for R in [0.2,0.4,0.6]: r=P[P.recovery==R].iloc[0]; print(f'  at {R:.0%}: RMSE {np.sqrt(r.sse/len(X)):.2f} pts')
# bootstrap over bonds for a range
rng=np.random.default_rng(7); bs=[]
for i in range(60):
    d=X.sample(len(X),replace=True,random_state=int(rng.integers(1e9)))
    s=[(R,fit(d,R)[0]) for R in np.arange(0,0.81,0.05)]; bs.append(min(s,key=lambda z:z[1])[0])
print(f'bootstrap (60 resamples) recovery: median {np.median(bs):.0%}, 10th-90th pct {np.percentile(bs,10):.0%}-{np.percentile(bs,90):.0%}')
