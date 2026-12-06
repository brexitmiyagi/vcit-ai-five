# Adds Vanguard's own 31 Oct 2026 holdings list to the N-PORT panel, same columns.
import os, glob, json, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
rows=[]
for f in sorted(glob.glob(os.path.join(D,'vg_hold_*.json'))):
    for e in json.load(open(f))['fund']['entity']:
        m,d,y=e['maturityDate'].split('/') if e.get('maturityDate') else (None,None,None)
        rows.append({'period':'2026-10-31','name':e['longName'],'title':e['longName'],'cusip':e['cusip'],'isin':e['isin'],
                     'balance':float(e['faceAmount'] or 0),'valUSD':float(e['marketValue']),'pctVal':float(e['percentWeight']),
                     'assetCat':'DBT','maturityDt':f'{y}-{m}-{d}' if y else None,'annualizedRt':float(e['couponRate'] or 0)})
V=pd.DataFrame(rows).drop_duplicates('cusip')
# Vanguard's list leaves a few maturity dates blank; fill them from the fund's own N-PORT by CUSIP
X0=pd.read_csv(os.path.join(D,'nport_holdings.csv.gz'))
mat=X0.dropna(subset=['maturityDt']).drop_duplicates('cusip').set_index('cusip')['maturityDt']
gap=V.maturityDt.isna(); V.loc[gap,'maturityDt']=V.loc[gap,'cusip'].map(mat)
print('maturities filled from N-PORT:',int(gap.sum()-V.maturityDt.isna().sum()),'still blank:',list(V[V.maturityDt.isna()].cusip))
print(len(V), round(V.valUSD.sum()/1e9,2), round(V.pctVal.sum(),2))
X=pd.read_csv(os.path.join(D,'nport_holdings.csv.gz')); X=X[X.period!='2026-10-31']
pd.concat([X,V]).to_csv(os.path.join(D,'nport_holdings.csv.gz'),index=False)
