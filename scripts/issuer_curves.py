# Bond-by-bond yields and spreads over the Treasury curve for Vanguard's three corporate ETFs (VCSH, VCIT, VCLT) on 31 Oct 2026,
# grouped by issuer and maturity. Gives the Oracle curve and the Oracle vs Meta vs Nvidia comparison.
import os
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
import pandas as pd, numpy as np
from scipy.optimize import brentq
T=pd.read_csv(os.path.join(D,'treasury_cmt.csv'),parse_dates=['observation_date']).set_index('observation_date').apply(pd.to_numeric,errors='coerce')
curve=T.loc['2026-10-30']; tenors=np.array([1,2,3,5,7,10,20,30.]); cy=curve.values.astype(float)
X=pd.read_csv(os.path.join(D,'vanguard_corp_etfs_2026-10-31.csv')); X=X[X.face>0]
X['px']=X.mv/X.face*100; X['mat']=pd.to_datetime(X.mat); X['yrs']=(X.mat-pd.Timestamp('2026-10-30')).dt.days/365.25
X=X[(X.yrs>0.5)&(X.px>30)&(X.px<150)]
def ytm(px,c,y):
    n=max(1,int(round(y*2))); 
    f=lambda r: sum(c/2/(1+r/2)**k for k in range(1,n+1))+100/(1+r/2)**n - px
    try: return brentq(f,-0.05,0.5)*100
    except: return np.nan
X['ytm']=[ytm(p,c,y) for p,c,y in zip(X.px,X.cpn,X.yrs)]
X['spread']=(X.ytm-np.interp(X.yrs,tenors,cy))*100
n=X.name.str.upper()
X['iss']=np.select([n.str.contains('ORACLE'),n.str.contains('META PLATFORMS'),n.str.contains('NVIDIA'),n.str.contains('MICROSOFT'),n.str.contains('ALPHABET'),n.str.contains('AMAZON'),n.str.contains('BROADCOM')],['Oracle','Meta','Nvidia','Microsoft','Alphabet','Amazon','Broadcom'],'Other')
X=X.drop_duplicates('cusip')
X.to_csv(os.path.join(HERE,'..','results','curve_points.csv'),index=False)
bk=pd.cut(X.yrs,[0,3,5,7,10,15,20,30,45],labels=['0-3','3-5','5-7','7-10','10-15','15-20','20-30','30+'])
X['bucket']=bk
t=X.pivot_table(index='bucket',columns='iss',values='spread',aggfunc='median').round(0)
print(t.to_string())
print(X.pivot_table(index='bucket',columns='iss',values='ytm',aggfunc='median').round(2)[['Oracle','Meta','Nvidia','Other']].to_string())
print(X[X.iss=='Oracle'].sort_values('yrs')[['cpn','mat','px','ytm','spread']].round(2).to_string())
