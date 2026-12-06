# Yield and spread for every bond in each VCIT N-PORT, from the fund's own reported value, par, coupon and maturity.
import os, numpy as np, pandas as pd
from scipy.optimize import brentq
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
X=pd.read_csv(os.path.join(D,'nport_holdings.csv.gz'))
X=X[(X.assetCat=='DBT')&X.maturityDt.notna()&(X.balance>0)&(X.valUSD>0)].copy()
X['iss']=X['name'].fillna('').str.upper().str.replace(r'[^A-Z ]','',regex=True).str.strip()
curve={}
tenors={'DGS1':1,'DGS2':2,'DGS3':3,'DGS5':5,'DGS7':7,'DGS10':10,'DGS20':20,'DGS30':30}
for s,t in tenors.items():
    c=pd.read_csv(os.path.join(D,s+'.csv')); c.columns=['date','v']; c['date']=pd.to_datetime(c['date']); c['v']=pd.to_numeric(c['v'],errors='coerce'); curve[t]=c.dropna().set_index('date')['v']
def tsy(date,yrs):
    d=pd.Timestamp(date); pts=[(t,curve[t][:d].iloc[-1]) for t in sorted(curve)]
    ts=[p[0] for p in pts]; ys=[p[1] for p in pts]
    return float(np.interp(yrs,ts,ys))
def ytm(price,cpn,yrs):
    n=max(1,int(np.ceil(yrs*2))); c=cpn/2
    def f(y):
        t=np.arange(1,n+1)/2 - (n/2-yrs)
        return (c*np.sum((1+y/2)**(-2*t))+100*(1+y/2)**(-2*t[-1]))-price
    try: return brentq(f,-0.05,0.5)*100
    except: return np.nan
out=[]
for per,g in X.groupby('period'):
    pd0=pd.Timestamp(per)
    for _,r in g.iterrows():
        yrs=(pd.Timestamp(r.maturityDt)-pd0).days/365.25
        if yrs<=0.2: continue
        price=r.valUSD/r.balance*100
        y=ytm(price,r.annualizedRt if pd.notna(r.annualizedRt) else 0,yrs)
        out.append((per,r.iss,r.title,r.maturityDt,yrs,r.annualizedRt,price,y,y-tsy(pd0,yrs),r.valUSD,r.pctVal))
S=pd.DataFrame(out,columns=['period','issuer','title','maturity','yrs','coupon','price','ytm','spread','valUSD','pctVal'])
S['spread_bp']=S.spread*100
S.to_csv(os.path.join(D,'holding_spreads.csv.gz'),index=False)
w=lambda g: np.average(g.spread_bp,weights=g.valUSD)
print(S.groupby('period').apply(lambda g: pd.Series({'wavg_spread_bp':w(g),'wavg_ytm':np.average(g.ytm,weights=g.valUSD),'wavg_yrs':np.average(g.yrs,weights=g.valUSD),'n':len(g)})).round(2).to_string())
