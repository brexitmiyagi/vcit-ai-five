# How much of VCIT's spread widening from May to Oct 2026 came from the AI five, Nvidia/Broadcom, and everything else.
import os, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); S=pd.read_csv(os.path.join(HERE,'..','data','holding_spreads.csv.gz')).dropna(subset=['spread_bp'])
S=S[(S.spread_bp>-50)&(S.spread_bp<1500)]; n=S.issuer.fillna('').str.upper().str.replace(r'[^A-Z ]','',regex=True)
S['grp']=np.select([n.str.startswith(('ORACLE','META PLATFORMS','ALPHABET','AMAZONCOM','MICROSOFT')),n.str.startswith(('NVIDIA','BROADCOM'))],['AI five','Nvidia+Broadcom'],'Rest')
res={}
for p in ['2026-05-31','2026-10-31']:
    L=S[S.period==p]; W=L.valUSD.sum(); res[p]={g:(d.valUSD.sum()/W*np.average(d.spread_bp,weights=d.valUSD), np.average(d.spread_bp,weights=d.valUSD)) for g,d in L.groupby('grp')}
    print(p,'fund',round(np.average(L.spread_bp,weights=L.valUSD),1),{g:round(v[1],1) for g,v in res[p].items()})
for g in res['2026-05-31']: print(f'{g}: contribution {res["2026-10-31"][g][0]-res["2026-05-31"][g][0]:+.1f}bp')
