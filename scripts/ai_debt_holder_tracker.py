# Quarterly tracker: who in US mutual funds and ETFs holds each layer of AI debt, by manager family.
# Layers: (1) bonds of Amazon, Alphabet, Meta, Microsoft, Oracle (par); (2) Meta's Hyperion SPV bond, Beignet Investor LLC (par);
# (3) data-centre ABS/SPV debt (value); (4) neocloud and AI-miner debt (value); (5) CDS protection sold on the five + Nvidia (notional).
# Source: SEC Form N-PORT quarterly data sets. To add a quarter, run the same filters on the new zip and add its suffix to QUARTERS.
import os, re, pandas as pd, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); R=os.path.join(HERE,'..','results')
QUARTERS=['2025q3','2026q3']
FAM=[('VANGUARD','Vanguard'),('ISHARES|BLACKROCK','BlackRock/iShares'),('PIMCO','PIMCO'),('AMERICAN FUNDS|AMERICAN BALANCED|FUND OF AMERICA|CAPITAL GROUP|CAPITAL WORLD|AMERICAN HIGH|CAPITAL INCOME BUILDER','Capital Group'),
     ('FIDELITY','Fidelity'),('JPMORGAN|JP MORGAN','JPMorgan'),('LORD ABBETT','Lord Abbett'),('DODGE','Dodge & Cox'),('PGIM|PRUDENTIAL','PGIM'),('HARTFORD','Hartford'),('T. ROWE|T ROWE','T. Rowe Price'),
     ('FRANKLIN|TEMPLETON|WESTERN ASSET','Franklin Templeton'),('LOOMIS|NATIXIS','Loomis Sayles'),('COLUMBIA','Columbia'),('SPDR|STATE STREET|SSGA','State Street'),('SCHWAB','Schwab'),('INVESCO','Invesco'),
     ('NUVEEN|TIAA','Nuveen'),('VICTORY|PIONEER','Victory'),('ARTISAN','Artisan'),('JANUS','Janus Henderson'),('GOLDMAN','Goldman Sachs AM'),('MORGAN STANLEY','Morgan Stanley IM'),('BRIDGE BUILDER','Bridge Builder'),('BAIRD','Baird')]
def fam(s):
    s=str(s).upper()
    for k,v in FAM:
        if re.search(k,s): return v
    return 'Other'
def grp(n):
    n=n.upper()
    if 'BEIGNET' in n: return 'Hyperion SPV'
    if re.search(r'COREWEAVE|NEBIUS|IREN|TERAWULF|APPLIED DIGITAL|CIPHER|GALAXY DIGITAL|XAI|CRUSOE|LAMBDA',n): return 'Neocloud debt'
    if re.search(r'ISSUER|ABS|FAYETTEV|YONDR|VANTAGE|SWITCH|STACK|ALIGNED|DATABANK|FLEXENTIAL|SABEY|COMPASS|CYRUSONE|QTS',n): return 'DC ABS/SPV'
    return None
out=[]
for q in QUARTERS:
    N=pd.read_csv(os.path.join(D,f'nport_bulk_fund_names_{q}.csv'))
    N['family']=[fam(f'{a} {b}') for a,b in zip(N.SERIES_NAME,N.REGISTRANT_NAME)]; fmap=N.drop_duplicates('ACCESSION_NUMBER').set_index('ACCESSION_NUMBER').family
    A=pd.read_csv(os.path.join(D,f'nport_bulk_ai_five_{q}.csv')); A=A[A.PAYOFF_PROFILE=='Long']
    out.append(A.assign(quarter=q,layer='AI-five bonds',family=A.ACCESSION_NUMBER.map(fmap),amt=A.bal)[['quarter','layer','family','amt']])
    C=pd.read_csv(os.path.join(D,f'nport_bulk_datacentre_debt_{q}.tsv'),sep='\t',header=None,names=['acc','name','cusip','bal','val','cat'],dtype={'cusip':str})
    C=C[C['cat'].astype(str).str.match('DBT|ABS')]; C['layer']=C.name.map(grp); C=C.dropna(subset=['layer'])
    C['amt']=np.where(C.layer=='Hyperion SPV',C.bal,C.val); out.append(C.assign(quarter=q,family=C.acc.map(fmap))[['quarter','layer','family','amt']])
    for nm in ['oracle','Meta_Platforms','Alphabet','Amazon','Microsoft','Nvidia']:
        f=os.path.join(D,f'nport_bulk_oracle_cds_{q}.csv' if nm=='oracle' else f'nport_bulk_cds_{nm}_{q}.csv')
        if not os.path.exists(f): continue
        X=pd.read_csv(f).drop_duplicates(['ACCESSION_NUMBER','HOLDING_ID']); X=X[X.FIXED_OR_FLOATING_RECEIPT=='Fixed']
        out.append(pd.DataFrame({'quarter':q,'layer':'CDS protection sold','family':X.ACCESSION_NUMBER.map(fmap),'amt':pd.to_numeric(X.NOTIONAL_AMOUNT,errors='coerce').abs()}))
T=pd.concat(out); T['family']=T.family.fillna('Other')
tot=T.pivot_table(index='layer',columns='quarter',values='amt',aggfunc='sum').div(1e9).round(2); print('$bn by layer'); print(tot)
F=T[T.quarter==QUARTERS[-1]].pivot_table(index='family',columns='layer',values='amt',aggfunc='sum').fillna(0).div(1e9)
F['total']=F.sum(axis=1); F=F.sort_values('total',ascending=False).round(2); print(f'\nby manager family, {QUARTERS[-1]} ($bn)'); print(F.head(15).to_string())
tot.to_csv(os.path.join(R,'ai_debt_tracker_by_layer.csv')); F.to_csv(os.path.join(R,'ai_debt_tracker_by_manager.csv'))
