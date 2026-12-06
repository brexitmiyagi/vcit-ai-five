# For every bond VCIT held on 31 Oct 2026: price then vs price the first time it shows up in a filing from Aug 2025 on.
# Gives the mark-to-market move on the AI five's bonds vs everything else, in dollars and points.
import os, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
X=pd.read_csv(os.path.join(D,'nport_holdings.csv.gz'))
X=X[(X.assetCat=='DBT')&(X.balance>0)&X.cusip.notna()].copy()
X['price']=X.valUSD/X.balance*100
X['iss']=X['name'].fillna('').str.upper().str.replace(r'[^A-Z ]','',regex=True).str.strip()
five=('ORACLE','META PLATFORMS','ALPHABET','AMAZONCOM','MICROSOFT')
X['ai']=X.iss.str.startswith(five)
P=X[X.period>='2025-08-31'].sort_values('period')
first=P.groupby('cusip').first()[['period','price']].rename(columns={'period':'first_seen','price':'first_price'})
L=X[X.period=='2026-10-31'].set_index('cusip').join(first)
L['chg_pts']=L.price-L.first_price
L['chg_usd']=L.balance*L.chg_pts/100
for a,lab in [(True,'AI five'),(False,'Rest of fund')]:
    g=L[L.ai==a]
    print(f"{lab}: {len(g)} bonds, value ${g.valUSD.sum()/1e9:.2f}bn, avg move {np.average(g.chg_pts,weights=g.valUSD):+.2f} pts, $ move {g.chg_usd.sum()/1e9:+.3f}bn, as % of value {g.chg_usd.sum()/g.valUSD.sum()*100:+.2f}%")
new=L[(L.ai)&(L.first_seen>'2025-08-31')]
print(f"AI five bonds first seen after Aug 2025: {len(new)}, value ${new.valUSD.sum()/1e9:.2f}bn, avg move {np.average(new.chg_pts,weights=new.valUSD):+.2f} pts, ${new.chg_usd.sum()/1e6:+.0f}m")
o=L[L.iss.str.startswith('ORACLE')]; print(f"Oracle: ${o.chg_usd.sum()/1e6:+.0f}m, avg {np.average(o.chg_pts,weights=o.valUSD):+.2f} pts")
