# VCIT's own credit spread at every quarterly N-PORT since Nov 2019 (28 filings), value-weighted,
# measured the same way as holding_spreads.py: yield from reported value/par/coupon/maturity minus the
# interpolated Treasury constant-maturity curve. Then: where does today sit, and what did the spread do in the
# following 12 months from the tightest quarter-ends.
import os, glob, re, numpy as np, pandas as pd
from scipy.optimize import brentq
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
curve={}
for s,t in {'DGS1':1,'DGS2':2,'DGS3':3,'DGS5':5,'DGS7':7,'DGS10':10,'DGS20':20,'DGS30':30}.items():
    c=pd.read_csv(os.path.join(D,s+'.csv')); c.columns=['date','v']; c['date']=pd.to_datetime(c['date']); c['v']=pd.to_numeric(c['v'],errors='coerce'); curve[t]=c.dropna().set_index('date')['v']
def tsy(d,yrs):
    ts=sorted(curve); ys=[curve[t][:d].iloc[-1] for t in ts]; return np.interp(yrs,ts,ys)
def ytm(price,cpn,yrs):
    n=max(1,int(np.ceil(yrs*2))); t=np.arange(1,n+1)/2-(n/2-yrs)
    f=lambda y: cpn/2*np.sum((1+y/2)**(-2*t))+100*(1+y/2)**(-2*t[-1])-price
    try: return brentq(f,-0.05,0.5)*100
    except Exception: return np.nan
rows=[]
for f in sorted(glob.glob(os.path.join(D,'nport','*.xml'))):
    per=pd.Timestamp(os.path.basename(f)[:-4]); x=open(f,encoding='utf-8',errors='ignore').read()
    sp=[];w=[]
    for b in re.findall(r'<invstOrSec>(.*?)</invstOrSec>',x,re.S):
        if '<assetCat>DBT' not in b: continue
        try:
            bal=float(re.search(r'<balance>(.*?)<',b).group(1)); val=float(re.search(r'<valUSD>(.*?)<',b).group(1))
            mat=pd.Timestamp(re.search(r'<maturityDt>(.*?)<',b).group(1)); cpn=float(re.search(r'<annualizedRt>(.*?)<',b).group(1))
        except Exception: continue
        yrs=(mat-per).days/365.25
        if bal<=0 or val<=0 or yrs<=0.2: continue
        px=val/bal*100
        if not 40<px<160: continue
        y=ytm(px,cpn,yrs)
        if np.isnan(y): continue
        sp.append((y-tsy(per,yrs))*100); w.append(val)
    sp=np.array(sp); w=np.array(w); keep=(sp>-50)&(sp<1500)
    rows.append((per.date(),round(np.average(sp[keep],weights=w[keep]),1),int(keep.sum())))
# add 31 Oct 2026 from Vanguard's own holdings list (data/vg_hold_*.json), same method
import json
per=pd.Timestamp('2026-10-30'); sp=[];w=[]
for f in sorted(glob.glob(os.path.join(D,'vg_hold_*.json'))):
    for e in json.load(open(f)).get('fund',{}).get('entity',[]):
        try:
            bal=float(e['faceAmount']); val=float(e['marketValue']); mat=pd.Timestamp(e['maturityDate']); cpn=float(e['couponRate'])
        except Exception: continue
        yrs=(mat-per).days/365.25
        if bal<=0 or val<=0 or yrs<=0.2: continue
        px=val/bal*100
        if not 40<px<160: continue
        y=ytm(px,cpn,yrs)
        if np.isnan(y): continue
        sp.append((y-tsy(per,yrs))*100); w.append(val)
sp=np.array(sp); w=np.array(w); keep=(sp>-50)&(sp<1500)
rows.append((pd.Timestamp('2026-10-31').date(),round(np.average(sp[keep],weights=w[keep]),1),int(keep.sum())))
H=pd.DataFrame(rows,columns=['period','spread_bp','bonds']); H.to_csv(os.path.join(HERE,'..','results','vcit_spread_history.csv'),index=False)
print(H.to_string(index=False))
last=H.spread_bp.iloc[-1]; print(f'latest {H.period.iloc[-1]}: {last} bp; rank: tighter than {(H.spread_bp>last).mean()*100:.0f}% of the 28 quarter-ends; median {H.spread_bp.median():.1f}')
H=H.iloc[:-1].copy() if False else H
Q=H.iloc[:28].copy(); Q['fwd4']=Q.spread_bp.shift(-4)-Q.spread_bp
H=H.merge(Q[['period','fwd4']],on='period',how='left')
q=H.spread_bp.quantile(0.25); t=H[(H.spread_bp<=q)&H.fwd4.notna()]
print(f'tightest quartile (<= {q:.1f} bp): {len(t)} quarter-ends with a year of follow-up; 4 quarters later avg {t.fwd4.mean():+.1f} bp, median {t.fwd4.median():+.1f}; all quarter-ends avg {H.fwd4.mean():+.1f}')
