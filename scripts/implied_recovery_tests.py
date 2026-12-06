# Market-implied recovery from a single issuer's bond curve, with controls and stability checks.
# Model: price = sum of coupons/principal x survival x discount + recovery x face x default probability in each period x discount.
# Default intensity piecewise constant (0-5y, 5-15y, 15y+). Discount factors bootstrapped from the Treasury par curve on each date.
# Prices: Vanguard VCSH/VCIT/VCLT holdings (N-PORT on 28 Feb, 31 May, 31 Aug 2026; Vanguard site on 31 Oct 2026). These are
# pricing-vendor marks, not trades.
import os, sys, numpy as np, pandas as pd
from scipy.optimize import minimize
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); R_=os.path.join(HERE,'..','results')
T=pd.read_csv(os.path.join(D,'treasury_cmt.csv'),parse_dates=['observation_date']).set_index('observation_date').apply(pd.to_numeric,errors='coerce')
ten=np.array([1,2,3,5,7,10,20,30.])
def discount_curve(date):
    row=T[:date].ffill().iloc[-1].values/100; ok=~np.isnan(row)
    grid=np.arange(0.5,30.01,0.5); c=np.interp(grid,ten[ok],row[ok]); Dd=np.zeros(len(grid))
    for i,(t,ci) in enumerate(zip(grid,c)):
        Dd[i]=(1-ci/2*Dd[:i].sum())/(1+ci/2)
    lnD=np.log(Dd)
    return lambda t: np.exp(np.interp(t,np.concatenate([[0],grid]),np.concatenate([[0],lnD]),right=lnD[-1]/grid[-1]*np.max(t) if False else None))
def prep(d,date):
    disc=discount_curve(pd.Timestamp(date)); bonds=[]
    for c,m,p in zip(d.cpn,d.mat,d.px):
        yrs=(pd.Timestamp(m)-pd.Timestamp(date)).days/365.25
        if yrs<0.75: continue
        n=int(np.ceil(yrs*2)); t=yrs-np.arange(n)[::-1]/2; t=t[t>0]
        tt=np.minimum(t,30); Dd=disc(tt)*np.exp(-(t-tt)*0.055)  # flat extrapolation beyond 30y
        cf=np.full(len(t),c/2); cf[-1]+=100; dt=np.diff(np.concatenate([[0],t]))
        bonds.append((t,dt,Dd,cf,p))
    return bonds
def sse(lam,R,bonds):
    e=0
    for t,dt,Dd,cf,p in bonds:
        l=np.where(t<=5,lam[0],np.where(t<=15,lam[1],lam[2])); S=np.exp(-np.cumsum(l*dt)); Sp=np.concatenate([[1],S[:-1]])
        e+=(np.sum(cf*Dd*S)+R*100*np.sum((Sp-S)*Dd)-p)**2
    return e
def fit(bonds,R):
    r=minimize(lambda l: sse(np.abs(l),R,bonds),[0.01,0.02,0.02],method='Nelder-Mead',options={'xatol':1e-7,'fatol':1e-7,'maxiter':5000})
    return r.fun,np.abs(r.x)
def profile(bonds,grid=np.round(np.arange(0,0.81,0.04),2)):
    P=[(R,)+fit(bonds,R) for R in grid]; best=min(P,key=lambda z:z[1]); n=len(bonds)
    return best[0],np.sqrt(best[1]/n),np.sqrt([p[1] for p in P if p[0]==0.4][0]/n),best[2],P
M=pd.read_csv(os.path.join(D,'vanguard_corp_marks_all_dates.csv')).dropna(subset=['cpn','px','mat'])
import os as _o
ONLY=_o.environ.get('ONLY')
ISS={'Oracle':'ORACLE','Meta':'META PLATFORMS','Amazon':'AMAZON','AT&T':'AT&T|AT & T|ATT INC','Verizon':'VERIZON','Charter':'CHARTER COMM','Comcast':'COMCAST'}
dates=sys.argv[1:] or sorted(M.date.unique())
out=[]
for date in dates:
    for k,pat in ISS.items():
        if ONLY and k not in ONLY.split(','): continue
        d=M[(M.date==date)&M.name.str.upper().str.contains(pat,regex=True)&(M.px>30)&(M.px<130)]
        b=prep(d,date)
        if len(b)<12: continue
        Rb,rm,rm40,lam,_=profile(b); px=[x[4] for x in b]
        out.append((date,k,len(b),round(min(px),1),round(max(px),1),Rb,round(rm,2),round(rm40,2),*np.round(lam,4)))
        print(out[-1],flush=True)
O=pd.DataFrame(out,columns=['date','issuer','bonds','px_min','px_max','implied_recovery','rmse_best','rmse_at_40','lam_0_5','lam_5_15','lam_15p'])
O.to_csv(os.path.join(R_,'implied_recovery_tests_'+'_'.join(dates)+'.csv'),index=False); print(O.to_string(index=False))
