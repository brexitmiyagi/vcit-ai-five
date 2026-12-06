# Did the banks named in press reports as lenders on Oracle-linked construction loans widen more inside VCIT than the fund's other banks?
# Spread change Aug 2025 -> 31 Oct 2026, from holding_spreads.py output.
import os, numpy as np, pandas as pd
from scipy import stats
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
S=pd.read_csv(os.path.join(D,'holding_spreads.csv.gz')).dropna(subset=['spread_bp']); n=S.issuer.fillna('').str.upper()
named=['JPMORGAN','MITSUBISHI UFJ','SUMITOMO MITSUI FIN','WELLS FARGO','GOLDMAN SACHS','BANCO SANTANDER','JEFFERIES','BANK OF AMERICA']
others=['MORGAN STANLEY','CITIGROUP','HSBC','BARCLAYS','DEUTSCHE BANK','ROYAL BANK OF CANADA','BANK OF NOVA SCOTIA','BANK OF MONTREAL','CANADIAN IMPERIAL','PNC','US BANCORP','TRUIST','CAPITAL ONE','MIZUHO','NATWEST','LLOYDS','ING GROEP','CITIZENS FIN','FIFTH THIRD','HUNTINGTON','KEYCORP','STATE STREET','BANK OF NEW YORK','NOMURA','WESTPAC']
rows=[]
for k in named+others:
    a=S[(S.period=='2025-08-31')&n.str.contains(k,regex=False)]; b=S[(S.period=='2026-10-31')&n.str.contains(k,regex=False)]
    if len(a)>=2 and len(b)>=2: rows.append((k,k in named,np.average(b.spread_bp,weights=b.valUSD)-np.average(a.spread_bp,weights=a.valUSD),b.valUSD.sum()))
O=pd.DataFrame(rows,columns=['bank','named','chg','val'])
for g,d in O.groupby('named'): print('named lenders' if g else 'other banks',len(d),'value-weighted change',round(np.average(d.chg,weights=d.val),1),'bp')
t=stats.ttest_ind(O[O.named].chg,O[~O.named].chg,equal_var=False); print('Welch t',round(t.statistic,2),'p',round(t.pvalue,3))
