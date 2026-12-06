import os, glob, re
import xml.etree.ElementTree as ET
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
def strip(t): return t.split('}',1)[-1]
rows=[]; heads=[]
for f in sorted(glob.glob(os.path.join(D,'nport','*.xml'))):
    period=os.path.basename(f)[:-4]
    root=ET.parse(f).getroot()
    def find(el,name):
        for c in el.iter():
            if strip(c.tag)==name: return c
    gi=find(root,'genInfo'); fi=find(root,'fundInfo')
    h={'period':period}
    for k in ['seriesName','seriesId','repPdDate']:
        e=find(gi,k); h[k]=e.text if e is not None else None
    for k in ['totAssets','totLiabs','netAssets']:
        e=find(fi,k); h[k]=float(e.text) if e is not None else None
    heads.append(h)
    for s in root.iter():
        if strip(s.tag)!='invstOrSec': continue
        r={'period':period}
        for c in s:
            t=strip(c.tag)
            if t in ('name','lei','title','cusip','balance','units','curCd','valUSD','pctVal','payoffProfile','assetCat','issuerCat','invCountry','fairValLevel'):
                r[t]=c.text
            if t=='identifiers':
                for i in c:
                    if strip(i.tag)=='isin': r['isin']=i.attrib.get('value')
            if t=='debtSec':
                for d in c:
                    dt=strip(d.tag)
                    if dt in ('maturityDt','couponKind','annualizedRt','isDefault'): r[dt]=d.text
            if t=='issuerCat' and c.text is None: r['issuerCat']=c.attrib.get('issuerCatOther')
        rows.append(r)
H=pd.DataFrame(heads); X=pd.DataFrame(rows)
for c in ['balance','valUSD','pctVal','annualizedRt']: X[c]=pd.to_numeric(X[c],errors='coerce')
H.to_csv(os.path.join(D,'nport_fund_totals.csv'),index=False)
X.to_csv(os.path.join(D,'nport_holdings.csv.gz'),index=False)
print(H.to_string())
print(X.groupby('period').agg(n=('name','size'),val=('valUSD','sum'),pct=('pctVal','sum')).to_string())
print(X[X.period=='2026-08-31'].assetCat.value_counts().head(), X[X.period=='2026-08-31'].issuerCat.value_counts().head())
